#!/usr/bin/env python3
"""Tighten the null-rate bound by retaining the common literal chart."""

import json
import random
import time
from collections import Counter
from fractions import Fraction
from itertools import product
from math import factorial, prod

from bounds import all_words, fraction_json, no_double_count
from opportunity import center_choices, component_key, component_rows, rotate
from replay import check_edges, edges, local_view
from screen import DRAWS, MODES, RESULTS, geometry, load_inputs

SEED = 147221
TINY_CASES = 72


def fixed_weight(colors, counted_legs):
    if any(n % 2 for color in colors for n in color):
        return Fraction()
    return Fraction(1, prod(factorial(color[leg] // 2) for color in colors for leg in counted_legs))


def swaps_weight(colors, counted_legs):
    counts = [color[leg] for color in colors for leg in counted_legs]
    return Fraction(2 ** sum(counts), prod(map(factorial, counts)))


def weighted_component_group(cyclic, colors, size, counted_legs):
    self_weight = fixed_weight(colors, counted_legs)
    if cyclic and len(colors) % 2 == 0:
        half = len(colors) // 2
        if colors == rotate(colors, half):
            self_weight += swaps_weight(colors[:half], counted_legs)
    rotations = sum(colors == rotate(colors, offset) for offset in range(len(colors))) if cyclic else 1
    pair_weight = rotations * swaps_weight(colors, counted_legs)
    weighted_sum = Fraction()
    for paired in range(size // 2 + 1):
        singles = size - 2 * paired
        matchings = factorial(size) // (factorial(singles) * 2**paired * factorial(paired))
        weighted_sum += matchings * pair_weight**paired * self_weight**singles
    return weighted_sum


def joint_numerator(histograms, forward, mode):
    widths = list(map(lambda counts: sum(counts.values()), histograms))
    counted_legs = (0,) if forward is not None else (0, 1)
    arrangements = prod(factorial(widths[leg] // 2) for leg in counted_legs)
    centers = center_choices(histograms, widths, forward, None)
    unrestricted = Fraction()
    for choice in centers:
        residual = [Counter(counts) for counts in histograms]
        for histogram, center in zip(residual, choice):
            if center is not None:
                histogram[center] -= 1
        left, right = map(lambda counts: +counts, residual)
        weights = {a: (left[a], right[a]) for a in left.keys() | right.keys()}
        active = {a: forward[a] for a in left} if forward is not None else None
        fixed = set(choice) if mode == "whole" else set()
        groups = Counter()
        weight = Fraction(1)
        for cyclic, labels in component_rows(weights, active):
            colors = tuple(weights[a] for a in labels)
            if fixed.intersection(labels):
                weight *= fixed_weight(colors, counted_legs)
            else:
                groups[component_key(cyclic, colors)] += 1
        for (cyclic, colors), size in groups.items():
            weight *= weighted_component_group(cyclic, colors, size, counted_legs)
        unrestricted += arrangements * weight
    assert unrestricted.denominator == 1
    return unrestricted.numerator


def independent_numerator(histograms, forward, mode):
    words = [all_words(tuple(histogram[a] for a in range(4))) for histogram in histograms]
    if forward is not None:
        return sum(
            check_edges(edges(local_view(word, mode) for word in (a, tuple(forward[g] for g in a)))) is not None
            for a in words[0]
        )
    buckets = []
    for leg in words:
        counts = Counter()
        for word in leg:
            literal_edges = frozenset(edges([local_view(word, mode)]))
            if check_edges(literal_edges) is not None:
                counts[literal_edges] += 1
        buckets.append(counts)
    return sum(a_count * b_count for (a, a_count), (b, b_count) in product(
        buckets[0].items(), buckets[1].items()
    ) if check_edges(a | b) is not None)


def verify_counts():
    rng = random.Random(SEED)
    agreements = 0
    for trial in range(TINY_CASES):
        histograms = [Counter(rng.choices(range(4), k=rng.randint(2, 7))) for _ in range(2)]
        forward = None
        if trial % 2 == 0:
            forward = dict(enumerate(rng.sample(range(4), 4)))
            histograms[1] = Counter({forward[a]: count for a, count in histograms[0].items()})
        for mode in MODES:
            count = joint_numerator(histograms, forward, mode)
            assert count == independent_numerator(histograms, forward, mode), (
                trial, histograms, forward, mode, count,
            )
            agreements += 1
    return agreements


def main():
    start = time.monotonic()
    checks = verify_counts()
    atlas, bodies, _ = load_inputs()
    items, _ = geometry(atlas, bodies)
    support = {(row["comparison"], row["mode"]): row["primary_support"]["status"] for row in
               json.loads((RESULTS / "opportunity.json").read_bytes())["rows"]}
    rows = []
    expected = Fraction()
    for ident, _, _, windows, forward in items:
        histograms = list(map(Counter, windows))
        denom = prod(no_double_count(tuple(histogram.values()))
                     for histogram in (histograms if forward is None else histograms[:1]))
        for mode in MODES:
            if support[ident, mode] == "impossible":
                continue
            num = joint_numerator(histograms, forward, mode)
            bound = min(Fraction(num, denom), Fraction(1))
            rows.append({"comparison": ident, "mode": mode, "chart_compatible_layouts": num,
                         "no_double_layouts": denom, "per_draw_upper_bound": fraction_json(bound)})
            expected += DRAWS * bound
    output = {"tiny_profiles_checked": TINY_CASES, "independent_numerator_checks": checks,
              "rows": rows, "expected_hits_upper_bound": fraction_json(expected),
              "seconds": time.monotonic() - start}
    (RESULTS / "chart_bounds.json").write_text(json.dumps(output, indent=2) + "\n")
    print({"tiny_numerator_checks": checks, "expected_hits_upper_bound": float(expected)})


if __name__ == "__main__":
    main()
