"""Support bounds for every permutation of the 11 full-block column sizes."""

import itertools
import json
import random
import time
from collections import Counter
from functools import lru_cache

import replay
import site_bounds
import support
import trial


MOD = trial.MOD
CAP = 900
HEIGHTS = tuple(range(1, 12))
SIZES = (30, 40, 45, 50)
ZERO = (0,) * (len(SIZES) + 1)


def full_starts(lead):
    starts = []
    for left, right in zip((0, *site_bounds.PANEL_ENDS), site_bounds.PANEL_ENDS):
        cursor = left
        width = lead
        parity = 0
        while cursor + width <= right:
            if width == trial.WIDTH:
                starts.append((cursor, parity))
            cursor += width
            width = trial.WIDTH
            parity = 1 - parity
    expected = [
        start for start, width in site_bounds.block_slices(tuple((n,) for n in trial.LENGTHS), lead)
        if width == trial.WIDTH
    ]
    assert [start for start, _ in starts] == expected
    return tuple(starts)


def combined(left, right):
    return (max(left[0], right[0]), *(a + b for a, b in zip(left[1:], right[1:])))


def min_vector(left, right):
    return tuple(map(min, zip(left, right)))


def permutations_bound(heights, slices, reverse=False):
    full_mask = (1 << len(heights)) - 1
    width = sum(heights)
    prefixes = [0] * (full_mask + 1)
    for mask in range(1, full_mask + 1):
        lowest = mask & -mask
        prefixes[mask] = prefixes[mask ^ lowest] + heights[lowest.bit_length() - 1]
    best = [None] * (full_mask + 1)
    best[0] = ZERO
    for mask in range(full_mask):
        value = best[mask]
        remaining = full_mask ^ mask
        while remaining:
            lowest = remaining & -remaining
            remaining ^= lowest
            height = heights[lowest.bit_length() - 1]
            start = width - prefixes[mask] - height if reverse else prefixes[mask]
            candidate = combined(value, slices[height, start])
            target = mask | lowest
            best[target] = candidate if best[target] is None else min_vector(candidate, best[target])
    return best[full_mask]


def summarize(values):
    return {"minimum_support_bound": values[0],
            "minimum_exception_bounds": dict(zip(SIZES, values[1:]))}


def row_tables(blocks, height, start):
    return tuple(bytes(sorted(block[start + i] for block in blocks)) for i in range(height))


def outcomes(frequencies):
    return (len(frequencies), *(sum(frequencies[size:]) for size in SIZES))


def slopes_profile(rows):
    if not rows[0]:
        return ZERO
    best = None
    for slope in range(MOD if len(rows) > 1 else 1):
        adjusted = b"".join(row.translate(support.TRANSLATE[(-slope * depth) % MOD])
                            for depth, row in enumerate(rows, 1))
        value = outcomes(sorted(Counter(adjusted).values(), reverse=True))
        best = value if best is None else min_vector(best, value)
    return best


def alternate_profile(rows):
    if not rows[0]:
        return ZERO
    tables = [Counter(row) for row in rows]
    best = None
    for slope in range(MOD if len(rows) > 1 else 1):
        counts = [0] * MOD
        for depth, row in enumerate(tables, 1):
            for value, count in row.items():
                counts[(value - slope * depth) % MOD] += count
        ranked = sorted(counts)
        value = (MOD - counts.count(0), *(sum(ranked[:MOD - size]) for size in SIZES))
        best = value if best is None else min_vector(best, value)
    return best


def cut_bounds(blocks, profile, deadline, audit):
    groups = tuple(tuple(body for body, phase in blocks if phase == parity) for parity in range(2))
    both = groups[0] + groups[1]
    options = [{}, {}]
    for height in HEIGHTS:
        if time.perf_counter() > deadline:
            raise TimeoutError("Full-column support bounds reached the elapsed cap")
        for start in range(trial.WIDTH - height + 1):
            options[0][height, start] = profile(row_tables(both, height, start), audit)
            even = profile(row_tables(groups[0], height, start), audit)
            odd = profile(row_tables(groups[1], height, start), audit)
            options[1][height, start] = combined(even, odd)
    results = {}
    for law, costs in zip(("shared", "independent_parity"), options):
        values = permutations_bound(HEIGHTS, costs)
        assert values == permutations_bound(HEIGHTS, costs, reverse=True)
        widest = min(costs[max(HEIGHTS), start][0]
                     for start in range(trial.WIDTH - max(HEIGHTS) + 1))
        assert widest <= values[0]
        results[law] = {"all_columns": summarize(values), "widest_column_only_support_bound": widest}
    return {"full_blocks_by_parity": tuple(map(len, groups)), **results}


