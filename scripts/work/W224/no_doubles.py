"""Bound the shared alphabet from Eye supports and the universal no-double rule."""

import argparse
import os
import random
import subprocess
import time
from collections import defaultdict
from itertools import combinations, permutations

import independent
from copies import ORIGINS, qualify_origins
from screen import GENERATED, read_protocol, PREFIX, RESULTS, ROOT, WIDTH, dump, pin, read_inputs, utc
from framing import extract_geometry, rendered_rows

SEED = 20266203224
COUNTER = ROOT / "scripts/work/W066/union_bound.c"


def interval_capacity(width, a, b):
    candidates = [(min(a * groups, width - b * groups), groups) for groups in range(1, width + 1)]
    return max(candidates)


def interval_witness(width, a, b, count, groups):
    sizes = [1] * groups
    remaining = count - groups
    for i in range(groups):
        extra = min(a - 1, remaining)
        sizes[i] += extra
        remaining -= extra
    assert remaining == 0
    slots = []
    start = 0
    for size in sizes:
        slots.extend(range(start, start + size))
        start += size + b
    assert start <= width
    return slots


def is_valid(palette, forbidden, width):
    return all((a - b) % width not in forbidden and (b - a) % width not in forbidden
               for a, b in combinations(palette, 2))


def qualify_intervals():
    cases = 0
    for width in range(5, 14):
        for a in range(1, width // 2 + 1):
            for b in range(a, width // 2 + 1):
                if 2 * a - 2 > b:
                    continue
                distance = set(range(a, b + 1))
                observed = max(count for count in range(1, width + 1) if any(
                    is_valid(palette, distance, width) for palette in combinations(range(width), count)))
                count, groups = interval_capacity(width, a, b)
                palette = interval_witness(width, a, b, count, groups)
                assert observed == count and is_valid(palette, distance, width)
                cases += 1
    return cases


def universal_limits(phases, longest):
    records = []
    for (sign, h, k), phase in phases.items():
        direct = [(independent.HITT[(t + h) % 23] + sign * independent.KRYHA[(t + k) % 17]) % WIDTH
                  for t in range(longest - 1)]
        assert direct == [(b - a) % WIDTH for a, b in zip(phase, phase[1:])]
        steps = {min(value, WIDTH - value) for value in direct}
        if 0 in steps:
            index = direct.index(0)
            chart = list(reversed(range(WIDTH)))
            delta = phase[index]
            assert chart[(delta + 7) % WIDTH] == chart[(phase[index + 1] + 7) % WIDTH]
            records.append({"origin": [sign, h, k], "distances": sorted(steps), "capacity": 0,
                            "zero_step_witness_cell": index})
            continue
        choices = []
        for a in sorted(steps):
            for b in sorted(steps):
                if a <= b and 2 * a - 2 <= b and set(range(a, b + 1)) <= steps:
                    limit, clusters = interval_capacity(WIDTH, a, b)
                    choices.append((limit, a, b, clusters))
        limit, a, b, groups = min(choices)
        record = {"origin": [sign, h, k], "distances": sorted(steps), "interval": [a, b], "capacity": limit}
        if steps == set(range(a, b + 1)):
            slots = interval_witness(WIDTH, a, b, limit, groups)
            assert is_valid(slots, steps, WIDTH)
            record["witness_palette"] = slots
        records.append(record)
    return records


def read_counter():
    binary = GENERATED / "inventory_counter"
    subprocess.run(["cc", "-std=c17", "-Wall", "-Wextra", "-Werror", "-O3", str(COUNTER), "-o", str(binary)],
                   check=True, env={**os.environ, "TMPDIR": str(GENERATED)}, timeout=60)
    return binary


def execute(binary, mode, jobs):
    lines = []
    for width, sets in jobs:
        lines.append(f"{width} -1 4")
        lines.extend(" ".join(map(str, (len(values), *sorted(values)))) for values in sets)
    output = subprocess.run([str(binary), mode], input="\n".join(lines) + "\n", text=True,
                            capture_output=True, check=True, timeout=300).stdout
    records = [tuple(map(int, row.split())) for row in output.splitlines()]
    assert len(records) == len(jobs)
    return records


def supports(raw, phases, skip):
    by_label = defaultdict(set)
    for row in raw:
        for glyph, phase in zip(row[1 + skip:], phases[skip:]):
            by_label[glyph].add((-phase) % WIDTH)
    return by_label


def selected(mapping):
    return tuple(sorted(mapping, key=lambda glyph: (-len(mapping[glyph]), glyph))[:4])


def oracle(sets, width):
    return min(len({(value + shift) % width for support, shift in zip(sets, (0, *offsets))
                    for value in support}) for offsets in permutations(range(1, width), 3))


def qualify_counter(binary):
    rng = random.Random(SEED)
    jobs = [(width, [set(rng.sample(range(width), rng.randrange(width + 1))) for _ in range(4)])
            for width in (5, 7) for _ in range(128)]
    expected = [oracle(values, width) for width, values in jobs]
    chart = rng.sample(range(WIDTH), WIDTH)
    for origin in rng.sample(ORIGINS, 16):
        sign, h, k = origin
        phases = [independent.displacement(t, 1, sign, h, k) for t in range(136)]
        palette = rng.sample(range(WIDTH), 30)
        lengths = (98, 102, 117, 101, 136, 123, 118, 119, 113)
        raw = [[124] + [chart[(rng.choice(palette) + phase) % WIDTH] for phase in phases[:length]]
               for length in lengths]
        found = supports(raw, phases, 0)
        assert all((chart.index(glyph) + value) % WIDTH in palette for glyph, values in found.items()
                   for value in values)
        jobs.append((WIDTH, [found[glyph] for glyph in selected(found)]))
    primary, replay = (execute(binary, mode, jobs) for mode in ("union", "absence"))
    assert primary == replay
    assert [minimum for minimum, _ in primary[:len(expected)]] == expected
    assert all(minimum <= 30 for minimum, _ in primary[len(expected):])
    return {"exhaustive_tiny_cases": len(expected), "planted_packets": 16,
            "plant_minimum_range": [min(m for m, _ in primary[len(expected):]),
                                    max(m for m, _ in primary[len(expected):])]}


def support_records(binary, raw, panels, phases):
    alternate = [extract_geometry(rendered_rows(panel)) for panel in panels]
    assert raw == alternate
    inputs, replays, records, witnesses = [], [], [], []
    for (sign, h, k), path in phases.items():
        offsets = [independent.displacement(t, 1, sign, h, k) for t in range(len(path))]
        for skip in (0, PREFIX):
            sets = supports(raw, path, skip)
            replay_sets = {glyph: {(-offsets[i]) % WIDTH for row in alternate for i in range(skip, len(row) - 1)
                                   if row[i + 1] == glyph} for glyph in sets}
            assert sets == replay_sets
            anchors = selected(sets)
            inputs.append((WIDTH, [sets[glyph] for glyph in anchors]))
            replays.append((WIDTH, [replay_sets[glyph] for glyph in anchors]))
            witness = [sorted(sets[glyph]) for glyph in anchors]
            records.append({"origin": [sign, h, k], "skip": skip, "labels": anchors})
            witnesses.append(witness)
    primary = execute(binary, "union", inputs)
    replay = execute(binary, "absence", replays)
    assert primary == replay
    for record, (minimum, count) in zip(records, primary):
        assert count == (WIDTH - 1) * (WIDTH - 2) * (WIDTH - 3)
        record["lower_bound"] = minimum
    return records, witnesses, sum(count for _, count in primary)


def run():
    started = utc()
    timer = time.perf_counter()
    protocol = read_protocol(b"### Follow-up 5 ")
    controls = {"exhaustive_intervals": qualify_intervals()}
    binary = read_counter()
    controls.update(qualify_counter(binary))
    _, raw, panels, inputs = read_inputs()
    longest = max(map(len, raw)) - 1
    phases = qualify_origins(longest)
    upper = universal_limits(phases, longest)
    try:
        lower, witnesses, checks = support_records(binary, raw, panels, phases)
    except subprocess.TimeoutExpired as failure:
        lower, witnesses, checks = [], [], 0
        status = f"UNKNOWN: counter capped after {failure.timeout} seconds"
    else:
        status = "complete"
    upper_by_origin = {tuple(row["origin"]): row["capacity"] for row in upper}
    ranges = {}
    for skip in (0, PREFIX):
        for sign in (1, -1):
            rows = [row for row in lower if row["skip"] == skip and row["origin"][0] == sign]
            support = [row["lower_bound"] for row in rows]
            gap = [row["lower_bound"] - upper_by_origin[tuple(row["origin"])] for row in rows]
            ranges[f"{skip}:{sign}"] = {"capacity_range": [min(upper_by_origin[origin] for origin in ORIGINS
                if origin[0] == sign), max(upper_by_origin[origin] for origin in ORIGINS if origin[0] == sign)],
                "lower_bound_range": [min(support), max(support)] if support else [],
                "strict_gaps": sum(n > 0 for n in gap), "min_gap": min(gap) if gap else None,
                "lower_bound_over_30": sum(n > 30 for n in support)}
    proofs = dump(GENERATED / "no_double_witnesses.json", {"universal_limits": upper,
                  "support_records": lower, "support_sets": witnesses})
    print(dump(RESULTS / "no_doubles.json", {"started": started, "ended": utc(), "status": status,
          "seconds": time.perf_counter() - timer, "protocol": pin(protocol), "inputs": inputs,
          "counter_source": pin(COUNTER.read_bytes()), "controls": controls, "clock_origins": len(ORIGINS),
          "adjacent_steps": longest - 1, "support_windows": len(lower),
          "relative_assignments_each_route": checks, "ranges": ranges, "witnesses": proofs}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run",))
    parser.parse_args()
    run()
