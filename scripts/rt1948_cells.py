"""Classify aligned glyph returns for the Noita Eye Messages puzzle."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, groupby
from math import sqrt
from operator import ge, le

from cz1759_model import signature_hits


FIELDS = ("left_equal", "right_equal", "gap", "distance", "window",
          "prior_equal", "return_length")
OPS = {">=": ge, "<=": le}
MENU = (
    ("return_length", ">=", (2, 3, 5, 8)),
    ("left_equal", ">=", (1, 2, 4)),
    ("right_equal", ">=", (1, 2, 4)),
    ("gap", "<=", (1, 3, 8)),
    ("gap", ">=", (2, 4, 9)),
    ("distance", "<=", (8, 24, 48)),
    ("distance", ">=", (9, 25, 49)),
    ("window", ">=", (1,)),
    ("window", "<=", (0,)),
    ("prior_equal", ">=", (3, 5)),
)
CONDITIONS = tuple((field, op, value)
                   for field, op, values in MENU for value in values)
# Return length is equivalent to left + right + 1. Keep it available as
# a single condition, and avoid pairing it with either of its components.
RULES = ((), *((c,) for c in CONDITIONS), *(
    (a, b) for a, b in combinations(CONDITIONS, 2)
    if a[0] != b[0] and not ("return_length" in (a[0], b[0]) and
                             {a[0], b[0]} & {"left_equal", "right_equal"})))
BINS = ((0, 1, 3), (0, 1, 3), (1, 3, 8), (8, 24, 48), (0,), (0, 2, 4),
        (1, 2, 4, 7))


@dataclass(frozen=True)
class Cell:
    pair: tuple[int, int]
    clock: int
    context: tuple[int, ...]


def matches(context, rule):
    return all(OPS[op](context[FIELDS.index(field)], value)
               for field, op, value in rule)


def banded(context):
    return tuple(sum(value > boundary for boundary in boundaries)
                 for value, boundaries in zip(context, BINS, strict=True))


def window_clocks(bodies):
    clocks = defaultdict(set)
    for i, a, j, b, width in signature_hits(bodies):
        # Both endpoints must lie inside the two trimmed arms of the same hit.
        # Their aligned clock need not be the hit's shifted correspondence.
        clocks[i, j].update(range(max(a, b) + 4, min(a, b) + width - 4))
    return clocks


def cells(bodies, pairs, windows):
    """List each equal cell after the fork with a preceding difference run."""
    for i, j, fork in pairs:
        a, b = bodies[i], bodies[j]
        stop = min(len(a), len(b))
        assert fork == stop or a[fork] != b[fork]
        start, gap, prior_equal = fork, 0, fork
        in_window = windows.get((i, j), ())
        for equal, group in groupby(a[t] == b[t] for t in range(fork, stop)):
            length = sum(1 for _ in group)
            if equal:
                assert gap
                for left in range(length):
                    t = start + left
                    yield Cell((i, j), t, (left, length - 1 - left, gap, t - fork,
                                          int(t in in_window), prior_equal, length))
                prior_equal = length
            else:
                gap = length
            start += length


def lower_wilson(true, count):
    if not count:
        return None
    p = true / count
    z = 1.959963984540054
    z2 = z * z
    return (p + z2 / (2 * count) - z * sqrt((p * (1 - p) + z2 / (4 * count)) / count)
            ) / (1 + z2 / count)


def tests():
    # Independent per-cell backwards/forwards scan of every short mask
    # including a shared prefix, lone returns and right-edge runs.
    examples, comparisons = 0, 0
    for fork in (0, 2):
        for mask in range(256):
            a = [0] * (fork + 9)
            b = [0] * fork + [1] + [(mask >> k) & 1 for k in range(8)]
            window = {t for t in range(len(b)) if t % 2 == 0}
            actual = {cell.clock: cell.context
                      for cell in cells([a, b], [(0, 1, fork)], {(0, 1): window})}
            expected = {}
            for t in range(fork + 1, len(b)):
                if b[t]:
                    continue
                before = [k for k in range(t) if b[k]]
                previous_diff = before[-1]
                next_diff = next((k for k in range(t + 1, len(b)) if b[k]), len(b))
                previous_match = next((k for k in range(previous_diff - 1, -1, -1)
                                       if not b[k]), -1)
                earlier_diff = next((k for k in range(previous_match - 1, -1, -1)
                                     if b[k]), -1)
                expected[t] = (t - previous_diff - 1, next_diff - t - 1,
                               previous_diff - previous_match, t - fork, int(t in window),
                               previous_match - earlier_diff, next_diff - previous_diff - 1)
            assert actual == expected, (fork, mask, actual, expected)
            examples += 1
            comparisons += len(actual)
    assert len(set(RULES)) == len(RULES)
    assert lower_wilson(0, 0) is None and lower_wilson(123, 123) < .97 < lower_wilson(125, 125)
    return dict(aligned_mask_examples=examples, equal_cells_compared=comparisons,
                rules=len(RULES))
