"""Independently check the completed synthetic 360-letter gate without search."""
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
import json
import shutil

from ft1578_runtime import OUT, ROOT, WORK, awake, checkpoint, environment, pin, read, stage_begin, verify

OLD_OUTPUT = Path("results/untiedgate360_1567_20261121/generated")
OLD_CLONE = ROOT.with_name("NoitaEyePuzzle-longjob-untiedgate360_1567_20261121")
COPY = WORK / "untied1567"
GATE = ROOT / "results/blindgate360_1565_20261121"
GEO = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
GUARDS = ROOT / "results/guard38_1404_20261118/GUARD_THRESHOLDS.json"
LETTERS = "abcdefghijklmnopqrstuvwxyz "


def resolve_sealed(spec):
    path = Path(spec["path"])
    return COPY / path.relative_to(OLD_OUTPUT) if path.is_relative_to(OLD_OUTPUT) else ROOT / path


def verified(spec):
    return verify(spec, resolve_sealed(spec))


def copy_and_verify():
    if not COPY.exists():
        partial = COPY.with_name("untied1567.copying")
        shutil.copytree(OLD_CLONE / OLD_OUTPUT, partial)
        partial.rename(COPY)
    seal = read(COPY / "OUTPUT_SEAL.json")
    historical = read(COPY / "RESULT.json")
    verified(historical["output_seal"])
    grader = read(COPY / "GRADER_RUN.json")
    verified(grader["log"])
    assert grader["returncode"] == 0 and grader["reaped"]
    for field in ("panel", "plan", "protocol"):
        verified(seal[field])
    assert len(seal["order"]) == 8 and set(seal["order"]) == set(seal["completed"])
    for label in seal["order"]:
        spec = seal["completed"][label]
        verified(spec)
        cell = read(resolve_sealed(spec))
        assert cell["label"] == label and cell["status"] == "DONE" and cell["tie_clauses"] == 0
        for key in ("raw", "admitted_pool"):
            verified(cell[key])
        for key in ("packet", "root"):
            verified(cell["cell"][key])
        verified(cell["timing"]["log"])
        if cell["C1"] is not None:
            verified(cell["C1"]["witness"])
    return seal, historical


def differences(observed, reference):
    return [(m, i, target, found)
            for m, (a, b) in enumerate(zip(observed, reference, strict=True))
            for i, (found, target) in enumerate(zip(a, b, strict=True)) if found != target]


def geometry_index():
    geo = read(GEO)
    nominal = geo["S3"]
    classes = {tuple(cell): (i, group) for i, group in enumerate(nominal["classes"]) for cell in group}
    assert len(nominal["classes"]) == 651 and len(classes) == 1027
    windows = defaultdict(list)
    for w in nominal["windows"]:
        for body, start in ((w["i"], w["s"]), (w["j"], w["t"])):
            windows[body].append((start, start + w["n"] - 1, w["id"]))
    return geo, classes, windows


def repaired_classes(geo, edits):
    """Rebuild the planted equality classes under that draw's two punctures."""
    adjacency = {(b, t): set() for b, length in enumerate(geo["lengths"]) for t in range(length)}
    holes = set(map(tuple, edits))
    edges = [(tuple(left), tuple(right)) for left, right in geo["S3"]["fixed_background"]]
    edges.extend(((i, t), (j, t)) for i, j, length in geo["opening_pairs"] for t in range(length))
    for w in geo["S3"]["windows"]:
        for k in range(w["n"]):
            pair = (w["i"], w["s"]+k), (w["j"], w["t"]+k)
            if not holes.intersection(pair):
                edges.append(pair)
    for left, right in edges:
        adjacency[left].add(right)
        adjacency[right].add(left)
    classes = {}
    for cell in adjacency:
        if cell not in classes:
            members = {cell}
            queue = [cell]
            while queue:
                new = adjacency[queue.pop()] - members
                members.update(new)
                queue.extend(new)
            group = sorted(members)
            for member in group:
                classes[member] = group
    return classes


