"""Frozen synthetic development ladder and gated follow-ups for step 1971."""
from collections import deque
import gzip
from hashlib import sha256
import json
from pathlib import Path
from secrets import randbits
import shutil
from statistics import median
import subprocess
from time import sleep

from bc1958_run import (
    alignment, command, compile_native, crib_cells, frozen_book_paths,
    load_case, postfork_shuffle, pushed_commit,
)
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, verify, write
from jl1966_cases import pattern, rotate
from ml1971_toys import BINARY, OUT, SOURCE, WORK, begin, checkpoint, clock, prepare
from ra1941_practice import (
    A, FRAME, N, WIDTH, adjacent_count, encode, key, parse_body,
    practice_recipe, prefix_lengths, tokens,
)
from sf1965_near import variants
from sf1965_run import PRACTICE, SITEHIT, agreement, frozen_prior, replay

PRACTICE_PACKETS = ROOT / "results/joinlow_1966_20261128/PRACTICE_PACKETS.json"
SYMMETRY = ROOT / "results/joinlow_1966_20261128/SYMMETRY_TOYS.json"
LABELS = ("EN1", "FI1")
FRESH_LABELS = ("EN1", "EN2", "FI1", "FI2")
LADDER = (24, 18, 12)
CONTROL_KINDS = ("W4", "L1249", "shuffle", "wrong")
CASE_CPU, CONTROL_CPU, NEAR_CPU = 1200, 600, 240
WORKERS = 2
NEAR_COUNTS = {"boundary": 1, "letter": 2, "two-edit": 1, "fork-swap": 1}
SEEDS = OUT / "FRESH_SEEDS.json"


def packet(body, prefixes, partial=None):
    n, a = body["n"], body["reader_count"]
    cipher = body["ciphertext"]
    return dict(n=n, a=a, width=body["width"], ciphertext=cipher, sites=[-1] * (a - 1) + [0],
                q=[-1] * n, separator_row=partial if partial is not None else [-1] * n,
                crib=[prefix + [None] * (len(row) - len(prefix))
                      for prefix, row in zip(prefixes, cipher, strict=True)])


def development():
    return {tag: load_case(frozen_prior(), tag, "plant")[1] for tag in LABELS}


def practice_case(packets, label, k, kind, answers, m8=False):
    spec = packets["inputs"][f"{k}/{label}/{kind if kind != 'wrong' else 'plant'}"]
    body = packets["bodies"][spec["body"]]
    prefixes = packets["patterns"][spec["crib"]]
    truth = answers[label]
    if kind == "wrong":
        incorrect = packets["patterns"][f"{k}/{label}/wrong-crib"]
        assert [[x == 26 for x in row] for row in prefixes] == [
            [x == 26 for x in row] for row in incorrect]
        assert prefixes != incorrect
        prefixes = incorrect
    partial = None
    if m8:
        normalized = rotate(truth, truth["sites"][-1])["separator_row"]
        sources = sorted((p for p, dst in enumerate(normalized) if p != dst),
                         key=lambda p: sha256(f"ML1971/M8/{label}/{p}".encode()).digest())[:8]
        # The wire row is inverse to the native source-to-destination arrows.
        partial = [-1] * body["n"]
        for p in sources:
            partial[p] = normalized[p]
    return packet(body, prefixes, partial)


def tokenized_truth(case, truth, k):
    crib, names = pattern([line[:k] for line in truth["plaintext"]], case["a"] - 1)
    assert crib == [line[:k] for line in case["crib"]]
    remaining = iter(sorted(set(range(case["a"])) - set(names.values())))
    for name in range(case["a"]):
        if name not in names:
            names[name] = next(remaining)
    return dict(plaintext=[[names[x] for x in row] for row in truth["plaintext"]])


def data_pins():
    history = frozen_prior()
    paths = [SOURCE, Path(__file__), ROOT / "scripts/ml1971_toys.py", PRACTICE_PACKETS, SYMMETRY,
             ROOT / FRAME, PRACTICE / "PRACTICE_FREEZE.json", SITEHIT / "STAGE0.json",
             OUT / "START.json", OUT / "STAGE0.json", OUT / "STAGE1.json"]
    paths.extend(ROOT / f"scripts/{name}.py" for name in (
        "bc1958_run", "bi1954_run", "sh1950_run", "jl1966_cases", "sf1965_run", "sf1965_near",
        "sf1965_fresh_1941", "ft1578_runtime", "ra1941_practice", "ra1941_model",
        "ra1941_sources", "cz1760_packets", "eg1279_generator", "cd1917_intake"))
    paths.extend(ROOT / history["plants"][label][kind]["path"]
                 for label in LABELS for kind in ("answer",))
    paths.extend(ROOT / history["plants"][label]["packets"]["plant"]["path"] for label in LABELS)
    paths.extend(frozen_book_paths())
    return [pin(p) for p in paths]


