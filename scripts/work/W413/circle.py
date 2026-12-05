"""Audit local circle geometry without choosing a global chart or shift assignment."""

from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
from runpy import run_path
from time import perf_counter, process_time

PRIMARY = run_path(str(Path(__file__).with_name("run.py")))
BULK, NOTE, RESULTS, WIDTHS = (PRIMARY[key] for key in ("BULK", "NOTE", "RESULTS", "WIDTHS"))
carriers, check_freeze, digest, now, save = (PRIMARY[key] for key in ("carriers", "check_freeze", "digest", "now", "save"))
from feasibility import PERIOD, SIZE, START_OFFSET, starts
from controls import NATIVE, ARMS, BODIES, CHART, scalar_replay

CPU_CAP = 600


def prefix_bits(wire):
    rows = []
    for row in wire:
        bitsets = [0] * PERIOD
        for index, glyph in enumerate(row[1:]):
            bitsets[index % PERIOD] |= 1 << glyph
        rows.append(bitsets)
    return rows


def combine_bits(rows, phases):
    combined = [0] * PERIOD
    for row, start in zip(rows, phases):
        for phase in range(PERIOD):
            combined[(phase + start) % PERIOD] |= row[phase]
    return combined


def collect_sets(wire, phases):
    columns = [set() for _ in range(PERIOD)]
    for row, phase in zip(wire, phases):
        for p, column in enumerate(columns):
            column.update(row[1 + (p - phase) % PERIOD::PERIOD])
    return columns


