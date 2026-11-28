"""Prepare, freeze, dispatch and grade the step 1992 synthetic panels."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations, groupby
import json
from random import Random
import shutil
from statistics import median
from subprocess import TimeoutExpired
from time import sleep

from bc1958_run import DEV, PRACTICE, SITEHIT, load_case, pushed_commit
from cc1976_followup import FRESH_LABELS, consistent, masks, schedule_tree, shifts, with_schedule
from cc1976_run import crib_case, explicit_clues, frozen_prior
from ra1941_practice import (
    A, FRAME, N, WIDTH, encode, key, packet, parse_body,
    practice_recipe, prefix_lengths, tokens, witness,
)
from sf1965_run import agreement
from ss1992_run import (
    BINARY, CAP, OLD, OUT, ROOT, WORK, archived, awake, begin, check_witness,
    checkpoint, clock, environment, execute, launch, pin, prepare, read, verify, write,
)

K = 12
STAGE2_TAGS = ("EN1", "FI1", "EN1-W4", "FI1-W4", "EN1-shuffle", "FI1-shuffle")
NEAR_CAP = 120
FINNISH_LIST_SIZES = (3621, 44559)
ROLES = ("source", "bank", "move", "shuffle")


def seed(*parts):
    return int.from_bytes(sha256("/".join(map(str, ("SS1992", *parts))).encode()).digest()[:8], "big")


def prepare_input(group, tag, case, source=None):
    paths = prepare(group, tag, case, source)
    return {role: pin(paths[role]) for role in ("input", "wire")}


def paths_for(group, tag, pins, export=False, end=None):
    folder = WORK / group / tag
    paths = {role: ROOT / verify(pins[role])["path"] for role in ("input", "wire")}
    paths.update({role: folder / filename for role, filename in
                  dict(keys="keys.jsonl", receipt="status.json", progress="progress.jsonl",
                       errors="stderr.txt", pairs="pairs.txt").items()})
    if export:
        status = execute(paths, 0, end, pairs=True)
        assert status["nodes"] == 0 and (status["cap_reason"] == "CPU" or status["exhausted"])
        for role in ("keys", "receipt", "progress", "errors"):
            paths[role].unlink()
    return paths


def changed_schedule(case, answer, schedule, label):
    return crib_case(case, answer, K, "space", label,
                     with_schedule(answer["plaintext"], schedule, case["a"] - 1))


def near_edits(tree, schedule, label):
    refs = {}
    for m, row in enumerate(tree):
        for t, cell in enumerate(row):
            refs.setdefault(cell, []).append((m, t))

    def flip(cells):
        result = [list(row) for row in schedule]
        for cell in set(cells):
            for m, t in refs[cell]:
                result[m][t] = not result[m][t]
        return result

    def order(options, kind):
        options = sorted(options)
        Random(seed("near", label, kind)).shuffle(options)
        return sorted(options, key=lambda option: sum(len(refs[c]) for c in option))

    one = order({(tree[m][t], tree[m][u]) for m, row in enumerate(schedule)
                 for t, u in shifts(row)}, "one")
    two = order({tuple(sorted(set(x + y))) for x, y in combinations(one, 2)
                 if len(set(x + y)) == 4}, "two")
    add = order([(c,) for c, loc in refs.items() if not schedule[loc[0][0]][loc[0][1]]], "add")
    remove = order([(c,) for c, loc in refs.items() if schedule[loc[0][0]][loc[0][1]]], "remove")
    candidates = []
    for kind, events in (("shift", one), ("double-shift", two), ("add", add), ("remove", remove)):
        candidates.extend((kind, flip(cells)) for cells in events)
    # Alternate categories to avoid filling the panel with one edit family.
    limits = {"shift": 4, "double-shift": 4, "add": 1, "remove": 1}
    seen, count, result = set(), Counter(), []
    for kind, alt in candidates:
        sig = tuple(map(tuple, alt))
        if sig in seen or count[kind] == limits[kind]:
            continue
        if sig == tuple(schedule) or not consistent(alt, tree):
            continue
        seen.add(sig)
        count[kind] += 1
        changes = [[m, t, y] for m, (a, b) in enumerate(zip(schedule, alt, strict=True))
                   for t, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
        result.append((kind, alt, changes))
    assert len(result) == 10, (label, count)
    return result


def freeze():
    end = begin("FREEZE")
    assert read(OUT / "ORACLE.json")["status"] == "PASS"
    verify(read(OUT / "ORACLE.json")["binary"], BINARY)
    pilot, near_plan = {}, {}
    prior = frozen_prior()
    for tag in STAGE2_TAGS:
        group = "K12" if tag in DEV else "CONTROLS"
        _, original = archived(group, tag)
        case = read(original["input"])
        if group == "CONTROLS":
            case["crib"] = [row[:K] + [None] * (len(row) - K) for row in case["crib"]]
        pilot[tag] = prepare_input("pilot", tag, case, original if group == "K12" else None)
        paths = paths_for("pilot", tag, pilot[tag], export=True, end=end)
        if paths["pairs"].exists():
            pilot[tag]["pairs"] = pin(paths["pairs"])
        pilot[tag]["archived_parent"] = {role: pin(path) for role, path in original.items()}
    for label in DEV:
        plant, answer = load_case(prior, label, "plant")
        tree = schedule_tree(plant, K)
        expected = masks(answer["plaintext"], K, plant["a"] - 1)
        for i, (kind, schedule, changes) in enumerate(near_edits(tree, expected, label), 1):
            tag = f"{label}-{i:02d}"
            case = changed_schedule(plant, answer, schedule, tag)
            near_plan[tag] = dict(kind=kind, changes_0_based=changes,
                                  pins=prepare_input("near", tag, case))
    write(OUT / "NEAR_PLAN.json", dict(k=K, cpu_cap=NEAR_CAP, cases=near_plan))
    sources = ("ss1992_v1.cpp", "ss1992_paths.hpp", "ss1992_run.py",
               "ss1992_oracle.py", "ss1992_panels.py")
    inherited = ("cc1976_run.py", "cc1976_toys.py", "cc1976_followup.py", "sf1965_run.py",
                 "sf1965_toys.py", "bc1958_run.py", "bi1954_run.py", "ra1941_practice.py",
                 "ra1941_model.py", "cz1760_packets.py", "eg1279_generator.py", "ft1578_runtime.py")
    books = read(PRACTICE / "PRACTICE_FREEZE.json")["book_pins"]
    parents = [ROOT / FRAME, PRACTICE / "PRACTICE_FREEZE.json", SITEHIT / "STAGE0.json",
               OLD / "K12.json", OLD / "K18.json", OLD / "K24.json", OLD / "CONTROLS.json",
               OLD / "FRESH_SEEDS.json"]
    fresh_seeds = {label: {role: seed("fresh", label, role) for role in ROLES}
                   for label in FRESH_LABELS}
    previous_seeds = {value for row in read(OLD / "FRESH_SEEDS.json")["seeds"].values()
                      for value in row.values()}
    assert previous_seeds.isdisjoint(value for row in fresh_seeds.values() for value in row.values())
    for label in FRESH_LABELS:
        book = books[label]
        source = SITEHIT / "generated" / f"pg{book['id']}.txt"
        verify(book["raw"], source)
        parents.append(source)
    write(OUT / "FREEZE.json", dict(
        solver="cc1992-v1", executable=pin(BINARY),
        files=[pin(ROOT / "scripts" / file) for file in (*sources, *inherited)] +
              [pin(path) for path in parents],
        oracle=pin(OUT / "ORACLE.json"), toy_plan=pin(OUT / "TOY_PLAN.json"),
        toy_oracle=pin(OUT / "TOY_ORACLE.json"),
        near_plan=pin(OUT / "NEAR_PLAN.json"), stage2_inputs=pilot,
        k=K, cpu_cap=CAP, workers=2, move_supplied=True, synthetic_only=True,
        pair_set="Unique pairs of distinct physical opening trie cells co-occurring in at least one "
                 "message, with all earlier actions and the cell's space/ordinary status supplied. "
                 "Conjoin across repeated glyph pairs. Same-glyph pairs reduce unary domains.",
        stage2_rule="At least one of EN1/FI1 has a first legal witness with 1027/1027 after one "
                    "renaming fixing space and exact independent replay. All four W4/shuffle "
                    "controls must finish or reach their full CPU allowance with zero legal keys.",
        stage3_rule="At least three of four fresh plants meet the exact first-witness rule. All "
                    "eight controls must finish or reach their CPU allowance with zero legal keys. "
                    "Run ten frozen near misses per development deck after the fresh panel, "
                    "even if the fresh threshold fails. Run exploratory K9 only after a fresh pass "
                    "and while awake budget remains.",
        runtime_rule="Each search has a full CPU ceiling. Exhaustions may end early, and all "
                     "witness streams are sealed before fresh grading. Awake caps are incomplete.",
        fresh_seeds=fresh_seeds,
        checkpoint=clock(),
    ))
    checkpoint("STAGE1", status="PASS", freeze=pin(OUT / "FREEZE.json"))


def frozen():
    plan = read(OUT / "FREEZE.json")
    for spec in plan["files"]:
        verify(spec)
    for role in ("oracle", "toy_plan", "toy_oracle", "near_plan", "executable"):
        verify(plan[role])
    return plan, pushed_commit(OUT / "FREEZE.json")


def batch(group, cases, cap, end):
    pending = list(cases)
    running, done = {}, {}
    try:
        while pending or running:
            while pending and len(running) < 2 and awake() < end:
                tag = pending.pop(0)
                paths = paths_for(group, tag, cases[tag])
                running[launch(paths, cap, end)] = (tag, paths)
            if not running:
                break
            for child, (tag, paths) in list(running.items()):
                code = child.poll()
                if code is None:
                    if awake() >= end + 8:
                        raise TimeoutError(f"Owned child exceeded deadline: {tag}")
                    continue
                del running[child]
                if code:
                    raise RuntimeError(f"{tag}: {paths['errors'].read_text()}")
                done[tag] = paths
                status = read(paths["receipt"])
                print(f"{group} {tag}: {status['status']}, {status['nodes']} nodes, "
                      f"{status['cpu_seconds']:.3f} CPU s", flush=True)
            if running:
                sleep(0.5)
    finally:
        for child in running:
            if child.poll() is None:
                child.terminate()
            try:
                child.wait(timeout=5)
            except TimeoutExpired:
                child.kill()
                child.wait()
    checkpoint(f"{group.upper()}_SEALED", status="SEALED",
               outputs={tag: {role: pin(paths[role]) for role in ("keys", "receipt")}
                        for tag, paths in done.items()}, unstarted=pending)
    return done, pending


def grade(paths, answer=None):
    case, status = read(paths["input"]), read(paths["receipt"])
    cpu = status["cpu_seconds"]
    profile = status["profile_cpu"]
    result = dict(solver=status, nodes_per_cpu_second=status["nodes"] / cpu if cpu else None,
                  pair_cpu_fraction=profile["opening_pairs"] / cpu if cpu else None,
                  glyph_cpu_fraction=profile["glyph_paths"] / cpu if cpu else None,
                  pairs=pin(paths["pairs"]) if paths["pairs"].exists() else None,
                  correct_after_renaming=None, messages_reencrypted=0, read=False)
    with paths["keys"].open() as stream:
        line = stream.readline()
    if line:
        key = json.loads(line)
        check_witness(case, key, set())
        result["messages_reencrypted"] = len(case["ciphertext"])
        if answer is not None:
            correct, _, residuals, _ = agreement(explicit_clues(case), key, answer)
            result.update(correct_after_renaming=correct, certified_residuals=len(residuals),
                          read=correct == 1027 and result["messages_reencrypted"] == 9)
        selected = paths["keys"].with_name("selected.json")
        write(selected, key)
        result["selected"] = pin(selected)
    assert bool(line) == bool(status["mechanical_keys"])
    return result


def discard_large(paths):
    if paths["keys"].stat().st_size <= 4 * 1024**2:
        return
    if paths["keys"].stat().st_size < 1024**3:
        archive = paths["keys"].with_suffix(".jsonl.gz")
        with paths["keys"].open("rb") as source, archive.open("wb") as output:
            with gzip.GzipFile(filename="", mode="wb", fileobj=output, mtime=0, compresslevel=1) as dest:
                shutil.copyfileobj(source, dest)
    paths["keys"].unlink()


def zero_control(result):
    solver = result["solver"]
    return not solver["mechanical_keys"] and (solver["exhausted"] or solver["cap_reason"] == "CPU")


def pilot():
    end = begin("STAGE2")
    plan, commit = frozen()
    roster = {tag: plan["stage2_inputs"][tag] for tag in STAGE2_TAGS}
    for pins in roster.values():
        if "pairs" in pins:
            verify(pins["pairs"])
    done, pending = batch("pilot", roster, CAP, end)
    prior = frozen_prior()
    results, comparisons = {}, {}
    for tag, paths in done.items():
        answer = load_case(prior, tag, "plant")[1] if tag in DEV else None
        results[tag] = grade(paths, answer)
        if tag in DEV:
            base = read(OLD / "K12.json")["cases"][tag]["solver"]
            current = results[tag]
            comparisons[tag] = dict(old_nodes=base["nodes"], old_cpu=base["cpu_seconds"],
                                    old_nodes_per_cpu_second=base["nodes"] / base["cpu_seconds"],
                                    old_unresolved=base["unresolved_space_sites"],
                                    old_glyph_cpu_fraction=base["profile_cpu"]["glyph_paths"] / base["cpu_seconds"],
                                    new_nodes=current["solver"]["nodes"],
                                    new_unresolved=current["solver"]["unresolved_space_sites"])
        discard_large(paths)
    complete = not pending and len(results) == len(roster) and all(
        r["solver"]["cap_reason"] != "AWAKE" for r in results.values())
    reads = sum(result["read"] for tag, result in results.items() if tag in DEV)
    controls = sum(zero_control(result) for tag, result in results.items() if tag not in DEV)
    checkpoint("STAGE2", status=("PASS" if reads and controls == 4 else "FAIL") if complete else "INCOMPLETE",
               freeze_commit=commit, reads=reads, clean_controls=controls,
               cases=results, against_1976=comparisons, unstarted=pending)


def shuffle_repeats(cipher, openings, shuffle_seed):
    """Shuffle equal-length runs without moving any adjacent repeat."""
    rng = Random(shuffle_seed)
    copied, attempts = [], []
    for m, row in enumerate(cipher):
        fixed = max(K, 1 + max(d for i, j, d in openings if m in (i, j)))
        runs = {}
        start = 0
        for glyph, group in groupby(row):
            length = sum(1 for _ in group)
            if start >= fixed:
                runs.setdefault(length, []).append((start, glyph))
            start += length
        adjacency = [x == y for x, y in zip(row, row[1:])]
        for attempt in range(1, 4097):
            out = row.copy()
            for length, entries in runs.items():
                shuffled = [glyph for _, glyph in entries]
                rng.shuffle(shuffled)
                for (start, _), glyph in zip(entries, shuffled, strict=True):
                    out[start:start + length] = [glyph] * length
            if out != row and [x == y for x, y in zip(out, out[1:])] == adjacency:
                break
        else:
            raise ValueError(f"Could not permute runs on body {m}")
        assert Counter(row) == Counter(out) and row[:fixed] == out[:fixed]
        copied.append(out)
        attempts.append(attempt)
    assert prefix_lengths(copied) == openings
    return copied, attempts


def one_wrong_per_body(tree, full_schedule, label):
    original = [tuple(row[:K]) for row in full_schedule]
    membership = Counter(cell for cells in tree for cell in cells)
    menus = []
    for m, row in enumerate(full_schedule):
        moves = shifts(row)
        Random(seed("wrong", label, m)).shuffle(moves)
        moves.sort(key=lambda move: (max(move) >= K, min(move) >= K))
        menu = {}
        for t, dest in moves:
            if any(v >= K and membership[tree[m][v]] > 1 for v in (t, dest)):
                continue
            changed = list(row)
            changed[t], changed[dest] = changed[dest], changed[t]
            menu.setdefault(tuple(changed[:K]), (t, dest))
        menus.append(menu)

    def search(m, shared, changed):
        if m == len(tree):
            return [] if changed else None
        for prefix, move in menus[m].items():
            labels = dict(zip(tree[m][:K], prefix, strict=True))
            if any(shared.get(cell, value) != value for cell, value in labels.items()):
                continue
            tail = search(m + 1, shared | labels, changed or prefix != original[m])
            if tail is not None:
                return [(prefix, move), *tail]
        return None

    choice = search(0, {}, False)
    if choice is None:
        raise ValueError(f"No aligned wrong space schedule for {label}")
    schedule, edits = zip(*choice, strict=True)
    changed_full = [list(row) for row in full_schedule]
    for row, (t, dest) in zip(changed_full, edits, strict=True):
        row[t], row[dest] = row[dest], row[t]
    assert consistent(changed_full, tree)
    return schedule, edits


def fresh_inputs(plan, commit, end):
    frame = read(ROOT / FRAME)["framing"]
    openings = [tuple(row) for row in frame["opening_pairs"]]
    recipe = practice_recipe(openings, frame["opening_tree"])
    recipe["A"] = A
    books = read(PRACTICE / "PRACTICE_FREEZE.json")["book_pins"]
    prior = frozen_prior()
    older = [load_case(prior, tag, "plant")[1] for tag in DEV]
    paths = WORK / "fresh-answers"
    paths.mkdir(parents=True, exist_ok=True)
    panels, draws = {}, {}
    for label in FRESH_LABELS:
        seeds = plan["fresh_seeds"][label]
        book = books[label]
        source = SITEHIT / "generated" / f"pg{book['id']}.txt"
        verify(book["raw"], source)
        body = parse_body(source.read_text(encoding="utf-8-sig"))[1]
        assert sha256(body.encode()).hexdigest() == book["normalized_sha256"]
        sample = tokens(body[len(body) // 4:3 * len(body) // 4])
        plain, offsets = recipe["tree_source"](sample, seeds["source"], "P")
        q, rows, sites = key("Separator16", seeds["bank"], seeds["move"])
        cipher = encode(sites, q, rows, plain)
        assert list(map(len, cipher)) == frame["lengths"]
        assert prefix_lengths(plain) == prefix_lengths(cipher) == openings
        assert all(plain != prev["plaintext"] and q != prev["q"] for prev in older)
        answer = dict(q=q, sites=sites, separator_row=rows[-1], plaintext=plain)
        older.append(answer)
        answer_path = paths / f"{label}.json"
        write(answer_path, answer)
        base = packet(N, A, WIDTH, cipher, [])
        assert witness(base | {"crib": plain}, answer) == 1027
        shuffled, attempts = shuffle_repeats(cipher, openings, seeds["shuffle"])
        control = packet(N, A, WIDTH, shuffled, [])
        full_tree = [[tuple(row[:t + 1]) for t in range(len(row))] for row in cipher]
        schedule, edits = one_wrong_per_body(full_tree,
                                            [tuple(x == A - 1 for x in row) for row in plain], label)
        originals = masks(plain, K, A - 1)
        cases = {
            label: crib_case(base, answer, K, "space", label),
            f"{label}-shuffle": crib_case(control, answer, K, "space", label),
            f"{label}-wrong": changed_schedule(base, answer, schedule, label),
        }
        for tag, case in cases.items():
            pins = prepare_input("fresh", tag, case)
            case_paths = paths_for("fresh", tag, pins, export=True, end=end)
            if case_paths["pairs"].exists():
                pins["pairs"] = pin(case_paths["pairs"])
            panels[tag] = pins
        draws[label] = dict(book=book["id"], source=pin(source), offsets=offsets,
                            answer=pin(answer_path), shuffle_attempts=attempts,
                            moved_spaces_0_based=edits,
                            bodies_changed_within_12=[m for m, (x, y) in
                                                      enumerate(zip(originals, schedule, strict=True))
                                                      if x != y])
    checkpoint("FRESH_INPUTS", status="SEALED", freeze_commit=commit, inputs=panels, draws=draws)
    return {tag: panels[tag] for tag in (*FRESH_LABELS, *(x for x in panels if x not in FRESH_LABELS))}


def fresh():
    end = begin("STAGE3")
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    plan, commit = frozen()
    roster = fresh_inputs(plan, commit, end)
    done, pending = batch("fresh", roster, CAP, end)
    report = read(OUT / "FRESH_INPUTS.json")
    results = {}
    for tag, paths in done.items():
        answer = (read(ROOT / verify(report["draws"][tag]["answer"])["path"])
                  if tag in FRESH_LABELS else None)
        results[tag] = grade(paths, answer)
        discard_large(paths)
    complete = not pending and len(results) == len(roster) and all(
        r["solver"]["cap_reason"] != "AWAKE" for r in results.values())
    reads = sum(result["read"] for tag, result in results.items() if tag in FRESH_LABELS)
    controls = sum(zero_control(result) for tag, result in results.items() if tag not in FRESH_LABELS)
    checkpoint("STAGE3", status=("PASS" if reads >= 3 and controls == 8 else "FAIL") if complete
               else "INCOMPLETE", freeze_commit=commit, reads=reads, clean_controls=controls,
               cases=results, unstarted=pending)


def near_rates(results, pending):
    solvers = [r["solver"] for r in results.values()]
    completed = [s for s in solvers if s["cap_reason"] != "AWAKE"]
    exhausted = [s for s in completed if s["status"] == "KEYLESS"]
    cpu = sum(s["cpu_seconds"] for s in solvers)
    attempted_rate = 3600 * len(completed) / cpu if cpu else 0
    exhausted_rate = 3600 * len(exhausted) / cpu if cpu else 0
    return dict(completed=len(completed), exhausted_keyless=len(exhausted), unstarted=pending,
                with_keys=sum(bool(s["mechanical_keys"]) for s in solvers), total_cpu_seconds=cpu,
                median_cpu_seconds=median(s["cpu_seconds"] for s in completed) if completed else None,
                mean_cpu_seconds=cpu / len(completed) if completed else None,
                guesses_screened_per_cpu_hour=attempted_rate,
                exhausted_keyless_per_cpu_hour=exhausted_rate)


def near():
    end = begin("NEAR")
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    assert read(OUT / "STAGE3.json")["status"] in ("PASS", "FAIL", "INCOMPLETE")
    plan, commit = frozen()
    roster = {tag: case["pins"] for tag, case in read(OUT / "NEAR_PLAN.json")["cases"].items()}
    done, pending = batch("near", roster, NEAR_CAP, end)
    results = {}
    for tag, paths in done.items():
        results[tag] = grade(paths)
        discard_large(paths)
    summary = near_rates(results, pending)
    finnish = near_rates({tag: case for tag, case in results.items() if tag.startswith("FI1")},
                         [tag for tag in pending if tag.startswith("FI1")])
    screen, exhaust = (finnish[k] for k in ("guesses_screened_per_cpu_hour",
                                           "exhausted_keyless_per_cpu_hour"))
    projections = {
        size: dict(screened_hours=size / (2 * screen) if screen else None,
                   exhausted_hours=size / (2 * exhaust) if exhaust else None)
        for size in FINNISH_LIST_SIZES
    }
    checkpoint("NEAR", status="COMPLETE" if summary["completed"] == 20 else "INCOMPLETE",
               freeze_commit=commit, all_decks=summary, finnish_only=finnish,
               supplied_move_ceiling_two_worker_projection=projections, cases=results)


def exploratory():
    end = begin("K9")
    if read(OUT / "STAGE3.json")["status"] != "PASS":
        checkpoint("K9", status="GATED", reason="Fresh K12 gate did not pass.")
        return
    _, commit = frozen()
    prior = frozen_prior()
    roster, answers = {}, {}
    for tag in DEV:
        case, answer = load_case(prior, tag, "plant")
        roster[tag] = prepare_input("k9", tag, crib_case(case, answer, 9, "space", tag))
        paths_for("k9", tag, roster[tag], export=True, end=end)
        answers[tag] = answer
    done, pending = batch("k9", roster, CAP, end)
    results = {}
    for tag, paths in done.items():
        results[tag] = grade(paths, answers[tag])
        discard_large(paths)
    complete = not pending and all(r["solver"]["cap_reason"] != "AWAKE" for r in results.values())
    checkpoint("K9", status="COMPLETE" if complete else "INCOMPLETE", freeze_commit=commit,
               exploratory=True, cases=results, unstarted=pending)


if __name__ == "__main__":
    parser = ArgumentParser()
    stages = dict(freeze=freeze, pilot=pilot, fresh=fresh, near=near, k9=exploratory)
    parser.add_argument("stage", choices=list(stages))
    args = parser.parse_args()
    environment(WORK / "tmp")
    stages[args.stage]()
