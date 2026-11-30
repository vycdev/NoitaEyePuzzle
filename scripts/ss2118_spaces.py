"""Enumerate legal space positions before building any card transport."""

from functools import lru_cache
from itertools import combinations, pairwise
from math import prod

from sc2112_model import OnlineFormula, new_solver

# Relative weights for lengths 1 through 12. A depth-first walk first takes
# the more likely of ending the word here and extending it. Ties extend.
WORD_WEIGHTS = (6, 12, 19, 19, 15, 11, 7, 5, 3, 2, 1, 1)


def tree_children(tree):
    children = {-1: []}
    for node, parent in enumerate(tree.parents):
        children[node] = []
        children[parent].append(node)
    return children


def placement_count(tree, word_class):
    """Exact word-and-fork count, independent of the glyphs or deck."""
    maximum, minimum = word_class
    children = tree_children(tree)
    ends = {path[-1] for path in tree.paths}

    @lru_cache(None)
    def below(node, run, spaces, put_space):
        if put_space:
            if not run:
                return 0
            run, spaces = 0, min(minimum, spaces + 1)
        else:
            if run == maximum:
                return 0
            run += 1
        if node in ends and spaces < minimum:
            return 0
        return group(node, run, spaces)

    def group(parent, run, spaces):
        nodes = children[parent]
        letters = [below(i, run, spaces, False) for i in nodes]
        # A shared parent deck emits a unique glyph at the space site, so
        # among different children only one may be a space.
        return prod(letters) + sum(below(i, run, spaces, True) *
                                  prod(letters[:j] + letters[j+1:])
                                  for j, i in enumerate(nodes))

    return group(-1, 0, 0)


def separate_paths(tree, i, j):
    left, right = tree.ancestry[i], tree.ancestry[j]
    prefix = 0
    for a, b in zip(left, right):
        if a != b:
            break
        prefix += 1
    return (*left[prefix:], *right[prefix:])


class SpaceWalk:
    """Boolean projection of physically necessary flags and ordered DFS."""

    def __init__(self, tree, glyphs, word_class, check, sat, stats):
        self.tree = tree
        self.check = check
        self.sat = sat
        self.stats = stats
        self.maximum, self.minimum = word_class
        self.flags = flags = OnlineFormula(sat, check)
        self.cells = z = flags.row(len(tree.parents))
        children = tree_children(tree)
        self.order = []

        def order(parent):
            for node in children[parent]:
                self.order.append(node)
                order(node)

        order(-1)
        for path in tree.paths:
            row = [z[i] for i in path]
            flags.add([-row[0]])
            for a, b in pairwise(row):
                flags.add([-a, -b])
            for t in range(len(row) - self.maximum):
                flags.add(row[t:t + self.maximum + 1])
            if self.minimum > len(row):
                flags.add([])
            elif self.minimum:
                flags.count([-v for v in row], len(row) - self.minimum)
        for i, prior in enumerate(tree.siblings):
            for j in prior:
                flags.add([-z[i], -z[j]])
        for i, j in combinations(range(len(z)), 2):
            same_glyph = glyphs[i] == glyphs[j]
            distance = abs(tree.depths[i] - tree.depths[j])
            if not same_glyph and distance:
                continue
            gates = [z[k] for k in separate_paths(tree, i, j)]
            if same_glyph and distance == 1:
                # With no intervening move, the same card would be read at
                # adjacent reader sites, which the bank forbids.
                flags.add(gates)
            if same_glyph != (distance == 0):
                flags.add([-z[i], -z[j], *gates])
            if same_glyph and distance == 0:
                # A clean return at the same clock forces the same reader.
                flags.add([-z[i], z[j], *gates])
                flags.add([z[i], -z[j], *gates])
        check()

    def placements(self, forced=None):
        stats = self.stats
        z = self.cells
        selected = [False] * len(z)
        runs = {-1: 0}
        local = []
        weights = WORD_WEIGHTS[:self.maximum]

        def walk(depth, implied):
            if depth == len(z):
                # Confirm that the auxiliary cardinality variables can also
                # be completed under this fully fixed Boolean placement.
                self.check()
                if self.sat.solve(assumptions=local):
                    stats["offered"] += 1
                    yield tuple(selected)
                else:
                    stats["prefix_contradictions"] += 1
                return
            self.check()
            i = self.order[depth]
            run = runs[self.tree.parents[i]]
            prefer_space = 0 < run <= len(weights) and weights[run - 1] > sum(weights[run:])
            for put_space in (prefer_space, not prefer_space):
                lit = z[i] if put_space else -z[i]
                stats["prefixes"] += 1
                if -lit in implied:
                    stats["prefix_contradictions"] += 1
                    continue
                selected[i] = put_space
                runs[i] = 0 if put_space else run + 1
                local.append(lit)
                if lit in implied:
                    yield from walk(depth + 1, implied)
                else:
                    legal, new = self.sat.propagate(assumptions=local)
                    if legal:
                        yield from walk(depth + 1, implied | set(new))
                    else:
                        stats["prefix_contradictions"] += 1
                local.pop()

        if forced:
            local.extend(z[i] if val else -z[i] for i, val in sorted(forced.items()))
        legal, implied = self.sat.propagate(assumptions=local)
        if legal:
            yield from walk(0, set(local) | set(implied))
        else:
            stats["prefix_contradictions"] += 1


def new_walk(tree, glyphs, word_class, check, stats):
    """The caller owns and closes the returned solver."""
    sat = new_solver()
    try:
        return sat, SpaceWalk(tree, glyphs, word_class, check, sat, stats)
    except BaseException:
        sat.delete()
        raise
