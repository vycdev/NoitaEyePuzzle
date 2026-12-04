"""Use wider support groups to strengthen the five-step inventory certificate."""

import json
import os
import random
import subprocess
import time
from bisect import bisect_right
from itertools import permutations, product

import inventory
import model
import trial


LONG = 1
SEED = trial.SEED + 5_000_000
FIRST_GROUP_STARTS = tuple(range(22))
WIDTHS = (7, 8)
PROBE_CEILING = 48
BASELINE = model.RESULTS / "inventory.json"


def build():
    widened = inventory.SOLVER.read_text(encoding="utf-8")
    assert widened.count("MAX_WIDTH = 6") == 1
    source = model.GENERATED / "union_bound_width8.c"
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_text(widened.replace("MAX_WIDTH = 6", "MAX_WIDTH = 8"), encoding="utf-8")
    binary = model.GENERATED / "union_bound_width8"
    env = dict(os.environ, TMPDIR=str(model.GENERATED))
    subprocess.run(
        ["cc", "-O3", "-std=c17", "-Wall", "-Wextra", "-Werror", str(source), "-o", str(binary)],
        check=True, env=env, timeout=60,
    )
    return binary, model.pin(source)


def prove_intervals(binary, groups, ordered, starts):
    shapes = [
        (start, width, [groups[rank] for rank in ordered[start:start + width]])
        for start, width in product(starts, WIDTHS)
    ]
    assert all(len(shape) == width for _, width, shape in shapes)
    low = [max(map(len, shape)) for _, _, shape in shapes]
    high = [min(PROBE_CEILING, sum(map(len, shape))) for _, _, shape in shapes]
    receipts = [{} for _ in shapes]
    while True:
        targets = {i: (a + b) // 2 for i, (a, b) in enumerate(zip(low, high)) if a <= b}
        if not targets:
            break
        jobs = [(model.MODULUS, target, shapes[i][2]) for i, target in targets.items()]
        for (i, threshold), (forward, backward) in zip(targets.items(), inventory.dual(binary, jobs)):
            receipts[i][threshold] = (forward, backward)
            status = {x[0] for x in (forward, backward) if x is not None}
            assert not ({0, 1} <= status)
            if status == {0} and forward is not None and backward is not None:
                low[i] = threshold + 1
            else:
                # Value is used only to avoid revisiting large probes.
                high[i] = threshold - 1
    return [{
        "start": start, "stop": start + width, "min_union_lower": lower, "tests": tests,
    } for (start, width, _), lower, tests in zip(shapes, low, receipts)]


def disjoint_bound(records, size, palette):
    by_end = [[] for _ in range(size + 1)]
    for row in records:
        by_end[row["stop"]].append(row)
    scores = [0] * (size + 1)
    chosen = [()] * (size + 1)
    for stop in range(1, size + 1):
        scores[stop] = scores[stop - 1]
        chosen[stop] = chosen[stop - 1]
        for row in by_end[stop]:
            start = row["start"]
            weight = max(0, row["min_union_lower"] - palette)
            if scores[start] + weight > scores[stop]:
                scores[stop] = scores[start] + weight
                chosen[stop] = (*chosen[start], (start, stop, row["min_union_lower"]))

    intervals = sorted((r["stop"], r["start"], max(0, r["min_union_lower"] - palette)) for r in records)
    ends = [stop for stop, _, _ in intervals]
    independently = [0]
    for i, (_, start, weight) in enumerate(intervals):
        prior = bisect_right(ends, start, 0, i)
        independently.append(max(independently[-1], independently[prior] + weight))
    selected = chosen[-1]
    assert all(a[1] <= b[0] for a, b in zip(selected, selected[1:]))
    assert scores[-1] == independently[-1] == sum(bound - palette for _, _, bound in selected)
    return {"at_least_outside_palette": scores[-1], "disjoint_witness_intervals": selected}


def prior_intervals(previous, ordered):
    output = []
    for key in ("fours", "sixes"):
        for row in previous[key]:
            start = ordered.index(row["ranks"][0])
            stop = start + len(row["ranks"])
            assert ordered[start:stop] == row["ranks"]
            output.append({"start": start, "stop": stop, "min_union_lower": row["union_lower_bound"]})
    return output


def tiny_controls(binary, rng):
    jobs = []
    expected = []
    for i in range(64):
        width = WIDTHS[i % len(WIDTHS)]
        modulus = 8
        shapes = tuple({v for v in range(modulus) if rng.getrandbits(1)} for _ in range(width))
        exact = min(
            len({(v + offset) % modulus for s, offset in zip(shapes, (0, *perm)) for v in s})
            for perm in permutations(range(1, modulus), width - 1)
        )
        jobs.extend(((modulus, exact - 1, shapes), (modulus, exact, shapes)))
        expected.extend((0, 1))
    for (forward, backward), result in zip(inventory.dual(binary, jobs), expected):
        assert forward[0] == backward[0] == result
    return len(jobs)


def full_controls(binary, rng):
    steps = model.STEPS[LONG]
    records = []
    coordinates = [(b, t) for b, n in enumerate(model.LENGTHS) for t in range(n)]
    for start, edits in product(range(len(steps)), (0, 20)):
        wheel = rng.sample(range(model.MODULUS), model.MODULUS)
        palette = rng.sample(range(model.MODULUS), 30)
        outside = sorted(set(range(model.MODULUS)) - set(palette))
        clock = model.rotations(steps, max(model.LENGTHS), start)
        plaintext = [[rng.choice(palette) for _ in range(size)] for size in model.LENGTHS]
        assert len({c for body in plaintext for c in body}) == 30
        for body, t in rng.sample(coordinates, edits):
            plaintext[body][t] = rng.choice(outside)
        packet = tuple(tuple(wheel[(p + clock[t]) % model.MODULUS] for t, p in enumerate(body))
                       for body in plaintext)
        inverse = {label: rank for rank, label in enumerate(wheel)}
        actual = sum(
            (inverse[label] - clock[t]) % model.MODULUS not in palette
            for body in packet for t, label in enumerate(body)
        )
        assert actual == edits
        groups = inventory.supports(packet, steps, start, 0)
        ordered = inventory.ordered_shapes(groups)
        intervals = prove_intervals(binary, groups, ordered, (0, 8, 16))
        built = disjoint_bound(intervals, len(ordered), 30)
        assert built["at_least_outside_palette"] <= edits
        records.append({"start": start, "injected": edits, "outside_bound": built, "group_count": len(intervals)})
    return records


def main():
    started = trial.utc()
    before = time.perf_counter()
    binary, source = build()
    rng = random.Random(SEED)
    tiny = tiny_controls(binary, rng)
    plants = full_controls(binary, rng)
    prior = json.loads(BASELINE.read_text(encoding="utf-8"))["inventory"]["0"]["variable_wheel"]
    prior = {row["phase"]: row for row in prior if row["schedule"] == LONG}
    packet, _, _ = model.read_eye()
    steps = model.STEPS[LONG]
    cases = []
    for start in range(len(steps)):
        groups = inventory.supports(packet, steps, start, 0)
        ordered = inventory.ordered_shapes(groups)
        inherited = prior_intervals(prior[start], ordered)
        new = prove_intervals(binary, groups, ordered, FIRST_GROUP_STARTS)
        records = inherited + new
        bounds = {palette: disjoint_bound(records, len(ordered), palette) for palette in inventory.TARGETS}
        cases.append({
            "start": start,
            "out_of_palette_bounds": bounds,
            "minimum_inventory_bound": max(r["min_union_lower"] for r in records),
            "glyph_order": ordered,
            "inherited_intervals": inherited,
            "new_intervals": new,
        })
        print(start, *(r["at_least_outside_palette"] for r in bounds.values()), flush=True)
    receipt = {
        "utc_start": started,
        "utc_end": trial.utc(),
        "elapsed_seconds": time.perf_counter() - before,
        "steps": steps,
        "source": source,
        "baseline": model.pin(BASELINE),
        "seed": SEED,
        "exhaustive_tiny_decisions": tiny,
        "supplied_wheel_plants": plants,
        "cases": cases,
    }
    print(json.dumps(model.write_json(model.RESULTS / "inventory_extension.json", receipt)))


if __name__ == "__main__":
    main()
