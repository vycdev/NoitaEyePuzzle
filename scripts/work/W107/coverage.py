"""Quantify repeat-filter attrition without selecting new Eye matches."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from math import prod
from random import Random
from time import perf_counter

from replay import admissible_geometry, physical_inputs, redraw_body
from screen import OUT, WIDTHS, atlas_masks, disjoint, write_receipt


def excess(body, start, width):
    return width - len(set(body[start:start + width]))


def row_law(menus):
    """Exact success mask for nested width pools with one common priority."""
    law = {(None, 0): Fraction(1)}
    for bit, pool in menus:
        updated = defaultdict(Fraction)
        for (prior, flags), weight in law.items():
            options = (prior,) if prior in pool else tuple(pool)
            for start in options:
                updated[start, flags | (bit if pool[start] else 0)] += weight / len(options)
        law = updated
    result = defaultdict(Fraction)
    for (_, flags), probability in law.items():
        result[flags] += probability
    return dict(result)


def zero_by_first_priority(menus):
    """Choose the first location in the unresolved union and drop menus it satisfies."""
    if not menus:
        return Fraction(1)
    starts = set().union(*(pool for _, pool in menus))
    probability = Fraction(0)
    for start in starts:
        if any(pool.get(start, False) for _, pool in menus):
            continue
        probability += zero_by_first_priority([(bit, pool) for bit, pool in menus if start not in pool])
    return probability / len(starts)


def test_row_law():
    cases = 0
    for seed in range(96):
        rng = Random(2026120310720 + seed)
        sets = [set(range(5)), set(rng.sample(range(5), 3)), set()]
        sets[2] = set(rng.sample(sorted(sets[1]), 2))
        menus = [(1 << i, {start: bool(rng.randrange(2)) for start in sorted(pool)})
                 for i, pool in enumerate(sets)]
        counts = Counter()
        for order in permutations(range(5)):
            flag = sum(bit for bit, pool in menus if next(pool[start] for start in order if start in pool))
            counts[flag] += 1
        exact = {flags: Fraction(count, 120) for flags, count in counts.items()}
        assert row_law(menus) == exact
        assert zero_by_first_priority(menus) == exact.get(0, 0)
        cases += 1
    return cases


def graph(mask_tuple):
    return [(i, j) for i, j in combinations(range(len(mask_tuple)), 2)
            if mask_tuple[i] & mask_tuple[j]]


def displaced_coverage(bodies, sites, masks, match_orientation):
    rows = defaultdict(list)
    for (panel, pair, start, width), starts in sites.items():
        bit = 1 << WIDTHS.index(width)
        pools = {offset: excess(bodies[panel], offset, width) >= 2 for offset in starts
                 if not match_orientation or (offset - start) % 2 == 0}
        rows[panel, pair].append((bit, pools))
    total_law = {0: Fraction(1)}
    panel_laws = [{0: Fraction(1)} for _ in masks]
    zero_factors = []
    setting_coverage = Counter()
    row_detail = []
    for (panel, pair), menus in rows.items():
        assert all(large.keys() >= small.keys() for (_, large), (_, small) in zip(menus, menus[1:]))
        for bit, pool in menus:
            setting_coverage[bit] += sum(pool.values())
        law = row_law(menus)
        assert sum(law.values()) == 1
        zero = zero_by_first_priority(menus)
        assert law.get(0, 0) == zero
        zero_factors.append(zero)
        total_next, panel_next = defaultdict(Fraction), defaultdict(Fraction)
        for row_mask, probability in law.items():
            for count, previous in total_law.items():
                total_next[count + bin(row_mask).count("1")] += probability * previous
            for earlier_mask, previous in panel_laws[panel].items():
                panel_next[row_mask | earlier_mask] += probability * previous
        total_law, panel_laws[panel] = total_next, panel_next
        row_detail.append({"row": (panel, pair), "pool_sizes": [len(pool) for _, pool in menus],
                           "repeat_options": [sum(pool.values()) for _, pool in menus],
                           "mask_law": {flag: ratio(p) for flag, p in law.items()}})
    assert sum(total_law.values()) == 1
    assert total_law[0] == prod(zero_factors)

    # Coverage depends on the multiset of nonzero width masks, not the body identities.
    combined = {(): Fraction(1)}
    for law in panel_laws:
        updated = defaultdict(Fraction)
        for masks_so_far, probability in combined.items():
            for row_mask, weight in law.items():
                masks_after = tuple(sorted(masks_so_far + (row_mask,))) if row_mask else masks_so_far
                updated[masks_after] += probability * weight
        combined = updated
    assert sum(combined.values()) == 1
    with_pair = with_disjoint = Fraction(0)
    for width_masks, probability in combined.items():
        edges = graph(width_masks)
        if edges:
            with_pair += probability
        if disjoint(edges):
            with_disjoint += probability
    return {
        "p_zero_repeat_rich": ratio(total_law[0]),
        "mean_repeat_rich": ratio(sum(k * p for k, p in total_law.items())),
        "p_any_cross_body_pair": ratio(with_pair),
        "p_two_disjoint_body_pairs": ratio(with_disjoint),
        "repeat_eligible_endpoints_by_width": [setting_coverage[1 << i] for i in range(len(WIDTHS))],
        "total_repeat_rich_law": {count: ratio(p) for count, p in sorted(total_law.items())},
        "rows": row_detail,
    }


def ratio(value):
    value = Fraction(value)
    return [value.numerator, value.denominator, float(value)]


def masked_coverage(bodies, sites, masks, primary):
    rng = Random(primary["seeds"][0])
    free = [dict.fromkeys(i for i in range(len(body)) if i not in mask)
            for body, mask in zip(bodies, masks)]
    total_counts = Counter()
    with_pair = with_disjoint = 0
    for counts_and_attempts in primary["shuffle"]:
        shuffled, attempts = zip(*(redraw_body(body, indices, rng)
                                   for body, indices in zip(bodies, free)))
        masks_by_panel = [0] * len(masks)
        repeat_counts = [0] * len(WIDTHS)
        for panel, _, start, width in sites:
            if excess(shuffled[panel], start, width) >= 2:
                bit = WIDTHS.index(width)
                masks_by_panel[panel] |= 1 << bit
                repeat_counts[bit] += 1
        assert repeat_counts == [counts[0] for counts in counts_and_attempts[0]]
        assert list(attempts) == counts_and_attempts[1]
        total_counts[sum(repeat_counts)] += 1
        edges = graph(masks_by_panel)
        with_pair += bool(edges)
        with_disjoint += disjoint(edges)
    return {
        "draws": sum(total_counts.values()),
        "repeat_rich_histogram": dict(sorted(total_counts.items())),
        "draws_with_cross_body_pair": with_pair,
        "draws_with_two_disjoint_body_pairs": with_disjoint,
    }


def main():
    began = perf_counter()
    controls = test_row_law()
    primary = json.loads((OUT / "primary.json").read_text(encoding="utf-8"))
    bodies, rows = physical_inputs()
    sites = admissible_geometry(rows)
    masks = atlas_masks()
    observed = defaultdict(Counter)
    inner = defaultdict(Counter)
    by_panel = defaultdict(Counter)
    for (panel, _, start, width), offsets in sites.items():
        count = excess(bodies[panel], start, width)
        observed[width][count] += 1
        by_panel[panel][width, count] += 1
        inner[width].update(excess(bodies[panel], i, width) for i in offsets)
    receipt = {
        "true_prefix_repeat_counts": observed,
        "all_offset_repeat_counts": inner,
        "true_prefixes_by_panel": {panel: [(width, excess, count)
                                           for (width, excess), count in sorted(counts.items())]
                                  for panel, counts in sorted(by_panel.items())},
        "unconditional_endpoint": displaced_coverage(bodies, sites, masks, False),
        "orientation_endpoint": displaced_coverage(bodies, sites, masks, True),
        "masked_shuffle": masked_coverage(bodies, sites, masks, primary),
        "exact_small_nested_controls": controls,
        "elapsed_seconds": perf_counter() - began,
    }
    write_receipt("coverage.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if not key.endswith("endpoint")}))
    for null in ("unconditional_endpoint", "orientation_endpoint"):
        print(null, {key: value[2] for key, value in receipt[null].items()
                     if key.startswith(("p_", "mean_"))})


if __name__ == "__main__":
    main()