def diagnose(text, truth, crib, geometry, draw):
    geo, classes, windows = geometry
    actual = repaired_classes(geo, draw["edits"])
    assert all(truth[b][t] == truth[members[0][0]][members[0][1]]
               for (b, t), members in actual.items())
    rows = []
    pairs = Counter()
    bodies = defaultdict(list)
    for m, i, target, found in differences(text, truth):
        index, members = classes[m, i]
        nearest = min(((max(left-i, i-right, 0), wid) for left, right, wid in windows[m]),
                      default=(None, None))
        planted_values = {truth[b][t] for b, t in members}
        recovered_values = {text[b][t] for b, t in members}
        pair = [LETTERS[target], LETTERS[found]]
        pairs[tuple(pair)] += 1
        bodies[geo["body_order"][m]].append(i)
        peers = actual[m, i]
        rows.append(dict(body=geo["body_order"][m], position=i, nearest_window_id=nearest[1],
                         distance_to_window=nearest[0], distance_to_end=len(text[m])-1-i,
                         fact46_class_id=index, class_size=len(members),
                         class_has_supplied_letter=any(crib[b][t] is not None for b, t in members),
                         planted_class_equal=len(planted_values) == 1,
                         recovered_class_equal=len(recovered_values) == 1,
                         actual_class_size=len(peers),
                         actual_class_has_supplied_letter=any(crib[b][t] is not None for b, t in peers),
                         actual_class_has_correct_peer=any(text[b][t] == truth[b][t] for b, t in peers),
                         letter_pair_planted_to_recovered=pair, ciphertext_equivalent=True))
    runs = {}
    for body, positions in bodies.items():
        runs[body] = []
        for _, group in groupby(enumerate(positions), key=lambda item: item[1]-item[0]):
            run = [p for _, p in group]
            runs[body].append([run[0], len(run)])
    return dict(residual_cells=rows, runs_by_body=runs,
                letter_pairs=[[a, b, count] for (a, b), count in pairs.most_common()],
                classes=len({row["fact46_class_id"] for row in rows}),
                singleton_cells=sum(row["class_size"] == 1 for row in rows),
                classes_with_known_link=len({r["fact46_class_id"] for r in rows if r["class_has_supplied_letter"]}),
                draw_branch=draw["branch_id"],
                actual_class_total=len({tuple(group) for group in actual.values()}),
                actual_singleton_cells=sum(r["actual_class_size"] == 1 for r in rows),
                actual_cells_with_known_link=sum(r["actual_class_has_supplied_letter"] for r in rows),
                actual_cells_with_correct_peer=sum(r["actual_class_has_correct_peer"] for r in rows),
                copied_cells=sum(row["distance_to_window"] == 0 for row in rows),
                max_distance_to_window=max((r["distance_to_window"] for r in rows
                                            if r["distance_to_window"] is not None), default=None),
                closest_and_farthest_to_end=(None if not rows else [min(r["distance_to_end"] for r in rows),
                                                                    max(r["distance_to_end"] for r in rows)]))


def grade_cell(cell, cutoff, answer_hashes, geometry, draws, reference, discrepancies):
    from lr1434_score import Model, select
    from nm1399_run import physical
    from sc1409_replay_io import parse, text_hash

    spec = cell["cell"]
    case = parse(resolve_sealed(spec["packet"]))
    assets = ROOT / "generated/bg1565/solver/assets"
    case.lm, case.source_model = (str(assets / Path(p).name) for p in (case.lm, case.source_model))
    raw = read(resolve_sealed(cell["raw"]))
    pool = [json.loads(line) for line in resolve_sealed(cell["admitted_pool"]).read_text().splitlines()]
    assert len(pool) <= 400 and pool == raw["certificates"] and not raw["replay_rejections"]
    assert raw["arm"] == "E+P" and not raw["initial_families"].get("copy_ties")
    assert len({record["text_sha256"] for record in pool}) == len(pool)
    assert len(case.crib) == 9 and sum(map(len, case.crib)) == 1027
    if pool:
        choices, scoring = select(Model(case), pool, cutoff)
    else:
        choices, scoring = dict(C1=None, R2=None, R0_guarded=None), []
    c1 = choices["C1"]
    rule = "R2" if choices["R2"] is not None else "guarded R0" if c1 is not None else "abstain"
    readable = sum(row["old4"] >= -2.46 for row in scoring)
    sealed = cell["C1"]
    if (None if c1 is None else pool[c1]["text_sha256"]) != (sealed and sealed["text_sha256"]):
        discrepancies.append([cell["label"], "independent C1 hash", c1, sealed])
    if sealed is not None:
        assert read(resolve_sealed(sealed["witness"])) == pool[sealed["rank"]-1]["witness"]
    truth = None
    if spec["kind"] == "root":
        answer = ROOT / "generated/bg1565/evaluator" / f"{spec['plant']}.json"
        assert pin(answer)["sha256"] == answer_hashes[spec["plant"]]
        truth = read(answer)
        physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    elapsed_before_cert = raw["solver_startup_seconds"] + cell["charged_prior_seconds"]
    grades = []
    for rank, record in enumerate(pool, 1):
        witness = record["witness"]
        text = witness["plaintext"]
        physical(case.packet(), witness, text, case.names, case.moves)
        assert text_hash(text) == record["text_sha256"]
        residual = [] if truth is None else differences(text, truth["plaintext"])
        offsets = [0]
        for body in text:
            offsets.append(offsets[-1]+len(body))
        grades.append(dict(rank=rank, correct=None if truth is None else 1027-len(residual),
                           awake_seconds=elapsed_before_cert+record["seconds"], exact_messages=9,
                           certified_residual_positions=[offsets[m]+i for m, i, _, _ in residual],
                           text_sha256=record["text_sha256"]))
    assert grades == sorted(grades, key=lambda row: row["awake_seconds"])
    first = grades[0] if grades else None
    first_cpu = raw["first_certificate_cpu_seconds"]
    if first_cpu is not None and cell["charged_prior_cpu_seconds"] is not None:
        first_cpu += cell["charged_prior_cpu_seconds"]
    else:
        first_cpu = None
    selected = None if c1 is None else grades[c1]
    best = max(grades, key=lambda row: (row["correct"], -row["rank"])) if grades and truth else None
    hit = bool(truth and selected and selected["correct"] >= 1007)
    wrong = selected is not None and not hit
    silent = not truth and not readable and c1 is None and raw["status"] in {
        "UNSAT", "UNSAT_ROOT", "CAPPED", "EXHAUSTED", "TEXT_LIMIT"}
    miss = None if hit or not truth else "muddle" if grades else "wall"
    fields = dict(admitted=len(pool), C1_rule=rule, readable=readable, hit=hit, wrong_pick=wrong,
                  solver_status=raw["status"], first_certificate_awake_seconds=first and first["awake_seconds"],
                  first_certificate_cpu_seconds=first_cpu, tie_clauses=0)
    fields.update(dict(miss=miss) if truth else dict(silent=silent))
    for k, v in fields.items():
        if reference[k] != v and not (isinstance(v, float) and abs(reference[k]-v)<1e-9):
            discrepancies.append([cell["label"], k, reference[k], v])
    if selected is not None and reference["C1"] is not None and truth:
        for k in ("correct", "rank", "text_sha256", "exact_messages", "certified_residual_positions"):
            if selected[k] != reference["C1"][k]:
                discrepancies.append([cell["label"], f"C1.{k}", reference["C1"][k], selected[k]])
        if reference["C1"]["ciphertext_equivalent"] is not True:
            discrepancies.append([cell["label"], "C1.ciphertext_equivalent", False, True])
    subject = selected or best
    residual = (diagnose(pool[subject["rank"]-1]["witness"]["plaintext"], truth["plaintext"],
                         case.crib, geometry, draws[spec["plant"]]) if truth and subject and not hit else None)
    return dict(**fields, selected=selected, first=first, best=best, certificates=grades,
                residual_subject=("C1" if selected else "best available") if residual else None,
                residual=residual)


