"""W322 fixed test and independent completion receipt."""

import argparse
import hashlib
from itertools import combinations, permutations, product
import json
from pathlib import Path
import random
import resource
import subprocess
import sys
import time

from stationary import (capacity, complete_maps, graph_model, graph_solve, labels,
                        mask_solve, replay_maps, solve)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = ROOT / "results/work/W322"
BULK = ROOT / "generated/work_W322"
sys.path.insert(0, str(HERE.parent / "W296"))
from inputs import ATLAS, atlas_passages, eyes  # noqa: E402

SIZE = 83
ANCHOR = 66
TINY_SEED = 2026120432201
PLANT_SEED = 2026120432202
CPU_CAP = 600


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def save(name, value):
    data = (json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n").encode()
    assert len(data) < 1024 * 1024
    tmp = BULK / f"{name}.tmp"
    tmp.write_bytes(data)
    tmp.replace(RESULTS / name)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def group(passages, arrows, trim):
    rows = [[] for _ in passages]
    for row, offset, x, y in arrows:
        if trim <= offset < passages[row].length - trim:
            rows[row].append((offset, x, y))
    return rows


def incidences(arrows):
    return [(i, x, y) for i, (x, y) in enumerate(arrows)]


def all_permutations(size):
    return [(p, sum(1 << x for x in range(size) if p[x] == x))
            for p in permutations(range(size))]


def oracle_masks(row, perms, budget):
    return {mask for p, mask in perms if sum(p[x] != y for _, x, y in row) <= budget}


def literal_oracle(local, size, anchor):
    best = None
    for candidate in range(1 << size):
        if anchor is not None and not candidate & (1 << anchor):
            continue
        count = capacity(candidate)
        if best is not None and count <= best:
            continue
        if all(any(candidate & mask == candidate for mask in row) for row in local):
            best = count
    return best


def tiny_case(rows, size, budget, local, counts):
    allowed, graph, _ = graph_model(rows, size, budget)
    for anchor in (None, 0):
        expected = literal_oracle(local, size, anchor)
        picked, _ = graph_solve(allowed, graph, anchor)
        other, _ = mask_solve(rows, size, budget, anchor)
        assert capacity(picked) == capacity(other) == expected
        if expected is not None:
            assert anchor is None or (picked & 1 and other & 1)
            budgets = [budget] * len(rows)
            maps, offsets = complete_maps(rows, size, picked, budgets)
            replay_maps(rows, size, picked, budgets, maps, offsets)
            counts["witnesses"] += 1
        counts["cases"] += 1


def tiny_checks():
    four = range(4)
    partial = [tuple(zip(domain, target))
               for k in range(5) for domain in combinations(four, k)
               for target in permutations(four, k)]
    assert len(partial) == 209
    perms = all_permutations(4)
    tally = {}
    for weighted in (False, True):
        counts = {"witnesses": 0, "cases": 0}
        rows = [incidences((x, y) for x, y in row
                           for _ in range(1 + ((x + 2 * y + k) % 3 if weighted else 0)))
                for k, row in enumerate(partial)]
        for budget in (0, 1):
            cases = [(r, oracle_masks(r, perms, budget)) for r in rows]
            for (a, pa), (b, pb) in product(cases, repeat=2):
                tiny_case([a, b], 4, budget, [pa, pb], counts)
        tally["weighted" if weighted else "unweighted"] = counts
    rng = random.Random(TINY_SEED)
    counts = {"witnesses": 0, "cases": 0}
    cache = {size: all_permutations(size) for size in range(2, 8)}
    for j in range(192):
        size = 2 + j % 6
        rows = []
        for _ in range(1 + j % 5):
            n = rng.randrange(size + 1)
            pairs = zip(rng.sample(range(size), n), rng.sample(range(size), n))
            sample = [(x, y) for x, y in pairs for _ in range(rng.randint(1, 4))]
            rng.shuffle(sample)
            rows.append(incidences(sample))
        for budget in (0, 1):
            local = [oracle_masks(row, cache[size], budget) for row in rows]
            tiny_case(rows, size, budget, local, counts)
    tally["seeded"] = counts
    return tally


def plant(rng, passages, stationary_count):
    fixed = {ANCHOR} | set(rng.sample([x for x in range(SIZE) if x != ANCHOR],
                                      stationary_count - 1))
    moving = set(range(SIZE)) - fixed
    uncovered = set(moving)
    rows, perms, fault_targets = [], [], []
    for i, p in enumerate(passages):
        cycle = sorted(moving)
        rng.shuffle(cycle)
        perm = list(range(SIZE))
        for x, y in zip(cycle, cycle[1:] + cycle[:1]):
            perm[x] = y
        perms.append(perm)
        fault_source = rng.choice(cycle) if i < 2 else None
        fault_targets.append(perm[fault_source] if i < 2 else None)
        repeats = p.length - p.distinct
        sources = set(range(SIZE)) - {ANCHOR, fault_source}
        doubled = [ANCHOR] if i == 1 else []
        while len(doubled) < repeats:
            eligible = sorted(moving & sources)
            eligible.sort(key=lambda x: -int(x in uncovered) - int(perm[x] in uncovered))
            leading = eligible[0]
            benefit = int(leading in uncovered) + int(perm[leading] in uncovered)
            tied = [x for x in eligible
                    if int(x in uncovered) + int(perm[x] in uncovered) == benefit]
            x = rng.choice(tied)
            doubled.append(x)
            sources.remove(x)
            uncovered.difference_update((x, perm[x]))
        singles = rng.sample(sorted(sources), p.distinct - len(doubled) - (i == 0))
        left, right = singles[:4], singles[4:8]
        core = [x for x in doubled for _ in range(2)] + singles[8:]
        if i == 0:
            core.append(ANCHOR)
        while True:
            rng.shuffle(core)
            if all(a != b for a, b in zip(core, core[1:])):
                break
        tape = left + core + right
        assert len(tape) == p.length and len(set(tape)) == p.distinct
        rows.append(incidences((x, perm[x]) for x in tape))
    assert not uncovered
    return rows, perms, fault_targets, fixed


def plant_checks(passages):
    rng = random.Random(PLANT_SEED)
    receipts = []
    for k in range(24):
        count = (list(range(21, 27)) + list(range(28, 34)))[k % 12]
        clean, permutations_, targets, fixed = plant(rng, passages, count)
        fixed_mask = sum(1 << x for x in fixed)
        report = {"case": k + 1, "fixed": sorted(fixed), "fault_targets": targets[:2],
                  "views": {}}
        for trim in (0, 4):
            rows = [[(i, x, y) for i, x, y in r if trim <= i < p.length - trim]
                    for r, p in zip(clean, passages)]
            replay_maps(rows, SIZE, fixed_mask, [0] * len(rows), permutations_,
                        [[] for _ in rows])
            view = {}
            for fault, row_id in (("clean", None), ("single", 0), ("repeated", 1)):
                mutant = list(rows)
                if row_id is not None:
                    mutant[row_id] = [(i, x, targets[row_id] if x == ANCHOR else y)
                                      for i, x, y in rows[row_id]]
                    assert sum(a != b for a, b in zip(mutant[row_id], rows[row_id])) == row_id + 1
                for row in mutant:
                    fwd = {x: y for _, x, y in row}
                    inv = {y: x for _, x, y in row}
                    assert len(fwd) == len(inv) and all(fwd[x] == y for _, x, y in row)
                grades = []
                for budget, anchor in product((0, 1), (None, ANCHOR)):
                    loses_anchor = fault == "repeated" or (fault == "single" and not budget)
                    expected = ((None if anchor is not None else count - 1)
                                if loses_anchor else count)
                    answer = solve(mutant, mutant, SIZE, budget, anchor)
                    assert answer["capacity"] == expected
                    grades.append(expected)
                view[fault] = grades
            report["views"][trim] = view
        receipts.append(report)
    return receipts


def qualify():
    start, started = time.process_time(), utc()
    tiny = tiny_checks()
    plants = plant_checks(atlas_passages(ATLAS.read_text()))
    out = {"start_utc": started, "end_utc": utc(),
           "cpu_s": time.process_time() - start, "tiny_seed": TINY_SEED,
           "plant_seed": PLANT_SEED, "tiny": tiny, "plants": plants,
           "script_sha256": {p.name: digest(p) for p in (HERE / "screen.py", HERE / "stationary.py")}}
    save("qualification.json", out)
    print(f"Qualified {tiny} and 24 three-variant plants in {out['cpu_s']:.3f} CPU s", flush=True)


def eye_screen(trim):
    start, started = time.process_time(), utc()
    qualify_receipt = json.loads((RESULTS / "qualification.json").read_text())
    for name, expected in qualify_receipt["script_sha256"].items():
        assert digest(HERE / name) == expected
    passages, arrows, physical, framing = eyes()
    rows = group(passages, arrows, trim)
    physical_rows = group(passages, physical, trim)
    tracked = framing.pop("incidences_by_id")
    catalogue = [a for a in tracked if trim <= a["offset"] <
                 passages[int(a["row"][1:]) - 1].length - trim]
    cases = {}
    stored = {"trim_per_end": trim, "framing": framing, "catalogue": catalogue,
              "cases": cases, "start_utc": started, "status": "RUNNING"}

    def tick():
        if time.process_time() - start >= CPU_CAP - 1:
            raise TimeoutError("aggregate CPU cap")

    try:
        for budget, anchor in product((0, 1), (None, ANCHOR)):
            key = f"{budget}_{'anchor' if anchor is not None else 'free'}"
            cases[key] = solve(rows, physical_rows, SIZE, budget, anchor, tick)
        stored["status"] = "COMPLETE"
    except TimeoutError:
        stored["status"] = "UNKNOWN"
    stored["cpu_s"] = time.process_time() - start
    stored["end_utc"] = utc()
    save(f"eye_trim{trim}.json", stored)
    print({k: case["capacity"] for k, case in cases.items()}, stored["status"],
          f"{stored['cpu_s']:.3f} CPU s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "eye"))
    parser.add_argument("--trim", type=int, choices=(0, 4))
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP, CPU_CAP + 1))
    if args.phase == "qualify":
        qualify()
    else:
        assert args.trim is not None
        eye_screen(args.trim)


if __name__ == "__main__":
    main()