def circular_intervals(bits, width, minimum):
    limits = {}
    for a, b in combinations(range(len(bits)), 2):
        share = popcount(bits[a] & bits[b])
        both = popcount(bits[a] | bits[b])
        limits[a, b] = (max(minimum, both - width), width - share if share else SIZE // 2)
    return limits


def popcount(value):
    return bin(value).count("1")


def compatible(a, b, c, size):
    a0, a1 = a
    b0, b1 = b
    c0, c1 = c
    return (a0 + b0 <= c1 and a1 + b1 >= c0
            or a0 + c0 <= b1 and a1 + c1 >= b0
            or b0 + c0 <= a1 and b1 + c1 >= a0
            or a0 + b0 + c0 <= size <= a1 + b1 + c1)


def inspect(bits, width, minimum):
    counts = list(map(popcount, bits))
    order = sorted(range(len(bits)), key=lambda p: (-counts[p], p))
    overfull = order[0]
    if counts[overfull] > width:
        return {"status": "excluded", "reason": "one_phase", "phases": [overfull], "count": counts[overfull]}
    limits = circular_intervals(bits, width, minimum)
    for pair, (low, high) in limits.items():
        if low > high:
            return {"status": "excluded", "reason": "two_phases", "phases": list(pair), "intervals": [[low, high]]}
    for visits, triple in enumerate(combinations(order, 3), 1):
        a, b, c = sorted(triple)
        x, y, z = (limits[a, b], limits[a, c], limits[b, c])
        if not compatible(x, y, z, SIZE):
            return {"status": "excluded", "reason": "three_phases", "phases": [a, b, c],
                    "intervals": [x, y, z], "triples_checked": visits}
    return {"status": "survives", "triples_checked": len(bits) * (len(bits) - 1) * (len(bits) - 2) // 6}


def literal_rotations(size, width):
    tiles = list(range(size))
    return [set((tiles[s:] + tiles[:s])[:width]) for s in tiles]


def literal_differences(a, b, windows, minimum):
    lower_intersection = len(a & b)
    lower_union = len(a | b)
    return {shift for shift, bank in enumerate(windows)
            if (not minimum or shift != 0) and len(windows[0] & bank) >= lower_intersection
            and len(windows[0] | bank) >= lower_union}


def replay_failure(outcome, columns, width, minimum):
    status = outcome["status"]
    if status != "excluded":
        return 0
    phases = outcome["phases"]
    if len(phases) == 1:
        assert len(columns[phases[0]]) == outcome["count"] > width
        return 1
    windows = literal_rotations(SIZE, width)
    pairs = list(combinations(phases, 2))
    offsets = []
    for lo, hi in pairs:
        possible = literal_differences(columns[lo], columns[hi], windows, minimum)
        offsets.append(possible)
    for edge, (lo, hi) in zip(offsets, outcome["intervals"]):
        assert {min(delta, SIZE - delta) for delta in edge} == set(range(lo, hi + 1))
    outcome["support_sizes"] = [[len(columns[a]), len(columns[b]), len(columns[a] & columns[b]), len(columns[a] | columns[b])]
                                for a, b in pairs]
    if len(phases) == 2:
        assert not offsets[0]
        return SIZE
    for a, b in product(range(SIZE), repeat=2):
        assert (a not in offsets[0]) or (b not in offsets[1]) or ((b - a) % SIZE not in offsets[2])
    return SIZE ** 2


def tiny():
    rng = Random("W413|circle|audit")
    counts = Counter()

    def distance(a, b, size):
        return min(abs(a - b), size - abs(a - b))

    for size in (*range(5, 20, 2), SIZE):
        shape = {(distance(0, a, size), distance(0, b, size), distance(a, b, size))
                 for a, b in product(range(size), repeat=2)}
        radii = range(size // 2 + 1)
        for point in product(radii, repeat=3):
            assert compatible(*((value, value) for value in point), size) == (point in shape)
            counts["point_triples"] += 1
        for _ in range(120):
            box = [sorted(rng.choices(radii, k=2)) for _ in range(3)]
            assert compatible(*box, size) == any(all(lo <= v <= hi for v, (lo, hi) in zip(point, box)) for point in shape)
            counts["interval_triples"] += 1
    for _ in range(256):
        width = rng.choice(WIDTHS)
        chart = rng.sample(range(SIZE), SIZE)
        key = rng.sample(range(SIZE), 3) if rng.getrandbits(1) else rng.choices(range(SIZE), k=3)
        cuts = [set((chart[s:] + chart[:s])[:width]) for s in key]
        observed = [set(rng.sample(sorted(bank), rng.randrange(1, width + 1))) for bank in cuts]
        encoded = [sum(1 << x for x in col) for col in observed]
        rule = 1 if len(set(key)) == 3 else 0
        limits = circular_intervals(encoded, width, rule)
        for (i, j), (lo, hi) in limits.items():
            assert lo <= distance(key[i], key[j], SIZE) <= hi
            counts["literal_pairs"] += 1
        assert inspect(encoded, width, rule)["status"] == "survives"
        counts["random_chart_triples"] += 1
    # Distances 20, 20, 20 pass the ordinary triangle inequalities but cannot occur on this cycle.
    assert not compatible((20, 20), (20, 20), (20, 20), SIZE)
    assert compatible((27, 27), (27, 27), (29, 29), SIZE)
    return counts


def eye_audit(first, second, end):
    views = {}
    for n in BODIES:
        view = views[n] = {}
        local = prefix_bits(first[:n])
        for width in WIDTHS:
            rows, summary = [], {0: Counter(), 1: Counter()}
            checked = 0
            for mask in range(0, 256, 1 << (9 - n)):
                origin = starts(mask, n)
                alternate_origins = [START_OFFSET * int(bit) for bit in f"0{mask:08b}"[:n]]
                encoded = combine_bits(local, origin)
                literal = collect_sets(second[:n], alternate_origins)
                assert [sum(1 << x for x in col) for col in literal] == encoded
                row = {"mask": mask}
                for minimum in (0, 1):
                    if process_time() >= end:
                        result = {"status": "cap"}
                    else:
                        result = inspect(encoded, width, minimum)
                        checked += replay_failure(result, literal, width, minimum)
                    summary[minimum][result.get("reason", result["status"])] += 1
                    row[str(minimum)] = result
                rows.append(row)
            view[width] = {"masks": rows, "summary": summary, "literal_placement_checks": checked}
    return views


def control_audit(cases, end):
    results, summary = [], {n: {arm: {0: Counter(), 1: Counter()} for arm in ARMS} for n in BODIES}
    for case in cases:
        row = {k: case[k] for k in ("language", "index", "status")}
        results.append(row)
        if row["status"] != "complete":
            continue
        width = NATIVE[row["language"]]
        for n in BODIES:
            view = row[str(n)] = {}
            origin = starts(case["true_mask"], n)
            for arm, full_wire in case["wires"].items():
                wire = full_wire[:n]
                view[arm] = {}
                encoded = combine_bits(prefix_bits(wire), origin)
                literal = collect_sets(wire, origin)
                assert encoded == [sum(1 << x for x in c) for c in literal]
                for minimum in (0, 1):
                    if process_time() >= end:
                        result = {"status": "cap"}
                    else:
                        result = inspect(encoded, width, minimum)
                        replay_failure(result, literal, width, minimum)
                    summary[n][arm][minimum][result["status"]] += 1
                    view[arm][minimum] = result
    qualified = all(view[arm][0]["survives"] == 8 for view in summary.values() for arm in ARMS[:3])
    qualified &= all(view[arm][1]["survives"] == 8 for view in summary.values() for arm in ("nearest", "dual"))
    return {"cases": results, "summary": summary, "qualified": qualified}


def main():
    before, cpu = perf_counter(), process_time()
    check_freeze()
    prior = json.loads((RESULTS / "controls.json").read_text())
    path = BULK / "controls.json"
    assert prior["qualified"] and digest(path) == prior["generated_sha256"]
    protocol = NOTE.read_text().split("### Follow-up C", 1)[1].split("\n## ", 1)[0].strip()
    save(RESULTS / "circle_freeze.json", {"utc": now(), "protocol": "### Follow-up C" + protocol,
         "script_sha256": digest(Path(__file__)), "primary_freeze_sha256": digest(RESULTS / "freeze.json"),
         "controls_sha256": digest(path), "cpu_cap": CPU_CAP})
    oracle = tiny()
    observed = control_audit(json.loads(path.read_text()), cpu + CPU_CAP)
    first, second, _ = carriers()
    eyes = eye_audit(first, second, cpu + CPU_CAP)
    save(RESULTS / "circle.json", {"eyes": eyes, "controls": observed, "tiny": oracle,
         "runtime": {"cpu_seconds": process_time() - cpu, "wall_seconds": perf_counter() - before}})
    print(observed["summary"], flush=True)
    print({n: {w: view["summary"] for w, view in menu.items()} for n, menu in eyes.items()}, flush=True)


if __name__ == "__main__":
    main()
