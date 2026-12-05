"""Verify W332 slope domains, contradictions and completed affine maps."""

import itertools
import time
from collections import defaultdict


def used_labels(maps):
    return sorted({label for arrows in maps.values() for pair in arrows.items() for label in pair})


class Equations:
    """Reduce linear expressions written with a constant last, equated to zero."""

    def __init__(self, prime, width):
        self.p = prime
        self.pivots = [None] * width
        self.consistent = True

    def reduce(self, expression):
        p = self.p
        row = tuple(value % p for value in expression)
        for col, pivot in enumerate(self.pivots):
            if pivot is not None and row[col]:
                factor = row[col]
                row = (*row[:col], *((a - factor * b) % p for a, b in zip(row[col:], pivot[col:])))
        return row

    def add(self, expression):
        row = self.reduce(expression)
        for col, value in enumerate(row[:-1]):
            if value:
                inverse = pow(value, -1, self.p)
                self.pivots[col] = tuple(value * inverse % self.p for value in row)
                return
        if row[-1]:
            self.consistent = False

    def copy(self):
        out = Equations(self.p, len(self.pivots))
        out.pivots = self.pivots.copy()
        out.consistent = self.consistent
        return out

    def solutions(self):
        if not self.consistent:
            return iter(())
        p = self.p
        width = len(self.pivots)

        def finish(col, suffix):
            if col < 0:
                yield suffix
                return
            row = self.pivots[col]
            if row is None:
                for value in range(p):
                    yield from finish(col - 1, (value, *suffix))
            else:
                value = (-row[-1] - sum(a * b for a, b in zip(row[col + 1:-1], suffix))) % p
                yield from finish(col - 1, (value, *suffix))

        return finish(width - 1, ())


def unordered_slope_domain(maps, primitive, deadline):
    """Rebuild the pair graph on sorted endpoints with an orientation sign."""
    p = 83
    width = len(maps)
    graph = defaultdict(list)
    for column, arrows in enumerate(maps.values()):
        for (x, y), (a, b) in itertools.combinations(sorted(arrows.items()), 2):
            target = (min(y, b), max(y, b))
            flip = int(y > b)
            graph[x, a].append((target, column, 1, flip))
            graph[target].append(((x, a), column, -1, -flip))
    systems = [Equations(mod, width) for mod in (2, 41)]
    seen = {}
    for root in sorted(graph, reverse=True):
        if root in seen:
            continue
        if time.process_time() >= deadline:
            raise TimeoutError
        seen[root] = (0,) * (width + 1)
        pending = [root]
        while pending:
            source = pending.pop()
            for target, column, sign, flip in graph[source]:
                potential = list(seen[source])
                potential[column] += sign
                potential[-1] += flip * 41
                if target not in seen:
                    seen[target] = tuple(potential)
                    pending.append(target)
                else:
                    relation = tuple(a - b for a, b in zip(potential, seen[target]))
                    if any(relation):
                        for system in systems:
                            system.add(relation)
    mod2, mod41 = (list(system.solutions()) for system in systems)
    values = [pow(primitive, index, p) for index in range(p - 1)]
    return sorted(tuple(values[b if b % 2 == a else b + 41] for a, b in zip(left, right))
                  for left in mod2 for right in mod41)