def freeze():
    assert read(OUT / "STAGE1.json")["status"] == "PASS" and not (OUT / "FREEZE.json").exists()
    begin("FREEZE")
    packets, answers = read(PRACTICE_PACKETS), development()
    cells = {str(k): {label: crib_cells(practice_case(packets, label, k, "plant", answers), k)
                      for label in LABELS} for k in LADDER}
    # Verify that all gated controls can be constructed before freezing.
    for k in LADDER:
        for label in LABELS:
            dev = practice_case(packets, label, k, "plant", answers)
            tokenized_truth(dev, answers[label], k)
            for kind in CONTROL_KINDS:
                practice_case(packets, label, k, kind, answers)
    write(OUT / "FREEZE.json", dict(
        solver="ml1971-v1", encoding="Partial shared injection, with demand-driven row branching "
        "and exact support bounds, keeps the 1965 glyph and reader propagation reusable.",
        propagation="Glyph paths constrain arrows at forced spaces with a singleton input or "
        "output. Disjoint path endpoints require support hits. Perfect matching, support packing, "
        "and fixed points precede branching. Retain the exact 1965 crib graph wherever the motion "
        "map is initially complete. Use deterministic fragments for reader footprints.",
        branch_order="Prefer a touched move row with at most eight destinations if it is no wider "
        "than the best reset-glyph domain. Use domain size, descending touch count, then source "
        "index to order rows, and diagonal then ascending destination within each row. Otherwise "
        "use sf1965-v1 reset and action branching. Complete remaining move rows at terminal paths.",
        compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
        files=data_pins(), executable=pin(BINARY), law="Separator16", supplied=[],
        gauge="space site 0 using step 1966 Stage 0 rotation; no key information supplied",
        rank_scores="All zero; no language ranking.", copy_window_clauses=False,
        ladder=LADDER, distinct_opening_tree_cells=cells, workers=WORKERS, key_limit=0,
        ladder_rule="K24 for both. Descend only while the previous rung reads both. "
        "Use the smallest rung with any read for the follow-ups. If neither K24 reads "
        "and both completed their CPU budgets or exhausted, run K24 M8 on both.",
        m8="In the rotated gauge, supply only the eight nonidentity pull-row entries with "
        "smallest SHA-256 of ML1971/M8/{EN1 or FI1}/{entry index}. Branch counts and peak "
        "bound arrows include speculative branches. M8 earns no fully withheld read credit.",
        case_cpu_seconds=CASE_CPU,
        read_rule="Select the first legal representative. Require >=98% agreement after one "
        "bijection of uncribbed letters, retaining space and opening classes. Independently "
        "replay all witnesses and the selected aligned witness on all nine messages. Count "
        "plaintext replay classes up to uncribbed renaming, with a lower bound when capped.",
        controls=dict(kinds=CONTROL_KINDS, per_kind=2, cpu_seconds=CONTROL_CPU,
                      rule="Pass if all eight exhausted or reached their CPU cap with zero keys. "
                      "Report caps distinctly. Keep the space schedule in the two wrong patterns."),
        fresh=dict(labels=FRESH_LABELS, required_reads=3, case_cpu_seconds=CASE_CPU,
                   shuffle_cpu_seconds=CONTROL_CPU,
                   rule="Run only after control pass. Draw and push four new seed sets after "
                   "freeze and before generation. Use step 1941 with step 1965's corrected repeat "
                   "handling and one adjacency-matched shuffle per plant. Opened feasibility only."),
        near=dict(counts_per_deck=NEAR_COUNTS, cpu_seconds=NEAR_CPU, minimum_awake_left=1800,
                  rule="Run at the lowest reading rung, if available, with the first eligible "
                  "patterns in 1965's frozen order. Compare any key after one ordinary-letter "
                  "renaming, preserving space. Treat a wrong-pattern key as a false read candidate."),
        no_eye_run=True, checkpoint=clock()))


def check_freeze():
    plan = read(OUT / "FREEZE.json")
    assert plan["ladder"] == list(LADDER) and plan["case_cpu_seconds"] == CASE_CPU
    for spec in plan["files"]:
        verify(spec)
    if not BINARY.exists():
        compile_native(SOURCE, BINARY)
    verify(plan["executable"], BINARY)
    return pushed_commit(OUT / "FREEZE.json")


