"""Measure planted-key exclusions from blind copy ties on opened Noita puzzles."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
import time
from unittest.mock import patch

from cr1413_common import definitions
from cr1558_rules import Evidence, close_intersect, pairs, partition, score
from ds1484_packets import decrypt, replay
from sc1409_replay_io import parse, text_hash, verify
from un1567_common import (Child, OUT, PYTHON, ROOT, WORK, begin, checkpoint, local_pin, read,
                           remaining, setup, verify_local, write)

AUDIT = WORK / "audit"
REPAIR_WORK = AUDIT / "replay"
GEOMETRY = Path("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
REPAIR_LIMIT = 5000
LANE1 = ROOT.with_name("NoitaEyePuzzle")
TRIM = ROOT / "results/tietrim360_1554_20261121"
CORROB = ROOT / "results/tiecorrob360_1558_20261121"
UNTIED = ROOT / "results/untiedgate330_1560_20261121"
LABELS = ("en0", "en1", "fi0", "fi1")
ROSTER = [f"{cohort}-{tag}" for cohort in (1544, 1554, 1558, 1560)
          for tag in (LABELS if cohort != 1560 else LABELS[:2])]
TRAIN = {"1544-en0", "1544-fi0", "1554-en1", "1554-fi1", "1558-en0", "1558-fi0", "1560-en1"}
EDGES = (5, 6, 7, 8, 10, 12, 16, 20)
REVISION = OUT / "AUDIT_REVISION.json"


def canonical(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def run_child(label, cap, *argv):
    if remaining() < cap + 180:
        raise TimeoutError(f"Need {cap} awake seconds and closeout time for {label}")
    child = Child(cap, lambda _: [PYTHON, "-B", Path(__file__), *argv], WORK / "tmp" / f"audit-{label}.log")
    try:
        while not child.poll():
            time.sleep(.25)
        receipt = child.receipt()
        if receipt["returncode"] or receipt["watchdog"]:
            log = child.log.read_text(errors="replace")[-1500:]
            raise RuntimeError(f"{label}: {receipt}\n{log}")
        return receipt
    finally:
        child.stop("interrupted")


def prepare_pipeline():
    scripts = ("eg1279_priors.py", "tk1310_common.py", "tk1310_calibrate.py", "tk1310_run.py",
               "tk1310_model.py", "tk1310_generator.py")
    for path in (GEOMETRY, *(Path("scripts") / name for name in scripts)):
        target = REPAIR_WORK / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / path, target)
    for name, record in read(CORROB / "STAGE2.json")["pipeline_builds"].items():
        target = REPAIR_WORK / f"generated/tk1310/{name}.dylib"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(verify_local(record["binary"]), target)
        verify(dict(record["binary"], path=str(target)))


def blind(input_path, destination, seed):
    scope = dict(WORK=REPAIR_WORK.parent, REPAIR_LIMIT=REPAIR_LIMIT, sys=sys, patch=patch,
                 read=read, write=write, canonical=canonical)
    definitions(ROOT / "scripts/cr1558_fresh.py", {"blind_child"}, scope)
    scope["blind_child"](Path(input_path), Path(destination), seed)


def copy_first(spec):
    relative = Path(spec["path"])
    assert relative.parts[:2] == ("generated", "ug1560")
    target = AUDIT / "lane1" / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        shutil.copy2(LANE1 / relative, target)
    verify(dict(spec, path=str(target)))
    return local_pin(target)


def inputs(label):
    cohort, tag = label.split("-")
    if cohort == "1544":
        archive = read(CORROB / "STAGE0.json")["cases"][f"1553-{tag}"]["input_pins"]
        cells = {key: archive[key] for key in ("packet", "root", "answer")}
        for kind, spec in cells.items():
            local = ROOT / "generated/ep1561/archive" / label / Path(spec["path"]).name
            cells[kind] = dict(spec, path=str(local.relative_to(ROOT)))
        return (dict(**cells, tie=archive["original_ties"], prior_repair=archive["raw"]),
                dict(packet=archive["null_packet"], prior_repair=archive["null_raw"]))
    if cohort == "1560":
        cohort = read(UNTIED / "COHORT.json")
        planted = cohort["plants"][tag]
        historical = read(UNTIED / f"STAGE5_{tag.upper()}.json")["derivation"]
        cell = dict(packet=planted["packet"], root=planted["root"], answer=planted["answer_commitment"],
                    repair=historical["repair"], tie=historical["ties"])
        null = {"packet": copy_first(cohort["null"]["packet"])} if cohort["null"]["matches"] == tag else None
        return {key: copy_first(spec) for key, spec in cell.items()}, null
    folder = TRIM if cohort == "1554" else CORROB
    planted = read(folder / "COHORT.json")["plants"][tag]
    plant = {key: planted[key] for key in ("packet", "root", "answer")}
    null = dict(packet=planted["null_packet"])
    history = read(folder / "STAGE2.json")
    for cell, row in ((plant, history["plants"][tag]), (null, history["shuffles"][tag])):
        if cohort == "1554":
            cell.update(tie=row["trimmed_tie_file"], prior_repair=row["raw"])
        else:
            cell.update(tie=row["tie_files"]["trimmed"], repair=row["repair_file"])
    return plant, null


def load_evidence(geometry, label, cell, case):
    if "repair" in cell:
        repair = cell["repair"]
        timing, seed = None, None
    else:
        seed = 1567000 + 2 * ROSTER.index(label.removesuffix("-shuffle")) + label.endswith("-shuffle")
        cipher = AUDIT / f"{label}-cipher.json"
        raw = AUDIT / f"{label}-repair.json"
        write(cipher, case.ciphertext)
        timing = run_child(label + "-repair", 420, "blind", cipher, raw, str(seed))
        repair = local_pin(raw)
    data = read(verify_local(repair))
    digest = data.get("repairs_sha256") or data["status"]["alternatives_sha256"]
    assert canonical(data["repairs"]) == digest
    evidence = Evidence(geometry, data["windows"], data["repairs"])
    groups = evidence.groups("C0")
    archived = None
    if cell.get("tie"):
        ties = read(verify_local(cell["tie"]))["nonsingleton_classes"]
        if "repair" in cell:
            assert pairs(ties) == pairs(groups), label
        elif not label.startswith("1544"):
            archived = ties
    if cell.get("prior_repair"):
        prior = read(verify_local(cell["prior_repair"]))
        prior_groups = Evidence(geometry, prior["windows"], prior["repairs"]).groups("C0")
        if archived is not None:
            assert pairs(archived) == pairs(prior_groups), label
        archived = prior_groups
    return evidence, groups, archived, dict(repair=repair, timing=timing, seed=seed,
                                            repairs_listed=len(evidence.holes), digest=digest,
                                            windows=len(evidence.windows), source=cell)


def splits(groups, plain):
    """Retain every equality true under the fixed key within each asserted class."""
    result = []
    for group in groups:
        bins = defaultdict(list)
        for b, t in group:
            bins[plain[b][t]].append((b, t))
        result.extend(bins.values())
    return result


def false_pairs(groups, plain):
    return {(a, b) for a, b in pairs(groups) if plain[a[0]][a[1]] != plain[b[0]][b[1]]}


def describe_false(evidence, groups, plain):
    bad = false_pairs(groups, plain)
    assert pairs(groups) - pairs(splits(groups, plain)) == bad
    nearest = {}
    for pair, supports in evidence.direct.items():
        distance = min(support[2] for support in supports)
        for cell in pair:
            nearest[cell] = min(nearest.get(cell, distance), distance)
    asserted = {(tuple(group[0]), tuple(c)) for group in groups for c in group[1:]}
    listed = len(evidence.holes)
    rows = []
    for a, b in sorted(bad):
        direct = evidence.direct.get((a, b), ())
        rows.append(dict(pair=(a, b), directly_asserted=(a, b) in asserted,
                         direct_supports=direct,
                         minimum_direct_edge_distance=min((s[2] for s in direct), default=None),
                         nearest_window_edge_by_endpoint=[nearest.get(a), nearest.get(b)],
                         direct_active_repairs=evidence.active.get((a, b), 0),
                         both_endpoints_unedited_repairs=sum(a not in branch and b not in branch
                                                           for branch in evidence.holes),
                         connected_repairs_after_trim=listed, listed_repairs=listed))
    return rows


def revise(evidence, threshold, full_support):
    retained = {pair for pair in evidence.trimmed
                if min(row[2] for row in evidence.direct[pair]) > threshold
                and (not full_support or evidence.active[pair] == len(evidence.holes))}
    return close_intersect(evidence.lengths, evidence.background, retained, evidence.holes)


def keyed(packet, root, answer, variants, destination):
    from ct1544_worker import ARM, add_equalities, matches
    import kn25_1493_eager as eager
    from kn25_1493_checks import assumptions, extract
    from nm1399_run import physical
    from pysat.solvers import Cadical300
    from sc1409_replay_sat import FALSE
    from sc1409_sat import SEED

    case, key = parse(packet), read(answer)
    assert len(replay(case.packet(), key)) == 1027
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    checks = {}
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = eager.build(solver, case, read(root), ARM)
        given = assumptions(model, key)
        assert given and FALSE not in given
        assert solver.solve(assumptions=given)
        assert extract(model, solver, "eager")[0] == key
        equality = model.formula.equality
        selectors = {}
        for name, groups in read(variants).items():
            selector = model.formula.fresh()
            selectors[name] = selector
            with patch.object(model.formula, "equality", lambda _, a, b: equality(selector, a, b)):
                add_equalities(model, groups)
        for name, groups in read(variants).items():
            sat = solver.solve(assumptions=given + [s if k == name else -s for k, s in selectors.items()])
            assert sat == matches(key["plaintext"], groups)
            if sat:
                assert extract(model, solver, "eager")[0] == key
            checks[name] = "SAT" if sat else "UNSAT"
    write(Path(destination), dict(untied="SAT", variants=checks, exact_messages=9))


def valid_case(case, expected):
    assert case.n == 29 and case.a == 27
    assert list(map(len, case.ciphertext)) == expected
    assert sum(x is not None for row in case.crib for x in row) in (330, 360)


def group_stats(groups, crib, plain, background):
    row = score(groups, crib, plain)
    row["pairs_above_background"] = len(pairs(groups) - background)
    return row


def revision_groups(evidence, recipe, base_pairs):
    if not recipe:
        return {}
    variants = {name: revise(evidence, desc["edge_distance"], desc["full_direct_repair_support"])
                for name, desc in recipe.items()}
    assert all(pairs(groups) <= base_pairs for groups in variants.values())
    return variants


def audit_case(label, geometry, recipes, training):
    from collections import Counter

    cell, null = inputs(label)
    files = {kind: verify_local(cell[kind]) for kind in ("packet", "root", "answer")}
    case = parse(files["packet"])
    valid_case(case, geometry["lengths"])
    evidence, baseline, archived, receipt = load_evidence(geometry, label, cell, case)
    base_pairs = pairs(baseline)
    background = pairs(partition(evidence.lengths, evidence.background))
    assert len(background) == 257 and background <= base_pairs
    key = read(files["answer"])
    plain = key["plaintext"]
    assert len(replay(case.packet(), key)) == 1027
    details = describe_false(evidence, baseline, plain)
    variants = revision_groups(evidence, recipes, base_pairs)
    formula = {"trim4": baseline}
    if archived is not None and pairs(archived) != base_pairs:
        formula["archived_trim4"] = archived
    if details:
        formula["drop_only_false_pairs"] = splits(baseline, plain)
    if not training:
        formula.update(variants)

    grid, result = (AUDIT / f"{label}-{name}.json" for name in ("formula", "keyed"))
    write(grid, {name: [g for g in groups if len(g) > 1] for name, groups in formula.items()})
    timing = run_child(label + "-keyed", 150, "keyed", files["packet"], files["root"], files["answer"], grid, result)
    checks = read(result)
    assert (checks["variants"]["trim4"] == "UNSAT") == bool(details)
    if details:
        assert checks["variants"]["drop_only_false_pairs"] == "SAT"
    row = dict(ciphertext_sha256=text_hash(case.ciphertext), known_letters=sum(x is not None
               for body in case.crib for x in body), baseline=group_stats(baseline, case.crib, plain, background),
               archived=group_stats(archived, case.crib, plain, background) if archived is not None else None,
               revisions={name: group_stats(g, case.crib, plain, background) for name, g in variants.items()},
               false_pairs=details,
               repair=receipt, checks=checks, timing=timing)

    if null:
        control_label = label + "-shuffle"
        control = parse(verify_local(null["packet"]))
        valid_case(control, geometry["lengths"])
        assert control.crib == case.crib
        background_cells = {cell for pair in background for cell in pair}
        for b, (actual, shuffled) in enumerate(zip(case.ciphertext, control.ciphertext, strict=True)):
            assert Counter(actual) == Counter(shuffled)
            assert all(x != y for x, y in zip(shuffled, shuffled[1:]))
            assert all(actual[t] == shuffled[t] for t, v in enumerate(case.crib[b])
                       if v is not None or (b, t) in background_cells)
        shuffle_ev, shuffle_groups, shuffle_archived, shuffle_receipt = load_evidence(geometry, control_label, null, control)
        shuffle_pairs = pairs(shuffle_groups)
        assert background <= shuffle_pairs
        shuffle_revisions = revision_groups(shuffle_ev, recipes, shuffle_pairs)
        shuffle_plain = decrypt(control.ciphertext, key["q"], key["T"], control.readers, control.crib)
        # With a fixed legal deck and move rows the read rule is deterministic.
        # A failed fixed-key shuffle decode is already UNSAT before any copy constraints.
        def statuses(groups):
            return "SAT" if shuffle_plain is not None and not false_pairs(groups, shuffle_plain) else "UNSAT"

        row["shuffle"] = dict(ciphertext_sha256=text_hash(control.ciphertext), repair=shuffle_receipt,
                              baseline=group_stats(shuffle_groups, control.crib, plain, background),
                              archived=(group_stats(shuffle_archived, control.crib, plain, background)
                                        if shuffle_archived is not None else None),
                              revisions={name: group_stats(g, control.crib, plain, background)
                                         for name, g in shuffle_revisions.items()},
                              fixed_parent_key_untied="SAT" if shuffle_plain is not None else "UNSAT",
                              fixed_parent_key_tied=statuses(shuffle_groups),
                              fixed_parent_key_revised={name: statuses(g) for name, g in shuffle_revisions.items()})
    return row


def candidates():
    for name, full in (("wider_edge_trim", False), ("wider_trim_full_support", True)):
        for edge in ((4, *EDGES) if full else EDGES):
            yield f"{name}-{edge}", dict(edge_distance=edge, full_direct_repair_support=full)


def summarize(rows, names):
    def aggregate(data, name):
        stats = [row["baseline"] if name == "trim4" else row["revisions"][name] for row in data]
        return dict(cases=len(stats), incompatible=sum(s["wrong_pairs"] > 0 for s in stats),
                    pairs=sum(s["pairs"] for s in stats),
                    pairs_above_background=sum(s["pairs_above_background"] for s in stats),
                    wrong_pairs=sum(s["wrong_pairs"] for s in stats),
                    conflicting_crib_classes=sum(s["conflicting_crib_classes"] for s in stats))
    result = {}
    for name in ("trim4", *names):
        result[name] = dict(plants=aggregate(list(rows.values()), name),
                            shuffles_against_original_text=aggregate([x["shuffle"] for x in rows.values()
                                                                     if "shuffle" in x], name))
    return result


def learn(train):
    menu = dict(candidates())
    stats = summarize(train, menu)
    winners = {}
    for family in ("wider_edge_trim", "wider_trim_full_support"):
        def order(name):
            row = stats[name]["plants"]
            return row["incompatible"], -(row["pairs"] - row["wrong_pairs"]), menu[name]["edge_distance"]

        name = min((name for name in menu if name.startswith(family + "-")), key=order)
        winners[name] = menu[name]
    return winners, stats


def audit(part):
    train = part == "train"
    stage = "STAGE4_TRAIN" if train else "STAGE4"
    begin(stage, reserve=700)
    AUDIT.mkdir(parents=True, exist_ok=True)
    prepare_pipeline()
    geometry = read(ROOT / GEOMETRY)
    selected = [label for label in ROSTER if (label in TRAIN) == train]
    recipes = dict(candidates()) if train else read(REVISION)["recipes"]
    folder = OUT / ("AUDIT_TRAIN.json" if train else "AUDIT_HOLDOUT.json")
    rows = {}
    try:
        for label in selected:
            rows[label] = audit_case(label, geometry, recipes, train)
            write(folder, dict(rows=rows, complete=len(rows) == len(selected)))
            print(label, "false pairs", rows[label]["baseline"]["wrong_pairs"], flush=True)
    except Exception as error:
        checkpoint(stage, status="INCOMPLETE", completed=list(rows), error=repr(error))
        raise
    assert len({x["ciphertext_sha256"] for x in rows.values()}) == len(rows)
    counts = summarize(rows, recipes)
    if train:
        winners, _ = learn(rows)
        write(REVISION, dict(recipes=winners, train=selected, holdout=[p for p in ROSTER if p not in TRAIN],
                             training=local_pin(folder), development_scores=counts,
                             selection="Minimize excluded training keys, maximize retained true pairs, then use the lowest edge distance."))
        checkpoint(stage, status="FROZEN", revision=local_pin(REVISION), cases=len(rows), recipes=winners)
    else:
        develop = read(OUT / "AUDIT_TRAIN.json")["rows"]
        assert not {x["ciphertext_sha256"] for x in develop.values()} & {x["ciphertext_sha256"] for x in rows.values()}
        all_rows = develop | rows
        combined = summarize(all_rows, recipes)
        checksum = dict(train=local_pin(OUT / "AUDIT_TRAIN.json"), holdout=local_pin(folder),
                        revision=local_pin(REVISION))
        fixed_nulls = [x["shuffle"]["fixed_parent_key_untied"] for x in all_rows.values() if "shuffle" in x]
        checkpoint(stage, status="COMPLETE", holdout=counts, combined=combined,
                   archive_rollup=dict(cases=sum(x["archived"] is not None for x in all_rows.values()),
                                       incompatible=sum(x["archived"]["wrong_pairs"] > 0 for x in all_rows.values()
                                                        if x["archived"] is not None)),
                   fixed_parent_key_nulls=dict(cases=len(fixed_nulls), untied_sat=fixed_nulls.count("SAT")),
                   pins=checksum, no_gate_credit=True)


if __name__ == "__main__":
    setup()
    action, *args = sys.argv[1:]
    if action == "blind":
        blind(*args)
    elif action == "keyed":
        keyed(*args)
    else:
        assert action in {"train", "holdout"} and not args
        audit(action)