def replay_paths(p, maps, records):
    """Replay selected ordered-pair loops and derive their exponent equations."""
    ids = list(maps)
    signed = {2 * g: arrows for g, arrows in maps.items()}
    signed.update({2 * g + 1: {y: x for x, y in arrows.items()} for g, arrows in maps.items()})
    for record in records:
        start = tuple(record["root"])
        x, y = start
        assert 0 <= x < p and 0 <= y < p and x != y
        checked = dict.fromkeys(ids, 0)
        reversals = 0
        for token in record["word"]:
            direction = 1 if token % 2 == 0 else -1
            if token in (36, 37):
                x, y = y, x
                reversals += direction
            else:
                arrows = signed[token]
                x, y = arrows[x], arrows[y]
                checked[token // 2] += direction
        assert (x, y) == start
        coefficients = (*checked.values(), reversals)
        assert list(coefficients) == list(record["vector"])
        yield (*coefficients[:-1], 41 * reversals)


def verify_witness(p, maps, witness):
    """Evaluate every field point forward and backward in the proposed charts."""
    coordinate = witness["coordinates"]
    assert sorted(coordinate) == list(range(p))
    inverse = {x: label for label, x in enumerate(coordinate)}
    for value, label in enumerate(used_labels(maps)[:2]):
        assert coordinate[label] == value
    assert len(witness["slopes"]) == len(witness["intercepts"]) == len(maps)
    completed = {}
    for (generator, arrows), slope, intercept in zip(
        maps.items(), witness["slopes"], witness["intercepts"],
    ):
        assert 1 <= slope < p and 0 <= intercept < p
        forward = [inverse[(slope * coordinate[x] + intercept) % p] for x in range(p)]
        backward = [inverse[(coordinate[y] - intercept) * pow(slope, -1, p) % p] for y in range(p)]
        assert sorted(forward) == sorted(backward) == list(range(p))
        assert all(backward[y] == x for x, y in enumerate(forward))
        assert all(forward[x] == y and backward[y] == x for x, y in arrows.items())
        completed[str(generator)] = forward
    return completed


class ArrowForest:
    """Parameterize the original arrow equations by component roots and intercepts."""

    def __init__(self, p, maps):
        self.p = p
        self.labels = used_labels(maps)
        self.ng = len(maps)
        edges = [(x, y, g) for g, arrows in enumerate(maps.values()) for x, y in arrows.items()]
        neighbors = defaultdict(list)
        for index, (x, y, g) in enumerate(edges):
            neighbors[x].append((y, g, True, index))
            neighbors[y].append((x, g, False, index))
        seen = set()
        used_edges = set()
        self.roots = []
        self.tree = []
        for root in reversed(self.labels):
            if root in seen:
                continue
            self.roots.append(root)
            seen.add(root)
            pending = [root]
            while pending:
                source = pending.pop()
                for target, g, forward, index in reversed(neighbors[source]):
                    if target in seen:
                        continue
                    seen.add(target)
                    self.tree.append((source, target, g, forward))
                    used_edges.add(index)
                    pending.append(target)
        self.closures = [edge for i, edge in enumerate(edges) if i not in used_edges]
        self.width = self.ng + len(self.roots)
        self.empty_generators = sum(not arrows for arrows in maps.values())

    def system(self, slopes, anchors=True):
        p = self.p
        inverses = [pow(a, -1, p) for a in slopes]
        chart = {}
        for g, label in enumerate(self.roots, self.ng):
            row = [0] * (self.width + 1)
            row[g] = 1
            chart[label] = tuple(row)
        for source, target, generator, forward in self.tree:
            scale = slopes[generator] if forward else inverses[generator]
            row = [(scale * value) % p for value in chart[source]]
            row[generator] = (row[generator] + (1 if forward else -scale)) % p
            chart[target] = tuple(row)
        system = Equations(p, self.width)
        for x, y, g in self.closures:
            row = [b - slopes[g] * a for a, b in zip(chart[x], chart[y])]
            row[g] -= 1
            system.add(row)
            if not system.consistent:
                return system, chart
        if anchors:
            for expected, label in enumerate(self.labels[:2]):
                system.add(equals(chart[label], expected))
        return system, chart

    def check_rejection(self, slopes, entry, deadline):
        system, chart = self.system(slopes)
        kind, dimension, *proof = entry
        if kind == "I":
            assert not system.consistent
            return
        assert system.consistent
        assert self.width - sum(row is not None for row in system.pivots) - self.empty_generators == dimension
        if kind == "C":
            x, y = proof[0]
            assert x != y and not any(system.reduce(difference(chart[x], chart[y])))
        else:
            assert kind == "E"
            self.check_tree(system, chart, proof[0], set(), deadline)

    def check_tree(self, system, chart, tree, previous, deadline):
        if time.process_time() >= deadline:
            raise TimeoutError
        label, children = tree
        if isinstance(children, int):
            assert label != children
            assert not any(system.reduce(difference(chart[label], chart[children])))
            return

        assert label not in previous and label in chart
        claimed = dict(children)
        assert len(claimed) == len(children)
        assert all(isinstance(value, int) and 0 <= value < self.p for value in claimed)
        forms = [system.reduce(chart[x]) for x in self.labels]
        equalities = {normal(self.p, difference(x, y)) for x, y in itertools.combinations(forms, 2)}
        for value in range(self.p):
            condition = equals(chart[label], value)
            residue = system.reduce(condition)
            if value not in claimed:
                assert (not any(residue[:-1]) and residue[-1]) or (
                    () in equalities or normal(self.p, residue) in equalities
                )
                continue
            subspace = system.copy()
            subspace.add(condition)
            assert subspace.consistent
            self.check_tree(subspace, chart, claimed[value], previous | {label}, deadline)


def equals(expression, value):
    return (*expression[:-1], expression[-1] - value)


def difference(first, second):
    return tuple(a - b for a, b in zip(first, second))


def normal(p, expression):
    first = next((value % p for value in expression if value % p), 0)
    if not first:
        return ()
    inverse = pow(first, -1, p)
    return tuple(value * inverse % p for value in expression)
