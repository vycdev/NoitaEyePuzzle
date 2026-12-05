"""Audit every single-column mask and the complete integer row-lattice census."""

from collections import Counter, defaultdict
from functools import lru_cache, reduce
from itertools import combinations
import json
from math import gcd
import resource
from time import monotonic, process_time

from column_transport import Inventory, RESULTS, bitmap, bits, combine, independent_inventory, retained, save
from mask_audit import (explicit_collisions, independent_signs, powerset, short_w371_integer,
                        tiny_cases, verify_support)


def integer_rows(selected):
    """Unimodular row elimination while retaining every original row coefficient."""
    glyphs = sorted({g for columns in selected for cell in columns for g in (cell.source, cell.target)})
    index = {glyph: i for i, glyph in enumerate(glyphs)}
    original, labels = [], []
    for r, columns in enumerate(selected):
        for cell in columns:
            row = [0] * (len(glyphs) + len(selected))
            row[index[cell.source]] -= 1
            row[index[cell.target]] += 1
            row[len(glyphs) + r] -= 1
            original.append(row)
            labels.append((r, cell.id))
    origin = [{i: 1} for i in range(len(original))]
    matrix = original[:]
    pivots = []
    for col in range(len(glyphs) + len(selected)):
        pivot = len(pivots)
        first = next((i for i in range(pivot, len(matrix)) if matrix[i][col]), None)
        if first is None:
            continue
        matrix[first], matrix[pivot] = matrix[pivot], matrix[first]
        origin[first], origin[pivot] = origin[pivot], origin[first]
        for i in range(pivot + 1, len(matrix)):
            while matrix[i][col]:
                weight = matrix[i][col] // matrix[pivot][col]
                matrix[i] = [a - weight * b for a, b in zip(matrix[i], matrix[pivot])]
                origin[i] = combine(origin[i], (-weight, origin[pivot]))
                if matrix[i][col]:
                    matrix[pivot], matrix[i] = matrix[i], matrix[pivot]
                    origin[pivot], origin[i] = origin[i], origin[pivot]
        pivots.append(col)
    assert not any(any(row) for row in matrix[len(pivots):])
    return index, labels, original, list(zip(pivots, matrix, origin))


def integer_terms(system, pair):
    index, labels, original, basis = system
    a, b = pair
    target = [0] * len(original[0])
    target[index[a]], target[index[b]] = -1, 1
    reduced, terms = target[:], {}
    for pivot, row, origin in basis:
        if not reduced[pivot]:
            continue
        scale, remainder = divmod(reduced[pivot], row[pivot])
        if remainder:
            return None
        reduced = [x - scale * y for x, y in zip(reduced, row)]
        terms = combine(terms, (scale, origin))
    if any(reduced):
        return None
    explicit = [0] * len(target)
    for i, amount in terms.items():
        explicit = [x + amount * y for x, y in zip(explicit, original[i])]
    assert explicit == target
    return tuple((*labels[i], k) for i, k in sorted(terms.items()))


def wedge(a, b):
    return a[0] * b[1] - a[1] * b[0]


def graph_integer_collisions(selected):
    """Compute equivalences by the indices of the offset-cycle sublattices."""
    labelled, graph = [], defaultdict(list)
    for r, span in enumerate(selected):
        dx, dy = (1, 0) if r == 0 else (0, 1)
        for edge in span:
            a, b = edge.source, edge.target
            labelled.append((a, b, dx, dy))
            graph[a].append((b, dx, dy))
            graph[b].append((a, -dx, -dy))
    root, position = {}, {}
    for start in graph:
        if start in root:
            continue
        pending = [start]
        root[start], position[start] = start, (0, 0)
        while pending:
            a = pending.pop()
            x, y = position[a]
            for b, dx, dy in graph[a]:
                if b not in root:
                    root[b], position[b] = start, (x + dx, y + dy)
                    pending.append(b)
    cycle_set = set()
    for a, b, dx, dy in labelled:
        u, v = position[a], position[b]
        cycle_set.add((v[0] - u[0] - dx, v[1] - u[1] - dy))
    cycles = sorted(cycle_set - {(0, 0)})
    index = reduce(gcd, (abs(wedge(u, v)) for u, v in combinations(cycles, 2)), 0)
    if not cycles:
        contains = lambda d: d == (0, 0)
    elif index:
        contains = lambda d: all(wedge(c, d) % index == 0 for c in cycles)
    else:
        selected_axis = 0 if cycles[0][0] else 1
        stride = reduce(gcd, (abs(v[selected_axis]) for v in cycles))
        contains = lambda d: wedge(cycles[0], d) == 0 and d[selected_axis] % stride == 0
    result = []
    for a, b in combinations(sorted(graph), 2):
        if root[a] != root[b]:
            continue
        p, q = position[a], position[b]
        if contains((q[0] - p[0], q[1] - p[1])):
            result.append((a, b))
    return tuple(result)


