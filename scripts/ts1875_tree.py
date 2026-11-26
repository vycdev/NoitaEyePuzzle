"""Exact labelled opening-tree enumeration for natural Noita puzzle cribs."""

from bisect import bisect_left
from collections import defaultdict
from functools import lru_cache
from itertools import combinations, groupby
from math import prod


def forks(rows):
    result = []
    for a, b in combinations(range(len(rows)), 2):
        depth = next((p for p, (x, y) in enumerate(zip(rows[a], rows[b])) if x != y), None)
        if depth is None:
            raise ValueError("Every pair needs an observed differing symbol")
        result.append((a, b, depth))
    return tuple(result)


def tree(pairs, size):
    depths = {(a, b): d for a, b, d in pairs}

    def build(leaves):
        if len(leaves) == 1:
            return leaves[0]
        depth = min(depths[a, b] for a, b in combinations(leaves, 2))
        groups = []
        for leaf in leaves:
            for group in groups:
                if depths[group[0], leaf] > depth:
                    group.append(leaf)
                    break
            else:
                groups.append([leaf])
        assert all(depths[a, b] > depth for group in groups for a, b in combinations(group, 2))
        assert all(depths[a, b] == depth for g, h in combinations(groups, 2)
                   for a in g for b in h if a < b)
        assert all(depths[b, a] == depth for g, h in combinations(groups, 2)
                   for a in g for b in h if a > b)
        return depth, tuple(build(group) for group in groups)

    return build(tuple(range(size)))


def leaves(node):
    if isinstance(node, int):
        return [node]
    return [leaf for child in node[1] for leaf in leaves(child)]


def branches(node):
    if not isinstance(node, int):
        depth, children = node
        yield depth, [sorted(leaves(child)) for child in children]
        for child in children:
            yield from branches(child)


class Scanner:
    """Use ordered prefix spans and count child-to-letter injections exactly."""

    def __init__(self, rows):
        indexed = sorted((row, ordinal) for ordinal, row in enumerate(rows))
        self.words = [word for word, _ in indexed]
        self.ordinals = [ordinal for _, ordinal in indexed]
        self.span = lru_cache(maxsize=32768)(self._span)
        self.groups = lru_cache(maxsize=32768)(self._groups)
        self.count = lru_cache(maxsize=32768)(self._count)
        self.alternatives = lru_cache(maxsize=32768)(self._alternatives)

    def _span(self, prefix):
        return (bisect_left(self.words, prefix),
                bisect_left(self.words, prefix + chr(0x10ffff)))

    def _groups(self, prefix, depth):
        lo, hi = self.span(prefix)
        groups = defaultdict(list)
        for full_prefix, _ in groupby(
            (self.words[i][:depth + 1] for i in range(lo, hi)
             if len(self.words[i]) > depth)
        ):
            groups[full_prefix[:-1]].append(full_prefix)
        return tuple(tuple(children) for children in groups.values())

    def _options(self, prefix, depth, children):
        for group in self.groups(prefix, depth):
            if len(group) < len(children):
                continue
            options = [tuple(self.count(child, edge) for child in children) for edge in group]
            if all(any(col) for col in zip(*options, strict=True)):
                yield group, options

    def _count(self, node, prefix=""):
        if isinstance(node, int):
            lo, hi = self.span(prefix)
            return hi - lo
        depth, children = node
        total = 0
        full = (1 << len(children)) - 1
        for _, options in self._options(prefix, depth, children):
            counts = [1] + [0] * full
            for row in options:
                for mask in range(full - 1, -1, -1):
                    if counts[mask]:
                        for i, n in enumerate(row):
                            bit = 1 << i
                            if n and not mask & bit:
                                counts[mask | bit] += counts[mask] * n
            total += counts[full]
        return total

    def assignments(self, node, prefix=""):
        if isinstance(node, int):
            lo, hi = self.span(prefix)
            for i in range(lo, hi):
                yield ((node, self.ordinals[i]),)
            return
        depth, children = node
        for group, options in self._options(prefix, depth, children):
            def choose(j, used, current):
                if j == len(children):
                    yield current
                    return
                for k, edge in enumerate(group):
                    if not used & (1 << k) and options[k][j]:
                        for binding in self.assignments(children[j], edge):
                            yield from choose(j + 1, used | (1 << k), current + binding)
            yield from choose(0, 0, ())

    def rows(self, node):
        for binding in self.assignments(node):
            yield tuple(ordinal for _, ordinal in sorted(binding))

    def _alternatives(self, node, prefix):
        depth, children = node
        result = []
        for edges, counts in self._options(prefix, depth, children):
            def choose(child, used, selected, sizes):
                if child == len(children):
                    result.append((selected, sizes, prod(sizes)))
                    return
                for j, edge in enumerate(edges):
                    if not (used & (1 << j)) and counts[j][child]:
                        choose(child + 1, used | (1 << j), selected + (edge,),
                               sizes + (counts[j][child],))
            choose(0, 0, (), ())
        return tuple(result)

    def unrank(self, node, rank):
        """Read one assignment by the canonical child-edge/product rank."""
        if not 0 <= rank < self.count(node):
            raise IndexError(rank)
        binding = [None] * len(leaves(node))

        def visit(child, prefix, index):
            if isinstance(child, int):
                lo, _ = self.span(prefix)
                binding[child] = self.ordinals[lo + index]
                return
            for edges, sizes, count in self.alternatives(child, prefix):
                if index < count:
                    for i, (sub, edge) in enumerate(zip(child[1], edges, strict=True)):
                        digit, index = divmod(index, prod(sizes[i + 1:]))
                        visit(sub, edge, digit)
                    return
                index -= count
            raise AssertionError("Rank fell outside the subtree")

        visit(node, "", rank)
        return tuple(binding)

    def anchored(self, node, rows, anchors, constraints, allowed_misses):
        """Enumerate exact completions of fixed unit pairs with bounded score misses."""
        members = lru_cache(maxsize=None)(leaves)
        binding = dict(anchors)
        own_constraints = defaultdict(list)
        initial = [0] * len(allowed_misses)
        for family, a, b, matches in constraints:
            if a in anchors and b in anchors:
                initial[family] += not matches(anchors[a], anchors[b])
            elif a != b:
                own_constraints[a].append((family, b, matches, False))
                own_constraints[b].append((family, a, matches, True))
        if any(n > cap for n, cap in zip(initial, allowed_misses, strict=True)):
            return

        @lru_cache(maxsize=None)
        def fixed_text(child):
            return tuple(rows[anchors[i]] for i in members(child) if i in anchors)

        def visit(child, prefix, misses):
            fixed = fixed_text(child)
            if any(not row.startswith(prefix) for row in fixed):
                return
            if isinstance(child, int):
                if child in anchors:
                    yield misses
                    return
                lo, hi = self.span(prefix)
                for i in range(lo, hi):
                    ordinal = self.ordinals[i]
                    updated = list(misses)
                    for family, other, matches, reverse in own_constraints[child]:
                        if other in binding:
                            left, right = (binding[other], ordinal) if reverse else (ordinal, binding[other])
                            updated[family] += not matches(left, right)
                    if all(n <= cap for n, cap in zip(updated, allowed_misses, strict=True)):
                        binding[child] = ordinal
                        yield updated
                        del binding[child]
                return
            depth, children = child
            stem = fixed[0][:depth] if fixed else prefix
            if any(not word.startswith(stem) for word in fixed):
                return
            order = sorted(range(len(children)), key=lambda i: -len(fixed_text(children[i])))
            for group, options in self._options(stem, depth, children):
                def choose(j, used, partial_misses):
                    if j == len(order):
                        yield partial_misses
                        return
                    k = order[j]
                    for i, edge in enumerate(group):
                        if not used & (1 << i) and options[i][k]:
                            for updated in visit(children[k], edge, partial_misses):
                                yield from choose(j + 1, used | (1 << i), updated)
                yield from choose(0, 0, misses)

        for _ in visit(node, "", initial):
            yield tuple(binding[i] for i in range(len(binding)))