def compress_keys(raw):
    compressed = raw.with_suffix(".jsonl.gz")
    with raw.open("rb") as source, compressed.open("wb") as output:
        with gzip.GzipFile(filename="", fileobj=output, mode="wb", compresslevel=1, mtime=0) as archive:
            shutil.copyfileobj(source, archive)
    return pin(compressed)


def grade(paths, case, truth, k, near=False):
    result = read(paths["receipt"])
    distinct = crib_cells(case, k)
    assert result["crib_cells"] == distinct
    trajectories = set()
    first, count = None, 0
    class_hashes = set()
    fixed = {x for row in case["crib"] for x in row if x is not None} | {case["a"] - 1}
    correct_range = []
    for raw in paths["keys"].open():
        key = json.loads(raw)
        replay(case, key, trajectories)
        count += 1
        if first is None:
            first = key
        dynamic = {}
        normalized = bytes(x if x in fixed else dynamic.setdefault(x, case["a"] + len(dynamic))
                           for line in key["plaintext"] for x in line)
        class_hashes.add(sha256(normalized).digest())
        if near:
            correct_range.append(alignment(key["plaintext"], truth["plaintext"], {case["a"] - 1},
                                           case["a"])[0])
    assert result["mechanical_keys"] == result["saved_witnesses"] == count
    if result["exact_text_count"]:
        assert result["distinct_text_orbits_counted"] == len(class_hashes)
    files = {field: pin(path) for field, path in paths.items()}
    if files["keys"]["bytes"] > 16 * 1024**2:
        files["compressed_keys"] = compress_keys(paths["keys"])
    matched, differences, renaming = None, None, None
    if first is not None:
        selected = paths["keys"].with_name("selected.json")
        write(selected, first)
        files["selected"] = pin(selected)
        if truth is not None and not near:
            normalized = tokenized_truth(case, truth, k)
            matched, _, differences, renaming = agreement(case, first, normalized)
    total = sum(map(len, case["ciphertext"]))
    return dict(k=k, distinct_crib_cells=distinct, total_characters=total, solver=result,
                read=matched is not None and 100 * matched >= 98 * total,
                aligned_agreement=matched, certified_residual_positions=differences,
                renaming=renaming, all_messages_reencrypted=bool(count),
                replay_class_count=len(class_hashes), replay_class_count_exact=result["exhausted"],
                near_agreement_range=[min(correct_range), max(correct_range)] if correct_range else None,
                pins=files)


def run_batch(group, tasks, k, limit, end, commit, near=False):
    path = OUT / f"{group}.json"
    output = read(path) or dict(status="RUNNING", freeze_commit=commit, opening_cells_per_message=k,
                               case_cpu_seconds=limit, planned=[t[0] for t in tasks], cases={})
    rows = output["cases"]
    pending = deque(task for task in tasks if task[0] not in rows)
    active = {}
    write(path, output)
    try:
        while active or (pending and awake() < end):
            free_disk()
            while pending and len(active) < WORKERS and awake() < end:
                tag, case, truth = pending.popleft()
                paths = prepare(group, tag, case)
                if read(paths["receipt"]) is not None:
                    active[tag] = (None, paths, case, truth)
                    continue
                with paths["errors"].open("w") as errors:
                    child = subprocess.Popen(command(BINARY, paths, limit, end), cwd=ROOT, stderr=errors)
                active[tag] = (child, paths, case, truth)
            finished = False
            for tag, (child, paths, case, truth) in list(active.items()):
                code = child.poll() if child is not None else 0
                if code is None:
                    continue
                if code:
                    raise RuntimeError(f"{group}/{tag}: native solver failed, see {paths['errors']}")
                del active[tag]
                rows[tag] = grade(paths, case, truth, k, near)
                write(path, output)
                if "compressed_keys" in rows[tag]["pins"]:
                    paths["keys"].unlink()
                info = rows[tag]["solver"]
                print(f"{group} {tag}: {info['status']} at {info['cpu_seconds']:.3f} CPU s, "
                      f"{info['nodes']} nodes, {info['mechanical_keys']} keys, "
                      f"{info['peak_learned_move_arrows']} peak learned arrows", flush=True)
                finished = True
            if active and not finished:
                sleep(2)
    finally:
        for child, *_ in active.values():
            if child is not None and child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
    output.update(unstarted=[t[0] for t in pending], checkpoint=clock())
    output["status"] = "AWAKE_LIMIT" if pending or any(
        row["solver"]["cap_reason"] == "AWAKE" for row in rows.values()) else "COMPLETE"
    write(path, output)
    return output