def evaluator():
    @lru_cache(maxsize=16384)
    def profile(rows, audit):
        bounds = slopes_profile(rows)
        if audit:
            assert bounds == alternate_profile(rows)
        return bounds
    return profile


def tiny_controls():
    rng = random.Random(20261208417 ^ 5)
    heights = tuple(range(1, 6))
    for _ in range(96):
        choices = {(height, start): tuple(rng.randrange(12) for _ in ZERO)
                   for height in heights for start in range(sum(heights) - height + 1)}
        optimal = None
        for order in itertools.permutations(heights):
            value = ZERO
            start = 0
            for height in order:
                value = combined(value, choices[height, start])
                start += height
            optimal = value if optimal is None else min_vector(optimal, value)
        assert permutations_bound(heights, choices) == optimal
        assert permutations_bound(heights, choices, reverse=True) == optimal


def plants(deadline):
    rng = random.Random(20261208417)
    records = []
    for i in range(12):
        lead = (5 * i % 29) + 1 if i < 10 else trial.WIDTH
        heights = list(HEIGHTS)
        rng.shuffle(heights)
        order = tuple(height - 1 for height in heights)
        palette = rng.sample(range(MOD), 30)
        shifts = {(orb, phase): (rng.randrange(MOD), rng.randrange(MOD))
                  for orb in order for phase in range(2)}
        row_tape = support.independent_tape(order, trial.WIDTH, "identity")
        column_tape = support.independent_tape(order, trial.WIDTH, "left/top")
        wire = []
        for _, phase in full_starts(lead):
            phase_key = phase if i >= 6 else 0
            message = rng.choices(palette, k=trial.WIDTH)
            plain = dict(zip(row_tape, message))
            encoded = []
            for orb, depth in column_tape:
                slope, intercept = shifts[orb, phase_key]
                encoded.append((plain[orb, depth] + slope * depth + intercept) % MOD)
            rebuilt = {}
            for value, (orb, depth) in zip(encoded, support.tape(order, trial.WIDTH, "left/top")):
                slope, intercept = shifts[orb, phase_key]
                rebuilt[orb, depth] = (value - slope * depth - intercept) % MOD
            assert [rebuilt[site] for site in support.tape(order, trial.WIDTH, "identity")] == message
            wire.append((bytes(encoded), phase))
        result = cut_bounds(wire, evaluator(), deadline, audit=True)
        law = "independent_parity" if i >= 6 else "shared"
        assert result[law]["all_columns"]["minimum_support_bound"] <= 30
        assert result[law]["all_columns"]["minimum_exception_bounds"][30] == 0
        records.append({"lead": lead, "known_law": law, "replayed_full_blocks": len(wire)})
    return records


def scan(packet, deadline, audit):
    cuts = {}
    profile = evaluator()
    wire = bytes(packet)
    for lead in range(1, trial.WIDTH + 1):
        blocks = tuple((wire[start:start + trial.WIDTH], phase) for start, phase in full_starts(lead))
        try:
            cuts[lead] = cut_bounds(blocks, profile, deadline, audit)
        except TimeoutError:
            break
    return cuts


def main():
    start = time.perf_counter()
    deadline = start + CAP
    tiny_controls()
    supplied = plants(deadline)
    eyes, chart, _, physical, _ = trial.load_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    raw_pupils = tuple(tuple(25 * a + 5 * b + c for a, b, c in panel.digits) for panel in physical)
    assert raw_pupils == eyes
    assert tuple(tuple(replay.base5_digits(value) for value in panel) for panel in eyes) == tuple(
        panel.digits for panel in physical)
    eye = scan(support.flatten(raw_pupils, ranks), deadline, audit=True)
    print(f"Finished {len(eye)} Eye cuts: {time.perf_counter() - start:.2f}s", flush=True)
    controls, _ = trial.sample_controls(eyes)
    nulls = {}
    for arm, packets in controls.items():
        nulls[arm] = []
        for packet in packets[:4]:
            nulls[arm].append(scan(support.flatten(packet, ranks), deadline, audit=False))
            if len(nulls[arm][-1]) != trial.WIDTH:
                break
        print(f"Finished {arm}: {time.perf_counter() - start:.2f}s", flush=True)
    receipt = {
        "known_column_order_count": 39_916_800,
        "palettes": SIZES,
        "tiny_permutation_oracles": 96,
        "supplied_order_plants": supplied,
        "eye_by_cut": eye,
        "null_by_cut": nulls,
        "elapsed_seconds": time.perf_counter() - start,
    }
    (trial.RESULTS / "full_columns.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n",
                                                    encoding="utf-8")


if __name__ == "__main__":
    main()
