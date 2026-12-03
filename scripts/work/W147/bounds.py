#!/usr/bin/env python3
"""Bound how often the full-multiset null could show reflection."""

import json
import time
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb, factorial, prod

from replay import check_edges, edges, local_view
from screen import DRAWS, RESULTS, geometry, load_inputs, no_double


def no_double_count(counts):
    """Inclusion-exclusion over bonds between consecutive copies of each glyph."""
    n = sum(counts)
    total = 0
    for glued in product(*(range(count) for count in counts)):
        if sum(glued) % 2:
            sign = -1
        else:
            sign = 1
        multiplicities = [count - n_glued for count, n_glued in zip(counts, glued)]
        ways = factorial(sum(multiplicities)) // prod(map(factorial, multiplicities))
        total += sign * ways * prod(comb(count - 1, n_glued) for count, n_glued in zip(counts, glued))
    assert 0 <= total <= factorial(n) // prod(map(factorial, counts))
    return total


def scaled_group_count(count, n_labels):
    total = Fraction()
    for n_swaps in range(n_labels // 2 + 1):
        fixed = n_labels - 2 * n_swaps
        if fixed and count % 2:
            continue
        matchings = factorial(n_labels) // (factorial(fixed) * 2**n_swaps * factorial(n_swaps))
        orientations = 2 ** (count * n_swaps)
        reorderings = factorial(count)**n_swaps * factorial(count // 2)**fixed
        total += Fraction(matchings * orientations, reorderings)
    return total


def mirrorable_count(counts):
    """Count unrestricted words whose two centerless halves admit an involution."""
    n = sum(counts)
    h = n // 2
    center_indices = range(len(counts)) if n % 2 else (None,)
    total = Fraction()
    for center_index in center_indices:
        residual = [count - int(index == center_index) for index, count in enumerate(counts)]
        groups = Counter(count for count in residual if count)
        total += factorial(h) * prod(scaled_group_count(count, labels)
                                     for count, labels in groups.items())
    assert total.denominator == 1
    assert 0 <= total <= factorial(n) // prod(map(factorial, counts))
    return total.numerator


def all_words(counts):
    """Enumerate multiset words by visiting each available next glyph once."""
    remaining = list(counts)
    prefix = []
    length = sum(remaining)

    def extend():
        if len(prefix) == length:
            yield tuple(prefix)
            return
        for label, count in enumerate(remaining):
            if count:
                remaining[label] -= 1
                prefix.append(label)
                yield from extend()
                prefix.pop()
                remaining[label] += 1

    yield from extend()


def verify_counts():
    cases = 0
    arrangements = 0
    for counts in product(range(4), repeat=4):
        if not 2 <= sum(counts) <= 8:
            continue
        distinct = tuple(count for count in counts if count)
        good = mirrorable = 0
        for word in all_words(counts):
            arrangements += 1
            good += no_double(word)
            mirrorable += check_edges(edges([local_view(word, "half")])) is not None
        assert good == no_double_count(distinct)
        assert mirrorable == mirrorable_count(distinct)
        cases += 1
    return cases, arrangements


def fraction_json(value):
    return {"numerator": value.numerator, "denominator": value.denominator, "decimal": float(value)}


def main():
    start = time.monotonic()
    cases, arrangements = verify_counts()
    atlas, bodies, _ = load_inputs()
    items, _ = geometry(atlas, bodies)
    support = json.loads((RESULTS / "opportunity.json").read_bytes())
    status = {(row["comparison"], row["mode"]): row["primary_support"]["status"]
              for row in support["rows"]}
    expected = Fraction()
    rows = []
    for ident, _, _, windows, forward in items:
        active_modes = [mode for mode in ("half", "whole") if status[ident, mode] != "impossible"]
        if not active_modes:
            continue
        layouts = []
        factors = []
        for window in (windows if forward is None else windows[:1]):
            counts = tuple(Counter(window).values())
            denominator = no_double_count(counts)
            numerator = mirrorable_count(counts)
            layouts.append({"all_centerless_reversal_layouts": numerator,
                            "no_double_layouts": denominator})
            factors.append(min(Fraction(numerator, denominator), Fraction(1)))
        upper = prod(factors)
        expected += DRAWS * len(active_modes) * upper
        rows.append({"comparison": ident, "modes": active_modes, "counted_legs": layouts,
                     "per_draw_upper_bound": fraction_json(upper)})
    output = {"tiny_profiles_checked": cases, "tiny_arrangements_checked": arrangements,
              "rows": rows, "expected_hits_upper_bound": fraction_json(expected),
              "seconds": time.monotonic() - start}
    (RESULTS / "bounds.json").write_text(json.dumps(output, indent=2) + "\n")
    print({"tiny_profiles": cases, "tiny_arrangements": arrangements,
           "expected_hits_upper_bound": float(expected)})


if __name__ == "__main__":
    main()