def ladder():
    end, commit = begin("STAGE2"), check_freeze()
    packets, answers = read(PRACTICE_PACKETS), development()
    rungs, lowest = [], None
    anatomy = None
    for k in LADDER:
        group = f"K{k:02}"
        tasks = [(label, practice_case(packets, label, k, "plant", answers), answers[label])
                 for label in LABELS]
        batch = run_batch(group, tasks, k, CASE_CPU, end, commit)
        reads = [label for label, row in batch["cases"].items() if row["read"]]
        rungs.append(dict(k=k, reads=reads, status=batch["status"]))
        if reads:
            lowest = k
        checkpoint("STAGE2", status="IN_PROGRESS", rungs=rungs, lowest_reading_k=lowest)
        if batch["status"] != "COMPLETE" or len(reads) != len(LABELS):
            break
    if lowest is None and rungs[0]["status"] == "COMPLETE":
        begin("M8")
        tasks = [(label, practice_case(packets, label, 24, "plant", answers, m8=True), answers[label])
                 for label in LABELS]
        anatomy = run_batch("M8", tasks, 24, CASE_CPU, end, commit)["status"]
    checkpoint("STAGE2", status="AWAKE_LIMIT" if "AWAKE_LIMIT" in (batch["status"], anatomy)
               else "COMPLETE", rungs=rungs, lowest_reading_k=lowest, anatomy=anatomy,
               freeze_commit=commit)


def controls():
    end = begin("STAGE3")
    k = read(OUT / "STAGE2.json")["lowest_reading_k"]
    if k is None:
        checkpoint("STAGE3", status="GATED", reason="No fully withheld rung read")
        return
    commit = check_freeze()
    packets, answers = read(PRACTICE_PACKETS), development()
    tasks = [(f"{label}-{kind}", practice_case(packets, label, k, kind, answers), None)
             for kind in CONTROL_KINDS for label in LABELS]
    batch = run_batch("CONTROLS", tasks, k, CONTROL_CPU, end, commit)
    rows = [row["solver"] for row in batch["cases"].values()]
    keyed = sum(row["mechanical_keys"] > 0 for row in rows)
    passed = batch["status"] == "COMPLETE" and not keyed
    checkpoint("STAGE3", status="PASS" if passed else "FAIL", k=k, keyed=keyed,
               keyless=sum(row["status"] == "KEYLESS" for row in rows), capped=sum(
                   row["status"] == "CAPPED" for row in rows), unstarted=batch["unstarted"])


def fresh_draw():
    begin("STAGE4")
    if read(OUT / "STAGE3.json")["status"] != "PASS":
        checkpoint("STAGE4", status="GATED", reason="Development controls did not pass", read=0, run=0)
        return
    assert not SEEDS.exists()
    commit = check_freeze()
    write(SEEDS, dict(freeze_commit=commit, checkpoint=clock(),
                     seeds={label: {kind: randbits(64) for kind in ("source", "bank", "move", "shuffle")}
                            for label in FRESH_LABELS}))


