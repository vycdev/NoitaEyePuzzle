"""Bound the same unsigned condition with separate east/west deck namings."""

import argparse
from collections import Counter, defaultdict
from itertools import permutations, product
import json
from random import Random
from time import process_time
from types import SimpleNamespace

from run357 import CATALOGUE_CPU, RESULTS, TARGET, eye_models, save
from commute_linear import BudgetReached, Echelon, add_scaled, checkpoint
from geometry import build_geometry, check_geometric, consequences, independent_wedges, wedge_row
from intersection import CATALOGUES
from model import Step, physical_rows
from replay import independent_row
from reset_graph import eye_inputs, replay_incidence
from sensitivity import incidence_words, union_words
from solve import as_forms, normalized, residual_pairs, row_in_forms


def side_model(words, rows, prime, independent=False):
    groups = tuple(tuple(sorted({prime * side + glyph for p, row in enumerate(rows) if p % 2 == side
                                 for glyph in row})) for side in (0, 1))
    cards = (*groups[0], *groups[1])
    start = 2 * prime
    steps, clauses = [], []
    slots = defaultdict(list)
    for p, row in enumerate(rows):
        previous = start
        for i, current in enumerate(row):
            adjusted, action = current + prime * (p % 2), words[p][i]
            if independent:
                previous = row[i - 1] + prime * (p % 2) if i else start
            step = Step(p, i + 1, previous, adjusted, action, 0)
            if not independent and slots[action]:
                clauses.append((slots[action][0], len(steps)))
            slots[action].append(len(steps))
            steps.append(step)
            previous = adjusted
    if independent:
        clauses = sorted(((indices[0], i) for indices in slots.values() for i in indices[1:]), key=lambda v: v[1])
    return SimpleNamespace(cards=cards, groups=groups, steps=steps, clauses=clauses, start=start, prime=prime)


def signed_row(model, i, orientation):
    older, current = (model.steps[k] for k in model.clauses[i])
    p = model.prime
    sign = -1 if orientation else 1
    row = {}
    for column, value in ((current.current, 1), (current.previous, -1),
                          (older.current, -sign), (older.previous, sign)):
        add_scaled(row, {column: 1}, value, p)
    return row


def attempt(model, deadline=float('inf')):
    prime = model.prime
    direct, wedges = consequences(model, build_geometry(model))
    if direct is not None:
        return {'status': 'UNSAT', 'geometric': direct, 'nodes': 0}
    variables = (*model.cards, model.start)
    generators = [wedge_row(wedge, prime) for wedge in wedges]
    options = [tuple(signed_row(model, i, s) for s in (0, 1)) for i in range(len(model.clauses))]
    incidence = Counter(col for pair in options for row in pair for col in row)
    nodes = 0

    def prove(system, pair):
        a, b = pair
        rest, terms = system.reduce({a: 1, b: -1 % prime})
        assert not rest
        return ['collision', a, b, sorted(terms.items())]

    def visit(path=(), depth=0):
        nonlocal nodes
        checkpoint(deadline)
        nodes += 1
        base = Echelon(prime)
        for index, row in enumerate(generators):
            base.insert(row.copy(), index)
        for index, (clause, sign) in enumerate(path, len(generators)):
            base.insert(options[clause][sign].copy(), index)
        forms = as_forms(base, variables)
        lookup = {}
        for group in model.groups:
            keys, forced = residual_pairs(forms, group, prime)
            if forced:
                return prove(base, forced)
            lookup.update(keys)
        if depth == 5:
            return None
        path_clauses = {i for i, _ in path}
        eligible = []
        for i, pair in enumerate(options):
            if i in path_clauses:
                continue
            residuals = [row_in_forms(row, forms, prime) for row in pair]
            if not all(residuals):
                continue
            closed = [lookup.get(normalized(row, prime)) for row in residuals]
            total = sum(incidence[c] for row in residuals for c in row)
            eligible.append((-sum(c is not None for c in closed), -total, i))
        if not eligible:
            return None
        i = min(eligible)[-1]
        left = visit((*path, (i, 0)), depth + 1)
        if left is None:
            return None
        right = visit((*path, (i, 1)), depth + 1)
        if right is None:
            return None
        return ['split', i, left, right]

    try:
        proof = visit()
    except BudgetReached:
        proof = None
    if proof is not None:
        return {'status': 'UNSAT', 'proof': proof, 'nodes': nodes, 'midpoints': len(wedges)}
    return {'status': 'UNKNOWN', 'nodes': nodes, 'midpoints': len(wedges)}


