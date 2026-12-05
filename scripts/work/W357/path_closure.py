"""Propagate squared distance ratios along named equal-step paths."""

from collections import defaultdict, deque
from itertools import combinations

from commute_linear import checkpoint
from geometry import build_geometry, consequences
from model import Model, check_witness
from replay import rebuild


def edge(a, b):
    return (a, b) if a < b else (b, a)


def seed_edges(model, groups):
    return [tuple((a, b) for a, b in edges if a != b and model.start not in (a, b))
            for edges, _ in groups]


class Ratios:
    """Store q[edge] as a nonzero multiplier of its component's q[root]."""

    def __init__(self, pairs, prime):
        self.parents = {pair: (pair, 1) for pair in pairs}
        self.sizes = dict.fromkeys(self.parents, 1)
        self.prime = prime

    def locate(self, pair):
        parent, factor = self.parents[pair]
        if pair == parent:
            return pair, 1
        root, multiple = self.locate(parent)
        result = (root, factor * multiple % self.prime)
        self.parents[pair] = result
        return result

    def equate(self, a, b, ratio):
        ra, x = self.locate(a)
        rb, y = self.locate(b)
        factor = ratio * y * pow(x, -1, self.prime) % self.prime
        if ra == rb:
            return 'unchanged' if factor == 1 else 'inconsistent'
        if self.sizes[ra] > self.sizes[rb]:
            ra, rb = rb, ra
            factor = pow(factor, -1, self.prime)
        self.parents[ra] = (rb, factor)
        self.sizes[rb] += self.sizes[ra]
        return 'merged'


def groups_by_distance(ratios):
    groups = defaultdict(list)
    for pair in ratios.parents:
        groups[ratios.locate(pair)].append(pair)
    return tuple(tuple(pairs) for pairs in groups.values() if len(pairs) > 1)


def paths(pairs, prime):
    neighbors = defaultdict(list)
    for a, b in pairs:
        neighbors[a].append(b)
        neighbors[b].append(a)
    for center, adjacent in sorted(neighbors.items()):
        if len(adjacent) > 2:
            return [], ['star', [center, *sorted(adjacent)[:3]]]
    seen, sequences = set(), []
    for start in sorted(neighbors, key=lambda x: (len(neighbors[x]), x)):
        if start in seen:
            continue
        sequence, current = [], start
        while current not in seen:
            sequence.append(current)
            seen.add(current)
            options = [v for v in neighbors[current] if v not in seen]
            if not options:
                break
            current = min(options)
        if len(sequence) >= 3 and start in neighbors[sequence[-1]] and len(sequence) < prime:
            return [], ['cycle', sequence]
        if len(sequence) >= 3:
            sequences.append(sequence)
    return sequences, None


def close_paths(model, deadline=float('inf')):
    prime = model.prime
    base = build_geometry(model)
    direct, _ = consequences(model, base)
    if direct is not None:
        return {'status': 'UNSAT', 'direct': direct, 'chords': [], 'rounds': 0}
    ratios = Ratios(combinations(model.cards, 2), prime)
    for group in seed_edges(model, base):
        for pair in group[1:]:
            assert ratios.equate(pair, group[0], 1) != 'inconsistent'
    added, rounds = [], 0
    while True:
        checkpoint(deadline)
        rounds += 1
        before = len(added)
        for group in groups_by_distance(ratios):
            sequences, conflict = paths(group, prime)
            if conflict:
                return {'status': 'UNSAT', 'geometry': conflict, 'chords': added, 'rounds': rounds}
            for trail in sequences:
                for i, j in combinations(range(len(trail)), 2):
                    if j - i < 2:
                        continue
                    a, b = edge(trail[i], trail[j]), edge(trail[i], trail[i + 1])
                    status = ratios.equate(a, b, (j - i) ** 2 % prime)
                    if status == 'merged':
                        added.append(trail[i:j + 1])
                    elif status == 'inconsistent':
                        return {'status': 'UNSAT', 'ratio': trail[i:j + 1], 'chords': added, 'rounds': rounds}
        if len(added) == before:
            return {'status': 'OPEN', 'chords': added, 'rounds': rounds,
                    'distance_groups': len(groups_by_distance(ratios))}