def fresh_cases(k, seeds):
    frame = read(ROOT / FRAME)["framing"]
    openings = [tuple(row) for row in frame["opening_pairs"]]
    recipe = practice_recipe(openings, frame["opening_tree"])
    recipe["A"] = A
    books = read(PRACTICE / "PRACTICE_FREEZE.json")["book_pins"]
    used = list(development().values())
    tasks, draws = [], {}
    for label in FRESH_LABELS:
        spec, draw = books[label], seeds[label]
        path = SITEHIT / "generated" / f"pg{spec['id']}.txt"
        verify(spec["raw"], path)
        body = parse_body(path.read_text(encoding="utf-8-sig"))[1]
        assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
        plain, offsets = recipe["tree_source"](tokens(body[len(body)//4:3*len(body)//4]),
                                               draw["source"], "P")
        q, rows, sites = key("Separator16", draw["bank"], draw["move"])
        cipher = encode(sites, q, rows, plain)
        assert list(map(len, cipher)) == frame["lengths"]
        assert prefix_lengths(plain) == prefix_lengths(cipher) == openings
        assert all(plain != previous["plaintext"] and q != previous["q"] for previous in used)
        key_data = dict(q=q, sites=sites, separator_row=rows[-1], plaintext=plain)
        used.append(key_data)
        answer = WORK / "fresh-answers" / f"{label}.json"
        answer.parent.mkdir(parents=True, exist_ok=True)
        write(answer, key_data)
        prefixes, _ = pattern([line[:k] for line in plain], A - 1)
        common = dict(n=N, reader_count=A, width=WIDTH, ciphertext=cipher)
        base = packet(common, prefixes)
        shuffled, attempts = postfork_shuffle(base, k, draw["shuffle"])
        adjacency = list(map(adjacent_count, cipher))
        assert list(map(adjacent_count, shuffled)) == adjacency
        tasks.append((label, base, key_data))
        tasks.append((f"{label}-shuffle", packet(common | dict(ciphertext=shuffled), prefixes), None))
        draws[label] = dict(answer=pin(answer), public_source=pin(path), offsets=offsets,
                            adjacency=adjacency, shuffle_attempts=attempts)
    return tasks, draws


def fresh():
    end, commit = begin("STAGE4"), check_freeze()
    assert read(OUT / "STAGE3.json")["status"] == "PASS"
    seed_commit = pushed_commit(SEEDS)
    seed_data = read(SEEDS)
    assert seed_data["freeze_commit"] == commit
    k = read(OUT / "STAGE2.json")["lowest_reading_k"]
    tasks, draws = fresh_cases(k, seed_data["seeds"])
    write(OUT / "FRESH_DRAWS.json", dict(draws=draws, seeds_commit=seed_commit, checkpoint=clock()))
    plants = run_batch("FRESH", [t for t in tasks if t[2] is not None], k, CASE_CPU, end, commit)
    nulls = run_batch("FRESH_SHUFFLES", [t for t in tasks if t[2] is None], k, CONTROL_CPU, end, commit)
    count = sum(row["read"] for row in plants["cases"].values())
    cap = "AWAKE_LIMIT" in (plants["status"], nulls["status"])
    checkpoint("STAGE4", status="AWAKE_LIMIT" if cap else "OPENED_PASS" if count >= 3 else "OPENED_FAIL",
               read=count, run=len(plants["cases"]),
               nulls_with_keys=sum(row["solver"]["mechanical_keys"] > 0 for row in nulls["cases"].values()),
               nulls_capped=sum(row["solver"]["status"] == "CAPPED" for row in nulls["cases"].values()))


def near():
    end = begin("STAGE5")
    k = read(OUT / "STAGE2.json")["lowest_reading_k"]
    timing = read(OUT / "START.json")
    stage = read(OUT / "STAGE5_START.json")
    remaining = timing["start_awake"] + timing["hard_awake_seconds"] - stage["awake_clock"]
    if k is None or remaining < 1800:
        checkpoint("STAGE5", status="GATED", reason="No reading rung" if k is None else "Under 30 awake minutes")
        return
    commit = check_freeze()
    packets, answers = read(PRACTICE_PACKETS), development()
    plan, tasks = {}, []
    for label in LABELS:
        spec = packets["inputs"][f"{k}/{label}/plant"]
        body = packets["bodies"][spec["body"]]
        pool = variants(body["ciphertext"], answers[label]["plaintext"], k, label)
        for kind, count in NEAR_COUNTS.items():
            accepted = 0
            for opening, edits, conflicts in pool[kind]:
                prefixes, _ = pattern(opening, A - 1)
                planted = packets["patterns"][spec["crib"]]
                if prefixes == planted:
                    continue
                accepted += 1
                tag = f"{label}-{kind}-{accepted}"
                tasks.append((tag, packet(body, prefixes), answers[label]))
                plan[tag] = dict(edits=edits, opening_tree_conflicts=conflicts)
                if accepted == count:
                    break
            assert accepted == count, (label, kind, accepted)
    write(OUT / "NEAR_PLAN.json", dict(plan=plan, checkpoint=clock()))
    tasks.sort(key=lambda task: task[0][4:])
    batch = run_batch("NEAR", tasks, k, NEAR_CPU, end, commit, near=True)
    rows = batch["cases"]
    exhausted = [row["solver"]["cpu_seconds"] for row in rows.values() if row["solver"]["status"] == "KEYLESS"]
    checkpoint("STAGE5", status=batch["status"], run=len(rows), planned=len(tasks),
               exhausted=len(exhausted), exhausted_share=len(exhausted)/len(rows) if rows else None,
               median_exhaustion_cpu_seconds=median(exhausted) if exhausted else None,
               capped=[tag for tag, row in rows.items() if row["solver"]["status"] == "CAPPED"],
               false_keys=[tag for tag, row in rows.items() if row["all_messages_reencrypted"]])


if __name__ == "__main__":
    import sys

    environment(WORK / "tmp")
    {"freeze": freeze, "ladder": ladder, "controls": controls, "draw": fresh_draw,
     "fresh": fresh, "near": near}[sys.argv[1]]()