def verify(model, receipt):
    if receipt['status'] != 'UNSAT':
        return None
    if 'geometric' in receipt:
        proof = receipt['geometric']
        names = proof[2]
        # Every named geometric subgraph is confined to one side. A zero
        # disparity can use a loop on the other side, which has zero length.
        assert (any(set(names) <= set(group) for group in model.groups) if proof[0] != 'zero' else
                any(set(names[-2:]) <= set(group) for group in model.groups))
        check_geometric(model, proof)
        return {'direct': True}
    wedges = independent_wedges(model)
    assert len(wedges) == receipt['midpoints']
    counts = Counter()

    def visit(node, path, seen):
        kind, *data = node
        if kind == 'split':
            i, plus, minus = data
            assert i not in seen and 0 <= i < len(model.clauses)
            visit(plus, [*path, independent_row(model, i, 0)], seen | {i})
            visit(minus, [*path, independent_row(model, i, 1)], seen | {i})
            counts['splits'] += 1
            return
        assert kind == 'collision'
        a, b, coefficients = data
        assert a != b and any({a, b} <= set(group) for group in model.groups)
        initial = [{x: 1, y: -2, z: 1} for x, y, z in wedges]
        generators = [*initial, *path]
        result = Counter()
        for i, value in coefficients:
            assert 0 <= i < len(generators) and 0 < value < model.prime
            result.update({k: coefficient * value for k, coefficient in generators[i].items()})
        assert {k: v % model.prime for k, v in result.items() if v % model.prime} == {a: 1, b: model.prime - 1}
        counts['leaves'] += 1
        counts['row_terms'] += len(coefficients)

    visit(receipt['proof'], [], set())
    return dict(counts)


def literal(deck, sequence, moves, top=0):
    reads = []
    for action in sequence:
        deck = [deck[i] for i in moves[action]]
        reads.append(deck[top])
    return tuple(reads)


def canon(row):
    names = {}
    return tuple(names.setdefault(x, len(names)) for x in row)


def controls():
    started = process_time()
    prime = 3
    full = tuple(permutations(range(prime)))
    menus = tuple(word for length in (2, 3) for word in product((0, 1), repeat=length))
    traces = defaultdict(set)
    for moves in product(full, repeat=2):
        first = [canon(literal(list(range(prime)), word, moves)) for word in menus]
        for west in full:
            second = [canon(literal(list(west), word, moves)) for word in menus]
            for i, j in product(range(len(menus)), repeat=2):
                traces[i, j].add((first[i], second[j]))
    n = 0
    for (i, j), examples in traces.items():
        for rows in sorted(examples):
            m = side_model((menus[i], menus[j]), rows, prime)
            assert attempt(m)['status'] != 'UNSAT'
            n += 1
    rng = Random(2026120535715)
    full_size = 0
    for _ in range(4):
        prime = 83
        words = tuple(tuple(rng.randrange(9) for _ in range(114)) for _ in range(9))
        top = rng.randrange(prime)
        decks = [rng.sample(range(prime), prime) for _ in range(2)]
        pulls = {}
        for action in range(9):
            sign, first = rng.choice((-1, 1)), (top + rng.randrange(1, prime)) % prime
            pulls[action] = [((x - top) * sign + first) % prime for x in range(prime)]
        rows = tuple(literal(decks[p % 2], word, pulls, top) for p, word in enumerate(words))
        assert all(physical_rows((word,), decks[p % 2], pulls, top) == (rows[p],) for p, word in enumerate(words))
        m = side_model(words, rows, prime)
        assert len(m.groups[0]) >= 81 and len(m.groups[1]) >= 81
        assert attempt(m, process_time() + 2)['status'] != 'UNSAT'
        full_size += 1
    return {'tiny_queries': n, 'physical_word_pairs': len(traces), 'positive_F83': full_size,
            'cpu_seconds': process_time() - started}


def run(catalogue):
    start = process_time()
    prior_names = ('', '_paths', '_short', '_sensitivity', '_integer', '_quadratic', '_torsion', '_minimum',
                   '_domains', '_hybrid', '_panels', '_sparse_controls')
    prior = sum(json.loads((RESULTS / f'{catalogue}{suffix}.json').read_text())['cpu_seconds']
                for suffix in prior_names if (RESULTS / f'{catalogue}{suffix}.json').exists())
    prior += sum(json.loads((RESULTS / f'{name}.json').read_text())['cpu_seconds']
                 for name in ('intersection', 'intersection_torsion', 'intersection_audit')
                 if (RESULTS / f'{name}.json').exists())
    budget = min(50, CATALOGUE_CPU - prior - 12)
    assert budget > 8
    primary, original, graph, patterns, _ = eye_models(catalogue)
    _, csv = eye_inputs()
    incidence = replay_incidence(csv, patterns, 'all', TARGET, False)
    known = {pattern.signature for pattern in patterns}
    scopes = []
    for i, anchor in enumerate((False, True), 1):
        words, links = incidence_words(original.rows, incidence, known, anchor)
        direct = {pair for pair, sources in graph.edges.items() if not anchor or any(s[t] != '.' for s, t in sources)}
        core = union_words(primary.rows, direct)
        assert links.keys() == direct and words == core
        m, alternate = side_model(core, primary.rows, 83), side_model(words, original.rows, 83, True)
        assert m.steps == alternate.steps and m.clauses == alternate.clauses
        proof = attempt(m, start + budget * i / 2 - 3)
        checked = verify(alternate, proof)
        scopes.append({'anchors_only': anchor, 'inventories': list(map(len, m.groups)), 'raw_clauses': len(m.clauses),
                       'result': proof, 'replay': checked})
    elapsed = process_time() - start
    assert elapsed < budget
    save(f'{catalogue}_side_reset', {'catalogue': catalogue, 'scopes': scopes, 'cpu_seconds': elapsed})
    print(catalogue, [(arm['anchors_only'], arm['result']['status'], arm['replay']) for arm in scopes], elapsed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', *CATALOGUES))
    name = parser.parse_args().stage
    if name == 'controls':
        save('side_reset_controls', controls())
    else:
        run(name)


if __name__ == '__main__':
    main()
