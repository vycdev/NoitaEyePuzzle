#!/usr/bin/env python3
"""Count histogram-preserving source shuffles compatible with each registered layout."""

import json
import math
import random
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product

from margin import (
    ARMS, LENGTHS, MODES, ROOT, TEXT, Layout, alignment, audit_layouts, equivalent_partition,
    inspect, plant_values, read_packets, registered_layouts, synthetic_packet,
)

SEED = 302227300
TINY_SEED = 302227400
FIXED = (0, 1, 2, 3, 4, 5, 18, 19, 20, 21, 22, 23)
OUTPUT = ROOT / "results/work/W302/exact_source_null.json"


def vector_add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def vector_subtract(a, b):
    return tuple(x - y for x, y in zip(a, b))


def free_denominator(text, fixed):
    denominator = 1
    pos = 0
    for span in text:
        free = Counter(letter for i, letter in enumerate(span, pos) if i not in fixed)
        denominator *= math.factorial(sum(free.values())) // math.prod(
            math.factorial(n) for n in free.values())
        pos += len(span)
    return denominator


def prepare(groups, text, fixed):
    """Build residual letter quotas and unpinned glyph-group profile counts."""
    letters = sorted(set("".join(text)))
    remaining = {letter: tuple(span.count(letter) for span in text) for letter in letters}
    span_ids = tuple(i for i, span in enumerate(text) for _ in span)
    glyph_positions = defaultdict(list)
    for i, key in enumerate(groups):
        glyph_positions[key].append(i)
    banks = tuple(sorted({bank for bank, _ in glyph_positions}))
    profiles = Counter()
    bindings = {}
    joined = "".join(text)
    for (bank, glyph), positions in sorted(glyph_positions.items()):
        span_counts = Counter(span_ids[i] for i in positions)
        profile = tuple(span_counts[i] for i in range(len(text)))
        pinned_letters = {joined[i] for i in positions if i in fixed}
        if len(pinned_letters) > 1:
            return None
        if pinned_letters:
            letter = pinned_letters.pop()
            if (bank, letter) in bindings:
                return None
            bindings[bank, letter] = glyph
            remaining[letter] = vector_subtract(remaining[letter], profile)
            if min(remaining[letter]) < 0:
                return None
        else:
            profiles[bank, profile] += 1
    return banks, profiles, remaining, set(bindings)


def by_letter(prepared):
    if prepared is None:
        return 0
    banks, profiles, remaining, pinned = prepared
    kinds = tuple(sorted(profiles))
    profile_slots = {bank: [i for i, (direction, _) in enumerate(kinds) if direction == bank]
                     for bank in banks}
    options = []
    for letter, need in remaining.items():
        if not any(need):
            continue
        choices = [([-1] + profile_slots[bank]) if (bank, letter) not in pinned else [-1] for bank in banks]
        valid = []
        for pick in product(*choices):
            picked = tuple(i for i in pick if i != -1)
            totals = tuple(sum(kinds[i][1][j] for i in picked) for j in range(len(need)))
            if totals == need:
                valid.append(picked)
        if not valid:
            return 0
        options.append(tuple(valid))
    options.sort(key=len)

    @lru_cache(maxsize=None)
    def count(index, available):
        if index == len(options):
            return int(not any(available))
        total = 0
        for picked in options[index]:
            ways = math.prod(available[j] for j in picked)
            if ways:
                after = list(available)
                for j in picked:
                    after[j] -= 1
                total += ways * count(index + 1, tuple(after))
        return total

    return count(0, tuple(profiles[kind] for kind in kinds))


def by_glyph_group(prepared):
    if prepared is None:
        return 0
    banks, profiles, remaining, pinned = prepared
    letters = tuple(remaining)
    classes = tuple(sorted(profiles, key=lambda key: (-sum(key[1]), key)))
    bits = {bank: 1 << i for i, bank in enumerate(banks)}
    blocked = tuple(sum(bits[bank] for bank in banks if (bank, letter) in pinned) for letter in letters)
    counts = tuple(remaining[letter] for letter in letters)

    @lru_cache(maxsize=None)
    def assign(row, quotas, used):
        if row == len(classes):
            return int(not any(map(any, quotas)))
        bank, profile = classes[row]
        flag = bits[bank]
        eligible = [
            i for i, quota in enumerate(quotas)
            if not used[i] & flag and all(got >= need for got, need in zip(quota, profile))
        ]
        multiplicity = profiles[bank, profile]
        total = 0
        for picked in combinations(eligible, multiplicity):
            reduced = list(quotas)
            blocked = list(used)
            for i in picked:
                reduced[i] = vector_subtract(reduced[i], profile)
                blocked[i] |= flag
            total += assign(row + 1, tuple(reduced), tuple(blocked))
        return math.factorial(multiplicity) * total

    return assign(0, counts, blocked)


def capacity(groups, text):
    glyph_groups = len(set(groups))
    bank_count = len({bank for bank, _ in groups})
    maximum = sum(min(n, bank_count) for n in Counter("".join(text)).values())
    return glyph_groups, maximum


def forecast_floor(groups):
    trained = set(groups[:LENGTHS[0]])
    predictions = [(i, group) for i, group in enumerate(groups[LENGTHS[0]:], LENGTHS[0])
                   if group in trained]
    counts = (len(predictions), len({group for _, group in predictions}),
              sum(not 18 <= i < 24 for i, _ in predictions))
    return counts, all(got >= need for got, need in zip(counts, (6, 4, 3)))


