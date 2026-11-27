"""Detect image survival across trimmed Noita puzzle windows from glyphs alone."""

from collections import defaultdict
from dataclasses import dataclass

from cz1759_model import signature_hits

MINIMUM = 24
TRIM = 4
MAX_OFFSET = 6
VERSION = "pe1952-v1"


def partial_map(left, right):
    """Return the bijection on the observed glyphs, or None on a conflict."""
    forward, reverse = {}, {}
    for a, b in zip(left, right, strict=True):
        if forward.setdefault(a, b) != b or reverse.setdefault(b, a) != a:
            return None
    return forward


@dataclass(frozen=True)
class Link:
    pair: tuple[int, int]
    offset: int
    before: tuple[int, int]
    after: tuple[int, int]
    raw_gap: int
    shared: tuple[int, ...]
    survivors: tuple[int, ...]

    @property
    def gap(self):
        return self.after[0] - self.before[1]


def detect(bodies, only_pairs=None):
    """Use the step 1933 anchors, then compare their trimmed maps."""
    windows = [row for row in signature_hits(bodies) if abs(row[3] - row[1]) <= MAX_OFFSET]
    if only_pairs is not None:
        windows = [row for row in windows if (row[0], row[2]) in only_pairs]
    by_alignment = defaultdict(list)
    for i, start, j, other, width in windows:
        assert width >= MINIMUM
        by_alignment[i, j, other - start].append((start + TRIM, start + width - TRIM))

    links = []
    for (i, j, offset), segments in sorted(by_alignment.items()):
        left, right = bodies[i], bodies[j]
        segments.sort()
        charts = [partial_map(left[a:b], right[a + offset:b + offset]) for a, b in segments]
        assert all(chart is not None for chart in charts)
        for before, after, old, new in zip(segments[:-1], segments[1:], charts[:-1],
                                            charts[1:], strict=True):
            raw_gap = after[0] - before[1] - 2 * TRIM
            if raw_gap <= 0:
                continue
            start, stop = before[0], after[1]
            if partial_map(left[start:stop], right[start + offset:stop + offset]) is not None:
                continue
            shared = tuple(sorted(old.keys() & new.keys()))
            survivors = tuple(g for g in shared if old[g] == new[g])
            links.append(Link((i, j), offset, before, after, raw_gap, shared, survivors))
    return windows, links


def toys():
    assert partial_map([1, 1], [2, 3]) is None
    assert partial_map([1, 2], [3, 3]) is None
    assert partial_map([1, 2, 1], [3, 4, 3]) == {1: 3, 2: 4}
    before = [0, 1, 2, 0, 3, 4, 2, 5, 6, 1, 3, 5] * 2
    after = [0, 2, 1, 2, 3, 6, 3, 4, 1, 5, 4, 0] * 2
    chart = [10, 11, 12, 13, 14, 15, 16]
    changed = [10, 12, 11, 13, 15, 14, 16]
    left = before + [0, 0] + after
    right = [82] + [chart[g] for g in before] + [20, 21] + [changed[g] for g in after]
    windows, links = detect([left, right])
    expected = Link((0, 1), 1, (4, 20), (30, 46), 2, tuple(range(7)), (0, 3, 6))
    assert expected in links, (expected, windows, links)
    swapped = Link((0, 1), -1, (5, 21), (31, 47), 2,
                   tuple(range(10, 17)), (10, 13, 16))
    assert swapped in detect([right, left])[1]
    assert not detect([before, [chart[g] for g in before]])[1]
    assert not detect([left, [82] * 7 + right[1:]])[1]
    assert not detect([before + after, right[1:25] + right[27:]])[1]
    one_chart = [chart[g] for g in left]
    assert not detect([left, one_chart])[1]
    return dict(positive_gap=expected.gap, signed_raw_gap=expected.raw_gap,
                shared=len(expected.shared), survivors=list(expected.survivors),
                controls=["forward and reverse collisions", "positive and negative offset",
                          "one flank", "out-of-range offset", "compatible bridge",
                          "raw anchors with no intervening clock"])
