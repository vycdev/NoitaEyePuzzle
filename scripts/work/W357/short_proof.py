"""Translate sign-tree leaves into homogeneous row sums on named links."""

from collections import Counter, defaultdict, deque
from itertools import permutations

from run357 import TARGET
from commute_linear import Echelon
from geometry import build_geometry, consequences, wedge_row
from model import Model
from path_closure import edge
from replay import independent_row, rebuild
from solve import search


def as_cell(step):
    return step.panel, step.time


def comparisons_for_row(model, row_id):
    if row_id[0] == 'midpoint':
        _, a, middle, b = row_id
        return edge(a, middle), edge(middle, b)
    _, clause, _ = row_id
    return tuple(model.steps[i].edge for i in model.clauses[clause])


def direct_network(model, links):
    steps = {as_cell(step): step.edge for step in model.steps}
    network = defaultdict(dict)
    for link in sorted(links):
        x, y = link
        if x not in steps or y not in steps:
            continue
        a, b = steps[x], steps[y]
        if a != b:
            network[a].setdefault(b, link)
            network[b].setdefault(a, link)
    return network


def route(network, source, target):
    if source == target:
        return []
    parent = {source: None}
    pending = deque([source])
    while pending and target not in parent:
        u = pending.popleft()
        for v, link in network[u].items():
            if v not in parent:
                parent[v] = (u, link)
                pending.append(v)
    if target not in parent:
        return None
    result, current = [], target
    while current != source:
        current, link = parent[current]
        result.append(link)
    return result[::-1]


def coefficient_proof(model, rows, pair):
    prime = model.prime
    base = Echelon(prime)
    for row_id, row in rows:
        base.insert(row.copy(), row_id)
    residual, proof = base.reduce({pair[0]: 1, pair[1]: prime - 1})
    assert not residual
    return sorted(proof.items())


def extract(model, result, direct_links):
    assert result['status'] == 'UNSAT' and 'proof' in result
    tree = result['proof']
    geometric, wedges = consequences(model, build_geometry(model))
    assert geometric is None
    midpoint_rows = [(('midpoint', *wedge), wedge_row(wedge, model.prime)) for wedge in wedges]
    needed = set()

    def visit(node, branch_rows):
        kind, *data = node
        if kind == 'split':
            clause, plus, minus = data
            needed.add(comparisons_for_row(model, ('sign', clause, 0)))
            children = []
            for negative, child in enumerate((plus, minus)):
                row = model.branch(clause, negative)[0]
                children.append(visit(child, [*branch_rows, (('sign', clause, negative), row)]))
            return [kind, clause, *children]
        assert kind in ('constant', 'collision')
        pair = tuple(data) if kind == 'collision' else model.cards[:2]
        available = [*midpoint_rows, *branch_rows]
        proofs = [coefficient_proof(model, all_rows, pair) for all_rows in (available, available[::-1])]
        chosen = min(proofs, key=lambda terms: (len(terms), terms))
        for row_id, _ in chosen:
            needed.add(comparisons_for_row(model, row_id))
        return ['collision', list(pair), chosen]

    proof = visit(tree, [])
    network = direct_network(model, direct_links)
    support = set()
    for a, b in sorted(needed):
        chain = route(network, a, b)
        assert chain is not None, (a, b)
        support.update(chain)
    for link in sorted(support):
        reduced = direct_network(model, support - {link})
        if all(route(reduced, a, b) is not None for a, b in needed):
            support.remove(link)
    return {'links': sorted(support), 'proof': proof}


def check_small_proof(model, receipt, origins=None):
    """Use raw cell incidence, set unions and literal row sums."""
    links = receipt['links']
    assert len(links) == len(set(links))
    steps = {(step.panel, step.time): step for step in model.steps}
    scopes = Counter()
    edge_pairs = []
    for x, y in links:
        assert x != y and TARGET not in (x, y)
        if origins is not None:
            sources = origins(x, y)
            assert sources
            scopes['whole_core_links'] += 1
            scopes['repeat_anchor_links'] += any(signature[i] != '.' for signature, i in sources)
        edge_pairs.append((steps[x].edge, steps[y].edge))
    components = []
    for a, b in edge_pairs:
        new = {a, b}
        separate = []
        for old in components:
            if old & new:
                new |= old
            else:
                separate.append(old)
        components = [*separate, new]

    def linked(a, b):
        assert a == b or any({a, b} <= group for group in components)

    used_wedges = set()
    used_clauses = set()

    def visit(node, path):
        kind, *data = node
        if kind == 'split':
            clause, plus, minus = data
            assert clause not in path
            linked(*comparisons_for_row(model, ('sign', clause, 0)))
            used_clauses.add(clause)
            visit(plus, {**path, clause: 0})
            visit(minus, {**path, clause: 1})
            return
        assert kind == 'collision'
        (a, b), terms = data
        assert a != b and a in model.cards and b in model.cards
        coeffs = Counter()
        for origin, scale in terms:
            assert 0 < scale < model.prime
            if origin[0] == 'midpoint':
                _, x, y, z = origin
                assert len({x, y, z}) == 3 and {x, y, z} <= set(model.cards)
                linked(edge(x, y), edge(y, z))
                row = {x: 1, y: -2, z: 1}
                used_wedges.add((x, y, z))
            else:
                _, clause, negative = origin
                assert clause in path and negative == path[clause]
                row = independent_row(model, clause, negative)
            coeffs.update({c: value * scale for c, value in row.items()})
            scopes['terms'] += 1
        reduced = {c: v % model.prime for c, v in coeffs.items() if v % model.prime}
        assert reduced == {a: 1, b: model.prime - 1}
        scopes['leaves'] += 1

    visit(receipt['proof'], {})
    return {'links': len(links), 'wedges': len(used_wedges), 'split_clauses': len(used_clauses), **scopes}


def synthetic_links(model):
    return {tuple(sorted(as_cell(model.steps[i]) for i in pair)) for pair in model.clauses}


def controls():
    words = ((2, 0), (3, 0), (4, 1), (5, 1), (6, 1))
    observations = ((0, 1), (1, 2), (0, 2), (0, 3), (3, 1))
    prime = 7
    model = Model(words, observations, prime)
    independent = rebuild(words, observations, prime)
    steps = ((0, 1), (1, 2), (0, 2), (0, 3), (3, 1))
    legal = 0
    for a, b in permutations(range(2, prime), 2):
        coords = (0, 1, a, b)
        distances = [min((coords[x] - coords[y]) % prime, (coords[y] - coords[x]) % prime) for x, y in steps]
        legal += distances[0] == distances[1] and len(set(distances[2:])) == 1
    assert legal == 0
    proof = extract(model, search(model, False), synthetic_links(model))
    verified = check_small_proof(independent, proof)
    for link in proof['links']:
        altered = {**proof, 'links': [current for current in proof['links'] if current != link]}
        try:
            check_small_proof(independent, altered)
        except AssertionError:
            continue
        raise AssertionError('short proof retained a removable link')
    return {'legal_F7_normalized_charts': legal, 'tested_F7_normalized_charts': 20,
            'proof': proof, 'check': verified, 'corrupted_link_sets_rejected': len(proof['links'])}