def exact_count(groups, replay, text, fixed):
    capacity_a = capacity(groups, text)
    capacity_b = capacity(replay, text)
    assert capacity_a == capacity_b
    primary = prepare(groups, text, fixed)
    independent = prepare(replay, text, fixed)
    indicated = by_letter(primary) if capacity_a[0] <= capacity_a[1] else 0
    # The independent grouped recursion is often falsified earlier by the pinned word.
    counted = by_glyph_group(independent)
    assert indicated == counted
    return indicated, capacity_a, primary is not None


def brute(groups, text, fixed):
    variants = []
    pos = 0
    for span in text:
        keep = {i: letter for i, letter in enumerate(span) if i + pos in fixed}
        variants.append(tuple(candidate for candidate in set(permutations(span))
                              if all(candidate[i] == letter for i, letter in keep.items())))
        pos += len(span)
    total = 0
    for spans in product(*variants):
        chars = tuple(letter for span in spans for letter in span)
        if equivalent_partition(tuple((bank, letter, glyph) for letter, (bank, glyph) in zip(chars, groups))):
            total += 1
    return total, math.prod(map(len, variants))


def tiny_controls():
    reports = []
    alphabet = "ABC"
    for case in range(24):
        rng = random.Random(TINY_SEED + case)
        spans = ["".join(rng.choices(alphabet, k=4)) for _ in range(3)]
        spans[1] = spans[0][0] + spans[1][1:]
        banks = (0,) if case % 2 == 0 else (0, 1)
        keys = [dict(zip(alphabet, rng.sample(range(8), len(alphabet)))) for _ in banks]
        pattern = tuple(banks[i % len(banks)] for i in range(12))
        groups = tuple((bank, keys[bank][letter]) for bank, letter in zip(pattern, "".join(spans)))
        perturbed = list(groups)
        at = 1 + case % 3
        perturbed[at] = perturbed[at][0], 8
        entries = []
        for name, sequence in (("encoded", groups), ("perturbed", tuple(perturbed))):
            counted, _, _ = exact_count(sequence, sequence, spans, (0, 4))
            direct, denominator = brute(sequence, spans, (0, 4))
            assert counted == direct and denominator == free_denominator(spans, (0, 4))
            if name == "encoded":
                assert counted > 0
            entries.append({"variant": name, "exact": counted, "denominator": denominator})
        reports.append({"seed": TINY_SEED + case, "counts": entries})
    return reports


def score_layout(layout, main, physical, mode):
    chars = alignment(main, layout.positions(), TEXT, mode)
    groups = tuple((bank, glyph) for bank, _, glyph in chars)
    replay = []
    for start, span in zip(layout.starts, TEXT):
        for cell in physical[start:start + len(span)]:
            if mode == "split":
                bank = cell.direction
            else:
                bank = 0
            replay.append((bank, cell.glyph))
    assert groups == tuple(replay)
    count, (glyph_groups, capacity_limit), pins_legal = exact_count(groups, replay, TEXT, FIXED)
    floor, qualifies = forecast_floor(groups)
    return {"panel": layout.panel, "arm": layout.arm, "starts": layout.starts,
            "mode": mode, "compatible_shuffles": count,
            "qualifying_shuffles": count if qualifies else 0, "pins_consistent": pins_legal,
            "bank_glyph_groups": glyph_groups, "capacity": capacity_limit, "forecast_floor_counts": floor}


def controls():
    reports = []
    for case in range(12):
        parity = case % 2
        arm, mode = ARMS[case // 2 % len(ARMS)], MODES[parity]
        widths = (26, 14 + parity, 20 + parity, 28 + parity, 27)
        b = 26 + widths[1]
        starts = {"continued": (26, b, b + 19), "three-line": (26, b, b + widths[2]),
                  "contiguous": (26, 40, 59)}[arm]
        layout = Layout("plant", arm, starts)
        values, _, _, _ = plant_values(layout.positions(), widths, mode, random.Random(SEED + case))
        main, independent = synthetic_packet(values, widths)
        assert inspect(alignment(main["plant"], layout.positions(), TEXT, mode))["stage"] == "qualified"
        report = score_layout(layout, main["plant"], independent["plant"], mode)
        assert report["qualifying_shuffles"] > 0
        reports.append({"seed": SEED + case, **report})
    return reports


def main():
    start = time.monotonic()
    tiny = tiny_controls()
    planted = controls()
    panels, independent = read_packets()
    layouts, _ = registered_layouts(panels)
    assert layouts == audit_layouts(independent)
    eye = [score_layout(layout, panels[layout.panel], independent[layout.panel], mode)
           for layout in layouts for mode in MODES]
    denominator = free_denominator(TEXT, FIXED)
    receipt = {"denominator": denominator, "layouts": eye, "controls": planted, "tiny": tiny,
               "elapsed_seconds": time.monotonic() - start}
    OUTPUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"denominator": denominator, "eye_rows": len(eye),
                      "eye_over_capacity": sum(row["bank_glyph_groups"] > row["capacity"] for row in eye),
                      "eye_compatible": sum(row["compatible_shuffles"] for row in eye),
                      "plant_qualifying_counts": [row["qualifying_shuffles"] for row in planted],
                      "seconds": receipt["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
