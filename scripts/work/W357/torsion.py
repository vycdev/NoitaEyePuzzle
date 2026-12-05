"""Integer proof trees for cyclic orders with possible two-torsion."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from math import gcd
from time import process_time

from run357 import CATALOGUE_CPU, RESULTS, TARGET, eye_models, save
from commute_integer import IntegerRows
from commute_linear import BudgetReached, Echelon, checkpoint
from geometry import build_geometry, consequences, independent_wedges
from integer_lift import exact_sum
from model import Model
from replay import independent_row, rebuild
from reset_graph import eye_inputs, replay_incidence
from sensitivity import incidence_words, union_words


FILTER = 104729


def candidates(generators, cards, deadline):
    modular = Echelon(FILTER)
    integral = IntegerRows()
    for i, original in enumerate(generators):
        checkpoint(deadline)
        modular.insert({c: value % FILTER for c, value in original.items() if value})
        integral.insert({c: value for c, value in original.items() if value}, i, deadline)
    by_form = defaultdict(list)
    for card in cards:
        form, _ = modular.reduce({card: 1})
        by_form[tuple(sorted(form.items()))].append(card)
    possible = tuple(group for group in by_form.values() if len(group) > 1)
    return integral, possible


def leaf(generators, cards, deadline):
    integral, possible = candidates(generators, cards, deadline)
    for k in range(1, 7):
        for group in possible:
            if len(group) <= k:
                continue
            for i, a in enumerate(group):
                verified = []
                for b in group[i + 1:]:
                    answer, witness = integral.reduce({a: k, b: -k}, True)
                    if answer:
                        verified.append([b, sorted(witness.items())])
                    if len(verified) == k:
                        return ['torsion', k, a, verified], integral, possible
    return None, integral, possible


def solve_torsion(model, deadline=float('inf'), guide=None, extra_depth=6):
    direct, wedges = consequences(model, build_geometry(model))
    if direct is not None:
        # A star and a zero/nonzero disparity work at any order. A proper
        # short cycle in F83 alone need not rule out an alternate order.
        if direct[0] in ('star', 'zero'):
            return {'status': 'UNSAT', 'direct': direct, 'nodes': 0}
        wedges = independent_wedges(model)
    generators = [{a: 1, b: -2, c: 1} for a, b, c in wedges]
    clauses = [tuple(independent_row(model, i, choice) for choice in (0, 1))
               for i in range(len(model.clauses))]
    nodes = evaluations = guided_splits = open_guided_leaves = 0

    def visit(rows, depth, seen, known=None, hint=None):
        nonlocal nodes, evaluations, guided_splits, open_guided_leaves
        nodes += 1
        checkpoint(deadline)
        if nodes > 1000:
            raise BudgetReached
        checked, integer, possible = known if known is not None else leaf(rows, model.cards, deadline)
        evaluations += known is None
        if checked:
            return checked
        if hint is not None and hint[0] == 'split':
            i = hint[1]
            assert i not in seen
            guided_splits += 1
            children = [visit([*rows, row], depth, seen | {i}, hint=child)
                        for row, child in zip(clauses[i], hint[2:])]
            if all(child is not None for child in children):
                return ['split', i, *children]
            return None
        if hint is not None:
            assert hint[0] == 'collision'
            result = visit(rows, depth, seen, (checked, integer, possible))
            open_guided_leaves += result is None
            return result
        if depth == extra_depth:
            return None
        cluster = set().union(*possible)
        eligible = []
        for i, options in enumerate(clauses):
            if i in seen:
                continue
            # A row already in the lattice discharges its disjunction.
            if any(integer.reduce({j: v for j, v in row.items() if v})[0] for row in options):
                continue
            overlap = len(cluster & set().union(*options))
            eligible.append((-overlap, i))
        selected = None
        for _, i in sorted(eligible):
            sides = [leaf([*rows, row], model.cards, deadline) for row in clauses[i]]
            evaluations += 2
            if all(side[0] for side in sides):
                return ['split', i, sides[0][0], sides[1][0]]
            if selected is None:
                selected = (i, sides)
            if any(side[0] for side in sides):
                selected = (i, sides)
                break
        if selected is None:
            return None
        i, sides = selected
        children = []
        for row, computed in zip(clauses[i], sides):
            checked = visit([*rows, row], depth + 1, seen | {i}, computed)
            if checked is None:
                return None
            children.append(checked)
        return ['split', i, *children]

    try:
        proof = visit(generators, 0, set(), hint=guide)
    except BudgetReached:
        proof = None
    stats = {'nodes': nodes, 'lattice_evaluations': evaluations, 'guided_splits': guided_splits,
             'open_guided_leaves': open_guided_leaves}
    if proof is not None:
        return {'status': 'UNSAT', 'proof': proof, 'initial_wedges': wedges, **stats}
    return {'status': 'UNKNOWN', **stats}


def verify(model, case):
    if case['status'] != 'UNSAT':
        return None
    if 'direct' in case:
        from geometry import check_geometric
        assert case['direct'][0] in ('star', 'zero')
        check_geometric(model, case['direct'])
        return {'direct': True}
    wedges = tuple(map(tuple, case['initial_wedges']))
    assert wedges == independent_wedges(model)
    checks = Counter()

    def visit(node, path, used):
        kind, *data = node
        if kind == 'split':
            i, plus, minus = data
            assert i not in used and 0 <= i < len(model.clauses)
            visit(plus, [*path, ('sign', i, 0)], used | {i})
            visit(minus, [*path, ('sign', i, 1)], used | {i})
            checks['splits'] += 1
            return
        k, a, others = data
        assert kind == 'torsion' and 1 <= k <= 6
        names = {a, *(b for b, _ in others)}
        assert len(others) == k and len(names) == k + 1 and names <= set(model.cards)
        refs = [*(('midpoint', *wedge) for wedge in wedges), *path]
        for b, coefficients in others:
            assert all(0 <= i < len(refs) and value for i, value in coefficients)
            combined = exact_sum(model, [(refs[i], value) for i, value in coefficients])
            assert combined == {a: k, b: -k}
            checks['integer_terms'] += len(coefficients)
        checks[f'torsion_{k}'] += 1

    visit(case['proof'], [], set())
    return dict(checks)


def controls():
    checked = 0
    for n in range(3, 13):
        for k in range(1, 7):
            classes = defaultdict(list)
            for i in range(n):
                classes[(i * k) % n].append(i)
            assert all(len(group) == gcd(n, k) <= k for group in classes.values())
            checked += len(classes)
    rows = [{0: 2, 1: -2}, {1: 2, 2: -2}]
    proof, _, _ = leaf(rows, (0, 1, 2), float('inf'))
    assert proof[:3] == ['torsion', 2, 0] and len(proof[3]) == 2
    for name in ('constructive_100_2',):
        previous = json.loads((RESULTS / f'{name}_integer.json').read_text())
        assert all(w['independent_replay']['checked_links'] == 5 for w in previous['even_core'].values())
    return {'cycle_cosets_checked': checked, 'constructed_torsion_proof': proof, 'prior_even_core_witnesses': 2}


def run():
    start = process_time()
    name = 'constructive_100_2'
    prior = sum(json.loads((RESULTS / f'{name}{suffix}.json').read_text())['cpu_seconds']
                for suffix in ('', '_paths', '_short', '_sensitivity', '_integer', '_quadratic'))
    allowance = min(180, CATALOGUE_CPU - prior - 8)
    assert allowance > 6
    primary, independent, graph, catalogue, _ = eye_models(name)
    _, csv = eye_inputs()
    incidence = replay_incidence(csv, catalogue, 'all', TARGET, False)
    arms = []
    for index, anchor in enumerate((False, True), 1):
        scope_start = process_time()
        if anchor:
            signatures = {pattern.signature for pattern in catalogue}
            words, links = incidence_words(independent.rows, incidence, signatures, True)
            original = {pair for pair, origins in graph.edges.items()
                        if any(s[c] != '.' for s, c in origins)}
            primary_words = union_words(primary.rows, original)
            assert links.keys() == original and words == primary_words
            m = Model(primary_words, primary.rows, primary.prime)
            other = rebuild(words, independent.rows, independent.prime)
        else:
            m, other = primary, independent
        result = solve_torsion(m, start + allowance * index / 2 - 3)
        result['replay'] = verify(other, result)
        result['repeat_anchors_only'] = anchor
        result['cpu_seconds'] = process_time() - scope_start
        arms.append(result)
    elapsed = process_time() - start
    assert elapsed < allowance
    save(f'{name}_torsion', {'catalogue': name, 'arms': arms, 'cpu_seconds': elapsed})
    print(name, [(r['repeat_anchors_only'], r['status'], r.get('replay')) for r in arms], elapsed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'constructive_100_2'))
    if parser.parse_args().stage == 'controls':
        save('torsion_controls', controls())
    else:
        run()


if __name__ == '__main__':
    main()