def postfork_ties(rows, pairs):
    return [(a, b, p) for a, b, d in pairs
            for p in range(d + 1, min(d + 9, len(rows[a]), len(rows[b])))
            if rows[a][p] == rows[b][p]]


def isomorphic(left, right):
    mapping, reverse = {}, {}
    for a, b in zip(left, right, strict=True):
        if mapping.setdefault(a, b) != b or reverse.setdefault(b, a) != a:
            return False
    return True


def glyph_windows(rows, pairs, catalog=None):
    """Verify the archived catalog or discover maximal 25–34-glyph plant windows."""
    if catalog is not None:
        return [window for window in catalog
                if isomorphic(rows[window[0]][window[1]:window[1] + window[4]],
                              rows[window[2]][window[3]:window[3] + window[4]])]
    result = []
    for a, b, depth in pairs:
        x, y = rows[a], rows[b]
        for p in range(depth + 1, len(x) - 24):
            for q in range(depth + 1, len(y) - 24):
                if p == q or not isomorphic(x[p:p + 25], y[q:q + 25]):
                    continue
                if p > depth + 1 and q > depth + 1 and isomorphic(x[p-1:p+25], y[q-1:q+25]):
                    continue
                width = 25
                limit = min(len(x) - p, len(y) - q)
                while width < limit and isomorphic(x[p:p + width+1], y[q:q + width+1]):
                    width += 1
                    if width > 34:
                        break
                if width <= 34:
                    result.append((a, p, b, q, width))
    return result


def trim(windows, edge=9):
    return [(a, p + edge, b, q + edge, n - 2 * edge) for a, p, b, q, n in windows]


def score(rows, windows, ties):
    window_hits, window_unknown = [], []
    for i, (a, p, b, q, width) in enumerate(windows):
        if p + width > len(rows[a]) or q + width > len(rows[b]):
            window_unknown.append(i)
        elif rows[a][p:p + width] == rows[b][q:q + width]:
            window_hits.append(i)
    tie_hits, tie_unknown = [], []
    for i, (a, b, p) in enumerate(ties):
        if p >= min(len(rows[a]), len(rows[b])):
            tie_unknown.append(i)
        elif rows[a][p] == rows[b][p]:
            tie_hits.append(i)
    return dict(w=len(window_hits), t=len(tie_hits), window_hits=window_hits,
                window_unknown=window_unknown, tie_hits=tie_hits, tie_unknown=tie_unknown)