def regrade():
    deadline = stage_begin(1, 3000)
    seal, original = copy_and_verify()
    copy_index = [pin(path) for path in sorted(COPY.rglob("*")) if path.is_file()]
    checkpoint("COPY", status="VERIFIED", seal=pin(COPY / "OUTPUT_SEAL.json"),
               bytes=sum(row["bytes"] for row in copy_index), files=copy_index)
    cohort, protocol = read(GATE / "COHORT.json"), read(GATE / "PROTOCOL.json")
    assert protocol["rule"] == dict(messages=9, min_correct=1007, readability_fourgram_floor=-2.46,
                                    required_hits=3, roots=4, shuffle_picks=0, shuffle_readable=0,
                                    total=1027, wrong_picks=0)
    for spec in read(GATE / "PINS.json")["assets"]:
        verify(spec)
    guards, geometry = read(GUARDS)["cutoffs"]["worst_message"], geometry_index()
    geo, nominal, _ = geometry
    selected = repaired_classes(geo, geo["S3"]["edit_cells"])
    assert all(selected[cell] == sorted(map(tuple, group)) for cell, (_, group) in nominal.items())
    provenance = ROOT / "generated/bg1565/evaluator/draws.json"
    assert pin(provenance)["sha256"] == cohort["provenance_sha256"]
    draws = read(provenance)
    comparisons = []
    cells = {}
    for label in seal["order"]:
        assert awake() < deadline, "Stage 1 awake deadline"
        cells[label] = grade_cell(read(resolve_sealed(seal["completed"][label])), guards,
                                  cohort["answers_sha256"], geometry, draws,
                                  original["cells"][label], comparisons)
    hits = sum(r["hit"] for r in cells.values())
    wrong = sum(r["wrong_pick"] for r in cells.values())
    silent = sum(r.get("silent", False) for r in cells.values())
    verdict = "UNTIED360-PASS" if hits >= 3 and wrong == 0 and silent == 4 else "UNTIED360-FAIL"
    for k, v in dict(verdict=verdict, hits=hits, wrong_picks=wrong, silent_shuffles=silent).items():
        if original[k] != v:
            comparisons.append(["overall", k, original[k], v])
    certificate_receipt = OUT / "CERTIFICATES.jsonl"
    with certificate_receipt.open("w") as stream:
        for label, row in cells.items():
            certificates = row.pop("certificates")
            row["all_certificates_replayed"] = len(certificates)
            for certificate in certificates:
                stream.write(json.dumps(dict(cell=label, **certificate), separators=(",", ":")) + "\n")
    checkpoint("STAGE1", status="REGRADE-DIFFERS" if comparisons else "REGRADE-AGREES",
               gate=verdict, hits=hits, wrong_picks=wrong, silent_shuffles=silent,
               discrepancies=comparisons, cells=cells,
               certificate_receipt=pin(certificate_receipt),
               residual_coordinates="zero-based position, runs [start,length], end distance in letters",
               pipeline="sealed raw and admitted pools; frozen C1 scorer; independent physical replay")


if __name__ == "__main__":
    environment(WORK / "tmp")
    regrade()
