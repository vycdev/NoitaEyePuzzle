"""Measure nine-unit opening trees and count the deep-prefix tail exactly."""

from collections import Counter, defaultdict
from itertools import combinations
from math import comb

DEPTH_CAP = 30
THRESHOLDS = (1, 2, 5, 10, 20)
PAIRS = tuple(combinations(range(9), 2))
FEATURES = tuple(f"pairs_ge_{d}" for d in THRESHOLDS) + (
    "largest_first_letter_group", "max_depth", "second_depth",
)
TAIL_KEYS = ("first", "first_two", "deep20", "deep24", "first_and_deep20",
             "first_and_deep24", "first_two_and_deep24")


def prefix_depth(left, right):
    for depth, (a, b) in enumerate(zip(left[:DEPTH_CAP], right[:DEPTH_CAP])):
        if a != b:
            return depth
    return min(len(left), len(right), DEPTH_CAP)


def depths(units):
    assert len(units) == 9 and min(map(len, units)) >= DEPTH_CAP
    return tuple(prefix_depth(units[a], units[b]) for a, b in PAIRS)


def features(pair_depths):
    assert len(pair_depths) == len(PAIRS)
    counts = [sum(depth >= cut for depth in pair_depths) for cut in THRESHOLDS]
    first_degree = [1] * 9
    for (a, b), depth in zip(PAIRS, pair_depths):
        if depth >= 1:
            first_degree[a] += 1
            first_degree[b] += 1
    largest, second = sorted(pair_depths, reverse=True)[:2]
    return (*counts, max(first_degree), largest, second)


def tail_flags(row):
    first = row[5] == 9
    first_two = row[1] == 36
    deep20, deep24 = row[6] >= 20, row[6] >= 24
    return (first, first_two, deep20, deep24, first and deep20,
            first and deep24, first_two and deep24)


def count_without_duplicate(multiplicities):
    """Choose nine units, taking at most one unit per prefix bucket."""
    ways = [1] + [0] * 9
    for populated, count in enumerate(multiplicities, 1):
        for size in range(min(9, populated), 0, -1):
            ways[size] += ways[size - 1] * count
    return ways[9]


def count_deep(units, prefix_length):
    buckets = Counter(unit[:prefix_length] for unit in units)
    return comb(len(units), 9) - count_without_duplicate(buckets.values())


def exact_tail(units):
    """Return the denominator and event numerators for a uniform nine-subset."""
    by_first = defaultdict(list)
    by_two = defaultdict(list)
    for unit in units:
        by_first[unit[:1]].append(unit)
        by_two[unit[:2]].append(unit)
    first = sum(comb(len(group), 9) for group in by_first.values())
    first_two = sum(comb(len(group), 9) for group in by_two.values())
    first_deep20 = sum(count_deep(group, 20) for group in by_first.values() if len(group) >= 9)
    first_deep24 = sum(count_deep(group, 24) for group in by_first.values() if len(group) >= 9)
    two_deep24 = sum(count_deep(group, 24) for group in by_two.values() if len(group) >= 9)
    return comb(len(units), 9), (
        first, first_two, count_deep(units, 20), count_deep(units, 24),
        first_deep20, first_deep24, two_deep24,
    )


def controls():
    # Nine distinct initials, then a small common-root tree with two nested forks.
    distinct = [letter * 35 for letter in "abcdefghi"]
    clustered = ["aaaa" + letter * 31 for letter in "bcd"]
    clustered += ["aa" + letter * 33 for letter in "efg"]
    clustered += [letter * 35 for letter in "hij"]
    deep_root = ["aa" + letter * 33 for letter in "bcdefg"]
    deep_root += ["aa" + "x" * 22 + letter * 11 for letter in "hij"]
    equal = ["s" * 35] * 9
    hand = (
        (distinct, (0, 0, 0, 0, 0, 1, 0, 0)),
        (clustered, (15, 15, 0, 0, 0, 6, 4, 4)),
        (deep_root, (36, 36, 3, 3, 3, 9, 24, 24)),
        (equal, (36, 36, 36, 36, 36, 9, 30, 30)),
    )
    for units, expected in hand:
        assert features(depths(units)) == expected
        assert features(depths(units[::-1])) == expected
    cases = [units + ["aabb" + "a" * 31, "g" * 35] for units, _ in hand]
    cases += [["a" + chr(98 + i) * 34 for i in range(11)], deep_root + ["z" * 35]]
    tested = 0
    for units in cases:
        total, expected = exact_tail(units)
        enumeration = Counter()
        for subset in combinations(units, 9):
            enumeration.update(key for key, hit in zip(TAIL_KEYS, tail_flags(features(depths(subset))))
                               if hit)
            tested += 1
        assert total == comb(len(units), 9)
        assert expected == tuple(enumeration[key] for key in TAIL_KEYS)
    return dict(hand_trees=len(hand), reversed_trees=len(hand), exact_windows=len(cases),
                enumerated_nine_sets=tested)