def raw_equalities(model):
    graph = defaultdict(set)
    for i, j in model.clauses:
        a, b = model.steps[i].edge, model.steps[j].edge
        graph[a].add(b)
        graph[b].add(a)
    seen, result = set(), []
    for start in graph:
        if start in seen:
            continue
        group, pending = {start}, [start]
        while pending:
            adjacent = graph[pending.pop()] - group
            group.update(adjacent)
            pending.extend(adjacent)
        seen.update(group)
        result.append(tuple(sorted(pair for pair in group
                                   if pair[0] != pair[1] and model.start not in pair)))
    return result


def check_closure(model, receipt):
    """Independently replay with breadth-first literal multiplication of ratios."""
    from geometry import check_geometric

    if 'direct' in receipt:
        check_geometric(model, receipt['direct'])
        return {'initial_geometric_proof': True}
    prime = model.prime
    network = defaultdict(dict)

    def insert(a, b, ratio):
        network[a][b] = ratio
        network[b][a] = pow(ratio, -1, prime)

    def ratio(a, b):
        pending, visited = deque([(a, 1)]), {a}
        while pending:
            node, multiple = pending.popleft()
            if node == b:
                return multiple
            for neighbor, factor in network[node].items():
                if neighbor not in visited:
                    visited.add(neighbor)
                    pending.append((neighbor, multiple * factor % prime))
        return None

    source = raw_equalities(model)
    for group in source:
        for a, b in zip(group, group[1:]):
            insert(a, b, 1)

    def check_path(trail):
        assert 3 <= len(trail) <= prime
        assert len(set(trail)) == len(trail) and set(trail) <= set(model.cards)
        steps = [edge(a, b) for a, b in zip(trail, trail[1:])]
        assert all(ratio(steps[0], step) == 1 for step in steps[1:])
        return edge(trail[0], trail[-1]), steps[0], (len(trail) - 1) ** 2 % prime

    for trail in receipt['chords']:
        endpoint, step, proposed = check_path(trail)
        assert ratio(endpoint, step) is None
        insert(endpoint, step, proposed)
    if 'ratio' in receipt:
        endpoint, step, proposed = check_path(receipt['ratio'])
        forced = ratio(endpoint, step)
        assert forced is not None and forced != proposed
        return {'checked_chords': len(receipt['chords']), 'forced_ratio': forced, 'new_ratio': proposed}
    if 'geometry' in receipt:
        kind, vertices = receipt['geometry']
        assert len(set(vertices)) == len(vertices) and set(vertices) <= set(model.cards)
        if kind == 'star':
            assert len(vertices) == 4
            adjacent = [edge(vertices[0], b) for b in vertices[1:]]
        else:
            assert kind == 'cycle' and 3 <= len(vertices) < prime
            adjacent = [edge(a, b) for a, b in zip(vertices, vertices[1:] + vertices[:1])]
        assert all(ratio(adjacent[0], step) == 1 for step in adjacent[1:])
    else:
        assert receipt['status'] == 'OPEN'
    return {'checked_chords': len(receipt['chords'])}


def controls():
    words = ((2, 0), (3, 0), (4, 1), (5, 1), (6, 1))
    rows = ((0, 1), (1, 2), (0, 2), (0, 3), (3, 1))
    positive = {'coordinates': {0: 0, 1: 1, 2: 2, 3: 3}, 'start': 0}
    assert check_witness(words, rows, 5, positive, False)
    outcomes = {}
    for prime in (5, 7, 83):
        model = Model(words, rows, prime)
        closure = close_paths(model)
        independent = rebuild(words, rows, prime)
        check = check_closure(independent, closure)
        assert closure['status'] == ('OPEN' if prime == 5 else 'UNSAT')
        assert 'direct' not in closure
        outcomes[prime] = {**closure, 'replay': check}
    return outcomes
