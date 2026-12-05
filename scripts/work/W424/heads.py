"""Synthetic distinct-head control for the one-swap shared-suffix identity."""
from fractions import Fraction
from itertools import permutations, product
import json
from random import Random
from time import perf_counter

from calibrate import (ARM_NAMES, DRAWS, apply, emit_trace, inverse,
                       make_plant, read_physical, read_trace, utc)
from openings import LENGTHS, RESULTS, dump, observed_edges, prefixes_from_edges


def earliest_difference(left, right, depth):
    return next((clock for clock in range(1, depth + 1)
                 if left[clock] != right[clock]), None)


def first_displacement_hit(left, right, depth, guard):
    moved = {guard, left[0], right[0]}
    return next((clock for clock in range(1, depth + 1) if left[clock] in moved), None)


def tiny_check():
    counts = {}
    for size in (3, 4, 5):
        reset = tuple(range(size))
        suffixes = [word for width in range(1, 4) for word in product(reset, repeat=width)]
        checked = 0
        sizes = {2: 0, 3: 0}
        for base in permutations(reset):
            back = inverse(base)
            for head_a, head_b in permutations(reset, 2):
                after_a = apply(reset, base, back[head_a])
                after_b = apply(reset, base, back[head_b])
                moved = {glyph for glyph in reset if after_a.index(glyph) != after_b.index(glyph)}
                assert moved == {base[0], head_a, head_b}
                sizes[len(moved)] += 1
                for suffix in suffixes:
                    left, right = (head_a,) + suffix, (head_b,) + suffix
                    reads_a = read_physical(base, back, reset, left)
                    reads_b = read_physical(base, back, reset, right)
                    assert (earliest_difference(reads_a, reads_b, len(suffix))
                            == first_displacement_hit(left, right, len(suffix), base[0]))
                    checked += 1
        counts[size] = {"candidate_stem_suffix_cases": checked, "displacement_sizes": sizes}
    return counts


def verify_pair_mask(packet, geometry, prefix_menu):
    for a, b, depth in prefix_menu:
        assert packet[a][1:depth + 1] == packet[b][1:depth + 1]
    assert len({panel[0] for panel in packet}) == len(packet)
    assert all(x != y for panel in packet for x, y in zip(panel, panel[1:]))
    replayed, _ = observed_edges([panel[1:] for panel in packet])
    assert set(replayed) == set(geometry)


def grade(candidate, reset, packet, menu):
    back = inverse(candidate)
    unname = tuple(reset.index(glyph) for glyph in range(len(reset)))
    guard = reset[candidate[0]]
    physical = [read_physical(candidate, back, reset, panel) for panel in packet]
    traced = [read_trace(back, unname, panel) for panel in packet]
    assert physical == traced
    misses = {}
    for a, b, depth in menu:
        direct = earliest_difference(physical[a], physical[b], depth)
        inferred = first_displacement_hit(packet[a], packet[b], depth, guard)
        assert direct == inferred
        misses[a, b] = direct
    return misses


def supplied_guard_base(base, reset, glyph):
    candidate = base.copy()
    place = candidate.index(reset.index(glyph))
    candidate[0], candidate[place] = candidate[place], candidate[0]
    return candidate


def arm_trial(arm, groups, geometry, menu, width):
    planted, reset, _, _, ciphertext = make_plant(arm, groups)
    alphabet = range(len(reset))
    shared = {glyph for a, _, depth in menu for glyph in ciphertext[a][:depth]}
    open_guard = [glyph for glyph in alphabet if glyph not in shared]
    heads = open_guard[:len(ciphertext)]
    assert len(heads) == len(ciphertext)
    lifted = [[head] + panel for head, panel in zip(heads, ciphertext)]
    damaged = [panel.copy() for panel in lifted]
    damaged[0][0] = lifted[0][2]
    verify_pair_mask(lifted, geometry, menu)
    verify_pair_mask(damaged, geometry, menu)

    witness_base = supplied_guard_base(planted, reset, open_guard[0])
    positive = grade(witness_base, reset, lifted, menu)
    negative = grade(witness_base, reset, damaged, menu)
    assert all(clock is None for clock in positive.values())
    assert negative[0, 1] == 2
    for full in (lifted, damaged):
        for panel in full:
            back = inverse(witness_base)
            slots = read_physical(witness_base, back, reset, panel)
            assert emit_trace(witness_base, reset, slots) == panel

    lifted = [panel[:width + 1] for panel in lifted]
    damaged = [panel[:width + 1] for panel in damaged]
    passes = damaged_passes = 0
    rng = Random(424101 + arm)
    for _ in range(DRAWS):
        candidate = rng.sample(alphabet, len(reset))
        lift = grade(candidate, reset, lifted, menu)
        fault = grade(candidate, reset, damaged, menu)
        guard = reset[candidate[0]]
        passed = all(clock is None for clock in lift.values())
        assert passed == (guard not in shared)
        assert fault[0, 1] in (1, 2)
        passes += passed
        damaged_passes += all(clock is None for clock in fault.values())
    p = Fraction(len(open_guard), len(reset))
    assert damaged_passes == 0
    return {"arm": ARM_NAMES[arm], "draws": DRAWS, "absent_guard_glyph_count": len(open_guard),
            "positive_probability_exact": str(p), "positive_probability": float(p),
            "raw_distinct_heads_passed": passes, "raw_damaged_head_passed": damaged_passes,
            "supplied_key_bodies_replayed": len(LENGTHS) * 2,
            "supplied_safe_guard": open_guard[0], "supplied_damaged_head": damaged[0][0],
            "first_supplied_damaged_e1_w1_mismatch_raw_clock": negative[0, 1]}


def main():
    utc_start = utc()
    start = perf_counter()
    registration = json.loads((RESULTS / "registration.json").read_text(encoding="utf-8"))
    geometry = [tuple(map(tuple, edge)) for edge in registration["aligned"]]
    groups = prefixes_from_edges(geometry, LENGTHS)
    menu = registration["pair_depths"]
    width = max(depth for _, _, depth in menu)
    tiny = tiny_check()
    arms = [arm_trial(i, groups, geometry, menu, width) for i in range(len(ARM_NAMES))]
    receipt = {"utc_start": utc_start, "utc_end": utc(), "wall_seconds": perf_counter() - start,
               "opening_pair_count": len(menu),
               "comparisons_per_candidate": sum(depth for _, _, depth in menu),
               "small_exhaustive": tiny, "arms": arms,
               "eye_candidates_evaluated": 0}
    dump("heads.json", receipt)
    for arm in arms:
        print(arm["arm"], arm["positive_probability_exact"], arm["raw_distinct_heads_passed"],
              arm["raw_damaged_head_passed"])
    print(f"Finished in {receipt['wall_seconds']:.2f} seconds.")


if __name__ == "__main__":
    main()
