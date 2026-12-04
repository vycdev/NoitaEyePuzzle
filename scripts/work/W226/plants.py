"""Supplied-chart insertions and substitutions on the published tree shape."""

from itertools import combinations, product
import random

from protocol import CLASSES, FLANK, GREETING, LENGTHS, LETTERS, TERMS, depths, published_tree


TARGET_PAIRS = ((4, 6), (7, 8), (0, 1))


class Relations:
    """Equality classes and disequalities on body cells and supplied letters."""

    def __init__(self, lengths):
        self.cells = []
        size = 0
        for length in lengths:
            self.cells.append(tuple(range(size, size + length)))
            size += length
        self.names = dict(zip(LETTERS, range(size, size + len(LETTERS))))
        self.parent = list(range(size + len(LETTERS)))
        self.different = []

    def find(self, cell):
        while cell != self.parent[cell]:
            self.parent[cell] = self.parent[self.parent[cell]]
            cell = self.parent[cell]
        return cell

    def same(self, a, b):
        self.parent[self.find(a)] = self.find(b)

    def inequalities(self):
        edges = {self.find(i): set() for i in range(len(self.parent))}
        for a, b in self.different:
            x, y = self.find(a), self.find(b)
            edges[x].add(y)
            edges[y].add(x)
        return edges

    def spell(self, row, start, word):
        for cell, letter in zip(self.cells[row][start:start + len(word)], word):
            self.same(cell, self.names[letter])


def relations(forks, plans, kind, lengths=LENGTHS):
    model = Relations(lengths)
    for (a, b), d in published_tree(forks).items():
        left, right = model.cells[a], model.cells[b]
        for x, y in zip(left[:d], right[:d]):
            model.same(x, y)
        model.different.append((left[d], right[d]))
    for row in model.cells:
        model.different.extend(zip(row, row[1:]))
    model.different.extend(combinations(model.names.values(), 2))
    for long, short, d, term in plans:
        k = len(term)
        a, b = model.cells[long], model.cells[short]
        model.spell(long, d - FLANK, GREETING + term)
        if kind == "insertion":
            short_start = d
        else:
            short_start = d + k
            model.different.append((a[d + k], b[d]))
        for i in range(FLANK):
            model.same(a[d + k + i], b[short_start + i])
    return model


def realize(model, chart, seed):
    edges = model.inequalities()
    if any(root in neighbors for root, neighbors in edges.items()):
        return None
    colors = {model.find(model.cells[0][0]): 66}
    for letter, cell in model.names.items():
        root = model.find(cell)
        if root in colors and colors[root] != chart[letter]:
            return None
        colors[root] = chart[letter]
    if any(colors.get(neighbor) == label for root, label in colors.items() for neighbor in edges[root]):
        return None
    assert max(map(len, edges.values())) < CLASSES
    rng = random.Random(seed)
    for root, neighbors in edges.items():
        if root not in colors:
            unavailable = {colors[n] for n in neighbors if n in colors}
            colors[root] = rng.choice([glyph for glyph in range(CLASSES) if glyph not in unavailable])
    return tuple(tuple(colors[model.find(cell)] for cell in row) for row in model.cells)


def paired(forks, case):
    seed = f"W226|plant|{case}"
    rng = random.Random(seed)
    chart = dict(zip(LETTERS, rng.sample([g for g in range(CLASSES) if g != 66], len(LETTERS))))
    indices = tuple(combinations(range(len(forks)), 2))[case // 8]
    terms = tuple(combinations(TERMS, 2))[case % 3]
    if (case // 3) % 2:
        terms = terms[::-1]
    orientations = list(product(range(2), repeat=2))
    rng.shuffle(orientations)
    for rejected, directions in enumerate(orientations):
        plans = tuple(
            (TARGET_PAIRS[i][direction], TARGET_PAIRS[i][1 - direction], forks[i], term)
            for i, direction, term in zip(indices, directions, terms)
        )
        insertion, substitution = (
            realize(relations(forks, plans, kind), chart, f"{seed}|background")
            for kind in ("insertion", "substitution")
        )
        if insertion is not None and substitution is not None:
            return plans, chart, insertion, substitution, rejected
    raise AssertionError((forks, case, terms))


def verify(packet, chart, plans, forks, kind):
    assert tuple(map(len, packet)) == LENGTHS
    assert depths(packet) == published_tree(forks)
    assert all(x != y for row in packet for x, y in zip(row, row[1:]))
    assert len(set(chart.values())) == len(chart)
    for long, short, d, term in plans:
        a, b = packet[long], packet[short]
        boundary = d + len(term)
        assert a[d - FLANK:boundary] == tuple(chart[letter] for letter in GREETING + term)
        assert b[d - FLANK:d] == tuple(chart[letter] for letter in GREETING)
        if kind == "insertion":
            assert a[boundary:boundary + FLANK] == b[d:d + FLANK]
        else:
            assert a[boundary:boundary + FLANK] == b[boundary:boundary + FLANK]
            assert a[boundary] != b[d]