def reflection_block(span):
    for one, two in combinations(span, 2):
        edges = {(one.source, one.target), (two.source, two.target)}
        if len(edges) < 2:
            continue
        implied = edges | {(v, u) for u, v in edges}
        if len(set(a for a, _ in implied)) < len(implied) or all(u == v for u, v in edges):
            return one.id, two.id
    raise AssertionError('Expected a two-column reflection obstruction')


class Census:
    def __init__(self, maps, prime):
        self.maps = maps
        self.prime = prime
        self.inv = Inventory(maps, prime)
        self.checked = lru_cache(maxsize=None)(self.subset)
        self.domains = {choice: bitmap(c for i in choice for c in bits(self.inv.domains[i]))
                        for choice in self.inv.subsets}

    def subset(self, choice, mask):
        selected = [retained(self.maps[r], mask) for r in choice]
        if not all(independent_signs(span, self.prime) == (True, False) for span in selected):
            assert not self.inv.subset(choice, mask, first_only=False)
            return (), (), None
        modular = explicit_collisions(selected, self.prime)
        assert modular == self.inv.subset(choice, mask, first_only=False)
        independent_integer = graph_integer_collisions(selected)
        if not modular:
            assert not independent_integer
            return (), (), None
        system = integer_rows(selected)
        integer = []
        certificate = None
        for pair in modular:
            terms = integer_terms(system, pair)
            if terms is None:
                continue
            integer.append(pair)
            if certificate is None:
                actual = tuple((choice[r], c, amount) for r, c, amount in terms)
                signs = tuple(reflection_block(span) for span in selected)
                used = sorted({c for _, c, _ in actual}.union(*signs))
                certificate = {'runs': choice, 'collision': pair, 'terms': actual,
                               'orientations': signs, 'support': used}
                assert verify_support(self.maps, self.prime, certificate)
        assert tuple(integer) == independent_integer
        return modular, tuple(integer), certificate

    def check(self, deleted):
        return [self.checked(choice, deleted & self.domains[choice]) for choice in self.inv.subsets]


def tiny_controls():
    counts = Counter()
    for prime, _, maps in tiny_cases():
        census = Census(maps, prime)
        for mask in powerset(census.inv.domain):
            entries = census.check(mask)
            counts['masks'] += 1
            counts['subsets'] += len(entries)
            counts['modular_equalities'] += sum(len(field) for field, _, _ in entries)
            counts['integer_equalities'] += sum(len(integers) for _, integers, _ in entries)
    return counts


def audit():
    began, wall = process_time(), monotonic()
    charged = json.loads((RESULTS / 'controls.json').read_text())['cpu_seconds']
    resource.setrlimit(resource.RLIMIT_CPU, (int(min(240, 570 - charged)),) * 2)
    tiny = tiny_controls()
    _, shape, maps = independent_inventory()
    census = Census(maps, 83)
    published = short_w371_integer(shape, maps)
    baseline = census.check(0)
    assert sum(bool(field) for field, _, _ in baseline) == 25
    single = []
    for column in bits(census.inv.domain):
        remaining = census.check(1 << column)
        for (f_new, z_new, _), (f_old, z_old, _) in zip(remaining, baseline):
            assert set(f_new) <= set(f_old) and set(z_new) <= set(z_old)
        known_run_pair = census.inv.subsets.index((0, 7))
        single.append({'column': column, 'modular_subsets': sum(bool(f) for f, _, _ in remaining),
                       'integer_subsets': sum(bool(z) for _, z, _ in remaining),
                       'modular_pairs': sum(len(f) for f, _, _ in remaining),
                       'integer_pairs': sum(len(z) for _, z, _ in remaining),
                       'published_terms_survive': column not in published['support'],
                       'published_run_pair_modular_pairs': len(remaining[known_run_pair][0]),
                       'published_run_pair_integer_pairs': len(remaining[known_run_pair][1])})
    result = {'tiny_control': tiny,
              'baseline': [{'runs': choice, 'modular': field, 'integer': integers, 'witness': witness}
                           for choice, (field, integers, witness) in zip(census.inv.subsets, baseline)],
              'single_masks': single, 'audited_pair_states': census.checked.cache_info().currsize,
              'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall}
    save(RESULTS / 'integer_census.json', result)
    print('integer subsets', sum(bool(z) for _, z, _ in baseline),
          'min after one', min(s['modular_subsets'] for s in single), min(s['integer_subsets'] for s in single),
          'CPU seconds', process_time() - began, flush=True)


if __name__ == '__main__':
    audit()
