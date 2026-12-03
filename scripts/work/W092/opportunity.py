"""Count expected ABACBAB occurrences under a histogram/no-double null."""

import json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import comb, factorial, prod
from time import perf_counter

from hold_model import pairwise_match, starts
from screen import LENGTHS, published_sheet, record


def multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return tuple(result)


@lru_cache(maxsize=None)
def color_polynomial(count, require_boundary=False):
    if not count:
        return (0,) if require_boundary else (1,)
    terms = []
    for joins in range(count):
        blocks = count - joins
        weight = (-1) ** joins * comb(count - 1, joins) * (factorial(count) // factorial(blocks))
        terms.append(weight * blocks if require_boundary else weight)
    return tuple(terms)


def free_colors(counts):
    polynomial = (1,)
    for count in counts:
        polynomial = multiply(polynomial, color_polynomial(count))
    return polynomial


def expand_interleavings(polynomial, blocks_before_joins):
    total = 0
    for joins, coefficient in enumerate(polynomial):
        if coefficient:
            total += coefficient * factorial(blocks_before_joins - joins)
    return total


def integral_count(numerator, counts):
    scaled_by = prod(factorial(count) for count in counts)
    result, remainder = divmod(numerator, scaled_by)
    assert remainder == 0 and result >= 0
    return result


def unmarked_count(counts):
    polynomial = free_colors(counts)
    return integral_count(expand_interleavings(polynomial, sum(counts)), counts)


def marked_count(a, b, others):
    """The marker encodes a distinguished hit. Ban A|marker and marker|B."""
    free = free_colors(others)
    a_free = color_polynomial(a)
    b_free = color_polynomial(b)
    a_fixed = color_polynomial(a, require_boundary=True)
    b_fixed = color_polynomial(b, require_boundary=True)
    counts = (a, b, *others)
    size = sum(counts)
    all_interleavings = expand_interleavings(multiply(multiply(free, a_free), b_free), size + 1)
    left_forbidden = expand_interleavings(multiply(multiply(free, a_fixed), b_free), size)
    right_forbidden = expand_interleavings(multiply(multiply(free, a_free), b_fixed), size)
    both_forbidden = expand_interleavings(multiply(multiply(free, a_fixed), b_fixed), size - 1)
    return integral_count(all_interleavings - left_forbidden - right_forbidden + both_forbidden, counts)


@lru_cache(maxsize=None)
def exact_counts(counts):
    no_double = unmarked_count(counts)
    grouped = Counter(counts)
    occurrences = 0
    for a, b, c in product(grouped, repeat=3):
        if min(a, b) < 3 or c < 1:
            continue
        # Choose three different labels of these multiplicities in A, B, C order.
        assignments = grouped[a] * (grouped[b] - (b == a)) * (grouped[c] - (c == a) - (c == b))
        if assignments == 0:
            continue
        assert assignments > 0
        others = list(counts)
        for consumed in (a, b, c):
            others.remove(consumed)
        occurrences += assignments * marked_count(a - 3, b - 3, (c - 1, *others))
    return no_double, occurrences


def audit():
    total_words = checked_histograms = total_marked = 0
    for length, alphabet in [(length, 4) for length in range(9)] + [(9, 3)]:
        counts = {}
        for word in product(range(alphabet), repeat=length):
            total_words += 1
            observed = counts.setdefault(tuple(word.count(label) for label in range(alphabet)), [0, 0])
            if any(left == right for left, right in zip(word, word[1:])):
                continue
            observed[0] += 1
            observed[1] += len(starts(word, pairwise_match))
        for histogram, observed in counts.items():
            assert exact_counts(tuple(sorted(count for count in histogram if count))) == tuple(observed), (
                histogram, observed,
            )
            total_marked += observed[1]
            checked_histograms += 1
    return dict(words=total_words, histograms=checked_histograms, marked_occurrences=total_marked)


def as_numbers(value):
    return dict(exact=str(value), approximate=float(value))


def main():
    begin = perf_counter()
    checked = audit()
    after_brute = perf_counter()
    sheet = published_sheet()
    assert tuple(len(body) - 1 for body in sheet.values()) == LENGTHS[:9]
    panels = {}
    packet = Fraction(0)
    for name, row in sheet.items():
        counts = tuple(sorted(Counter(row[1:]).values()))
        no_double, occurrences = exact_counts(counts)
        expectation = Fraction(occurrences, no_double)
        total_permutations = factorial(len(row) - 1) // prod(factorial(count) for count in counts)
        panels[name] = dict(
            no_double_words=no_double, marked_occurrences=occurrences,
            label_multiplicities=sorted(Counter(counts).items()),
            shuffle_acceptance=as_numbers(Fraction(no_double, total_permutations)),
            expected_hits=as_numbers(expectation),
        )
        packet += expectation
    seconds = dict(tiny=after_brute - begin, exact=perf_counter() - after_brute)
    receipt = dict(
        brute_calibration=checked, panels=panels, packet_expected_hits=as_numbers(packet),
        any_hit_upper_bound_over_199=as_numbers(199 * packet), seconds=seconds,
    )
    record("opportunity.json", receipt)
    print(json.dumps(dict(brute=checked, packet_expected=float(packet),
                          hit_bound_199=float(199 * packet), seconds=seconds)))


if __name__ == "__main__":
    main()
