"""Within-message collision counts for every geometric order and nonzero advance."""

from collections import defaultdict
from itertools import combinations, permutations

import numpy as np

N = 83
DEPTHS = (8, 12, 16, 24, 32)


def catalog(archived):
    orders = []
    for directions in permutations(range(5)):
        for positions in permutations(range(3)):
            def value(label):
                digits = tuple(map(int, np.base_repr(label, base=5).zfill(3)))
                return tuple(directions[digits[p]] for p in positions)

            orders.append(tuple(sorted(range(N), key=value)))
    assert len(set(orders)) == 720
    assert set(orders) == {tuple(row["order"]) for row in archived}
    menu = np.array([r["order"] for r in archived], dtype=np.int16)
    assert [r["id"] for r in archived] == list(range(720))
    inverse = np.argsort(menu, axis=1).astype(np.int16)
    assert np.array_equal(inverse, [r["q"] for r in archived])
    return menu, inverse


def opening_geometry(bodies):
    by_message = [list(body) for body in bodies]
    forks = [
        [i, j, next(t for t, (a, b) in enumerate(zip(by_message[i], by_message[j])) if a != b)]
        for i, j in combinations(range(len(bodies)), 2)
    ]
    tree = []
    for depth in sorted({depth for _, _, depth in forks}):
        parents = defaultdict(lambda: defaultdict(list))
        for i, body in enumerate(by_message):
            parents[tuple(body[:depth])][body[depth]].append(i)
        splits = [sorted(children.values()) for children in parents.values() if len(children) > 1]
        assert len(splits) == 1
        tree.append([depth, splits[0]])
    return forks, tree


def trie_pairs(forks, depth, omit=()):
    lcp = {(a, b): n for a, b, n in forks}
    # The first body containing the later trie node represents the whole pair.
    # An earlier node on its path can be shared with other branches.
    pairs = [(body, lo, hi) for body in range(9)
             for hi in range(max((lcp[i, body] for i in range(body)), default=0), depth)
             if hi not in omit for lo in range(hi) if lo not in omit]
    return np.array(pairs, dtype=np.intp).reshape(-1, 3).T


class CollisionScan:
    def __init__(self, inverse, forks):
        self.inverse = inverse.T.copy()
        self.forks = forks
        self.product = np.array([[pow(gap, -1, N) * d % N for d in range(2 * N - 1)]
                                 for gap in range(1, max(DEPTHS))], dtype=np.int32)
        self.order_offset = np.arange(len(inverse), dtype=np.int32) * N
        self.pairs = {(k, ()): trie_pairs(forks, k) for k in DEPTHS}

    def scan(self, bodies, depth, omit=()):
        glyphs = np.array([row[:depth] for row in bodies], dtype=np.int16)
        body, lo, hi = self.pairs.get((depth, omit), (None, None, None))
        if body is None:
            body, lo, hi = trie_pairs(self.forks, depth, omit)
        first, last = glyphs[body, lo], glyphs[body, hi]
        different = first != last
        delta = self.inverse[last[different]] - self.inverse[first[different]]
        delta %= N
        advances = self.product[(hi - lo)[different, None] - 1, delta]
        indices = advances + self.order_offset
        counts = np.bincount(indices.ravel(), minlength=len(self.order_offset) * N)
        return counts.reshape(-1, N)[:, 1:]

    def audit(self, bodies, depth, scores, omit=()):
        # Independently enumerate trie edges using the actual glyph prefixes,
        # and evaluate x at both endpoints for every one of the 59,040 settings.
        paths = set()
        for row in bodies:
            for hi in range(depth):
                if hi in omit:
                    continue
                for lo in range(hi):
                    if lo not in omit:
                        paths.add((lo, tuple(row[:hi+1])))
        assert len(paths) == trie_pairs(self.forks, depth, omit).shape[1]
        recount = np.zeros_like(scores)
        advance = np.arange(1, N)
        for lo, path in sorted(paths):
            hi = len(path) - 1
            first = (self.inverse[path[lo], :, None] - advance * lo) % N
            last = (self.inverse[path[hi], :, None] - advance * hi) % N
            recount += first == last
        assert np.array_equal(recount, scores)
        return int(scores.size)


def affine_aliases(inverse):
    """Group order ranks by affine transformations over the entire label set."""
    centered = (inverse - inverse[:, :1]) % N
    scalars = np.array([pow(int(val), -1, N) for val in centered[:, 1]])
    normalized = centered * scalars[:, None] % N
    groups = defaultdict(list)
    for index, row in enumerate(normalized):
        groups[tuple(row)].append(index)
    return list(groups.values())
