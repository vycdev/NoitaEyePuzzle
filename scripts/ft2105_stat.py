"""Exact outside-frame rank for the first twelve clocks of a Separator sheet."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb

from ft2105_model import N

HORIZON = 12
FRAME_COUNT = 9
READERS = 27


def path_banks(sites, readers):
    if 0 <= readers <= sites - readers + 1:
        return comb(sites - readers + 1, readers)
    return 0


def reader_probability(gap):
    """Chance a second site is a reader given a reader at cyclic site zero."""
    assert 2 <= gap <= N - 2
    left = max(0, gap - 3)
    right = max(0, N - gap - 3)
    return Fraction(sum(path_banks(left, k) * path_banks(right, READERS - 2 - k)
                        for k in range(READERS - 1)), path_banks(N - 3, READERS - 1))


WEIGHTS = {gap: round(100 * ((N - 1) * reader_probability(gap) / READERS - 1))
           for gap in range(2, HORIZON + 1)}


def subset_sums(weights, count):
    scores = [Counter() for _ in range(count + 1)]
    scores[0][0] = 1
    for index, score in enumerate(weights, 1):
        for k in range(min(index, count), 0, -1):
            for total, ways in scores[k - 1].items():
                scores[k][total + score] += ways
    return scores[count]


def frame_rank(rows, alphabet=range(N)):
    """Rank the frames under exchangeable external labels conditional on the suffix."""
    assert len(rows) == FRAME_COUNT
    assert len({row[1] for row in rows}) == 1
    assert min(map(len, rows)) > HORIZON
    frames = [row[0] for row in rows]
    forbidden = rows[0][1]
    assert len(set(frames)) == FRAME_COUNT and forbidden not in frames
    # Shared branch observations contribute only once per (clock, glyph).
    weights = Counter()
    for gap, weight in WEIGHTS.items():
        for glyph in {row[gap] for row in rows}:
            weights[glyph] += weight
    score = sum(weights[frame] for frame in frames)
    possible = [weights[glyph] for glyph in alphabet if glyph != forbidden]
    distribution = subset_sums(possible, FRAME_COUNT)
    subsets = sum(distribution.values())
    assert subsets == comb(len(possible), FRAME_COUNT)
    upper = sum(ways for value, ways in distribution.items() if value >= score)
    lower = sum(ways for value, ways in distribution.items() if value <= score)
    return {"score": score, "upper": upper, "lower": lower, "subsets": subsets,
            "outside_upper_tail": upper / subsets, "outside_lower_tail": lower / subsets,
            "call": "INSIDE" if upper * 10 <= subsets else "OUTSIDE"}


def check_dp():
    choices = [4, 4, -2, 7, -6, 0, 4, 4, -2, 7, -6, 0, 0]
    for count in range(1, 10):
        expected = Counter(map(sum, combinations(choices, count)))
        assert subset_sums(choices, count) == expected
    assert sum(reader_probability(gap) for gap in range(2, N - 1)) == READERS - 1
