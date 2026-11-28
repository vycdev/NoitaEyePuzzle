"""Frozen rank-collision screen for value-ordered Separator practice decks."""

from itertools import combinations
from functools import cache
from pathlib import Path

import numpy as np

from sz1996_practice import geometry, read
from vd1852_stat import N, affine_aliases, catalog

ORDER_PATH = Path("results/glyph_orders_998_20261104/GEO_ORDERS998.json")
DEPTHS = (12, 24, 32, 48, 83)


@cache
def orders():
    archived = read(ORDER_PATH)["orders"]
    menu, inverse = catalog(archived)
    reversals = [None] * len(menu)
    for first, second in affine_aliases(inverse):
        assert np.array_equal(menu[first], menu[second, ::-1])
        reversals[first], reversals[second] = second, first
    assert len(set(reversals)) == 720 and None not in reversals
    return archived, menu, inverse, reversals


class Screen:
    def __init__(self):
        _, _, inverse, self.reversals = orders()
        self.inverse = inverse.T.copy()
        layout = geometry()
        self.masks = tuple(map(set, layout["masks"]))
        self.forks = {(a, b): t for a, b, t in layout["frame"]["opening_pairs"]}
        length = max(DEPTHS)
        pairs = {}
        for i, mask in enumerate(self.masks):
            available = [t for t in range(length) if t not in mask]
            for lo, hi in combinations(available, 2):
                leader = next((j for j in range(i) if hi < self.forks[j, i]), i)
                pairs.setdefault((hi, leader, lo), i)
        self.edges = np.array(
            [(i, lo, hi) for (hi, _, lo), i in sorted(pairs.items())], dtype=np.intp
        ).T
        self.exposures = {k: int(np.searchsorted(self.edges[2], k)) for k in DEPTHS}
        differences = np.arange(2 * N - 1, dtype=np.int32) - (N - 1)
        self.advances = np.array(
            [differences * pow(gap, -1, N) % N for gap in range(1, N)], dtype=np.int32
        )

    def score(self, bodies, depths):
        glyphs = np.array([row[:max(depths)] for row in bodies], dtype=np.int16)
        scores = np.zeros((720, N), dtype=np.int32)
        result = {}
        start = 0
        for k in sorted(depths):
            end = self.exposures[k]
            body, lo, hi = self.edges[:, start:end]
            first, last = glyphs[body, lo], glyphs[body, hi]
            different = first != last
            first, last = first[different], last[different]
            gap = (hi - lo)[different, None] - 1
            # A distinct-label pair votes for exactly one nonzero advance per order.
            # Blocks bound peak memory even at the longest depth.
            for left in range(0, 720, 48):
                block = slice(left, left + 48)
                delta = self.inverse[last, block] - self.inverse[first, block] + (N - 1)
                votes = self.advances[gap, delta] + np.arange(48, dtype=np.int32) * N
                hist = np.bincount(votes.ravel(), minlength=48 * N).reshape(48, N)
                scores[block] += hist
            cut = scores[:, 1:].copy()
            assert np.array_equal(cut, cut[self.reversals, ::-1])
            result[k] = cut
            start = end
        return result

    def audit(self, bodies, k, scores):
        """Directly compare site values along the observed trie for every hypothesis."""
        edges = set()
        for body, mask in zip(bodies, self.masks, strict=True):
            for hi in range(k):
                if hi not in mask:
                    path = tuple(body[:hi + 1])
                    edges.update((lo, path) for lo in range(hi) if lo not in mask)
        assert len(edges) == self.exposures[k]
        recount = np.zeros_like(scores)
        m = np.arange(1, N)
        for lo, path in edges:
            first = (self.inverse[path[lo], :, None] - m * lo) % N
            last = (self.inverse[path[-1], :, None] - m * (len(path) - 1)) % N
            recount += first == last
        assert np.array_equal(recount, scores)
        return int(scores.size)


def leaders(scores, count=5):
    archived, *_ = orders()
    flat = scores.ravel()
    best = np.argsort(-flat, kind="stable")[:count]
    return [dict(order=int(index // (N - 1)), advance=int(index % (N - 1) + 1),
                 score=int(flat[index]), convention=archived[index // (N - 1)]["convention"])
            for index in best]


def tail_counts(score, reference):
    return 1 + sum(value >= score for value in reference), 1 + len(reference)


def cutoff(reference):
    return next(value for value in range(max(reference) + 2)
                if (counts := tail_counts(value, reference))[0] * 100 <= counts[1])


def grade(scores, order, advance, threshold):
    maximum = int(scores.max())
    out = dict(maximum=maximum, max_ties=int((scores == maximum).sum()), flag=maximum >= threshold)
    if order is not None:
        planted = int(scores[order, advance - 1])
        out.update(planted_score=planted, planted_rank=1 + int((scores > planted).sum()),
                   detected=out["flag"] and planted == maximum)
    return out
