"""Prove unsigned obstructions by eliminating formal squared displacements."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from time import process_time

from run357 import CATALOGUE_CPU, RECIPES, RESULTS, TARGET, eye_models, save
from commute_linear import BudgetReached, Echelon, add_scaled, checkpoint
from geometry import independent_wedges, wedge_row
from model import Model
from replay import Ascending, independent_row, rebuild
from reset_graph import eye_inputs, replay_incidence
from sensitivity import incidence_words, union_words
from w357_controls import chart_oracle, literal_oracle


def square(a, b, forms, prime):
    difference = forms[a].copy()
    add_scaled(difference, forms[b], -1, prime)
    terms = sorted(difference.items())
    out = {k * (prime + 1) + k: v * v % prime for k, v in terms}
    for (x, v), (y, w) in combinations(terms, 2):
        out[x * (prime + 1) + y] = 2 * v * w % prime
    return out


def reduce_rows(system, row):
    result = {}
    while row:
        last = max(row)
        basis = system.pivots.get(last)
        if basis is None:
            result[last] = row.pop(last)
        else:
            add_scaled(row, basis[0], -row[last], system.prime)
    return result


def relation(quadratic, squares, pair, other=None):
    row = squares[pair].copy()
    if other is not None:
        add_scaled(row, squares[other], -1, quadratic.prime)
    remaining, terms = quadratic.reduce(row)
    assert not remaining
    return sorted(terms.items())


def project(model, deadline=float('inf'), signed=()):
    prime = model.prime
    base = Echelon(prime)
    initial = independent_wedges(model)
    for wedge in initial:
        base.insert(wedge_row(wedge, prime))
    for clause, sign in signed:
        base.insert(model.branch(clause, sign)[0])
    variables = (*model.cards, model.start)
    named_pairs = list(combinations(model.cards, 2))
    all_edges = set(named_pairs) | {step.edge for step in model.steps}
    additions, rounds = [], []
    try:
        while True:
            checkpoint(deadline)
            forms = {v: base.reduce({v: 1})[0] for v in variables}
            squares = {pair: square(*pair, forms, prime) for pair in sorted(all_edges)}
            quadratic = Echelon(prime)
            for i, (a, b) in enumerate(model.clauses):
                row = squares[model.steps[b].edge].copy()
                add_scaled(row, squares[model.steps[a].edge], -1, prime)
                quadratic.insert(row, i)
                if i % 16 == 0:
                    checkpoint(deadline)
            rounds.append({'linear_rank': len(base.pivots), 'quadratic_rank': len(quadratic.pivots)})
            equal_classes = defaultdict(list)
            for i, pair in enumerate(named_pairs):
                if i % 64 == 0:
                    checkpoint(deadline)
                reduced = reduce_rows(quadratic, squares[pair].copy())
                if not reduced:
                    return {'status': 'UNSAT', 'initial_midpoints': len(initial), 'additions': additions,
                            'rounds': rounds, 'collision': pair, 'terms': relation(quadratic, squares, pair)}
                equal_classes[tuple(sorted(reduced.items()))].append(pair)
            before = len(additions)
            for group in equal_classes.values():
                if len(group) < 2:
                    continue
                neighbors = defaultdict(list)
                for a, b in group:
                    neighbors[a].append(b)
                    neighbors[b].append(a)
                for center, adjacent in sorted(neighbors.items()):
                    for a, b in combinations(sorted(adjacent), 2):
                        wedge = (a, center, b)
                        remaining = reduce_rows(base, wedge_row(wedge, prime))
                        if remaining:
                            left, right = tuple(sorted((a, center))), tuple(sorted((b, center)))
                            terms = relation(quadratic, squares, left, right)
                            additions.append({'wedge': wedge, 'terms': terms})
                            base.insert(remaining)
            if len(additions) == before:
                return {'status': 'OPEN', 'initial_midpoints': len(initial),
                        'additions': additions, 'rounds': rounds}
    except BudgetReached:
        return {'status': 'UNKNOWN', 'initial_midpoints': len(initial), 'rounds': rounds,
                'completed_additions': len(additions)}


def direct_square(form_a, form_b, scale, result):
    difference = Counter(form_a)
    difference.subtract(form_b)
    for a, x in difference.items():
        for b, y in difference.items():
            result[tuple(sorted((a, b)))] += scale * x * y


def check_projection(model, result, deadline=float('inf'), signed=()):
    prime = model.prime
    linear = Ascending(prime)
    initial = independent_wedges(model)
    assert result['initial_midpoints'] == len(initial)
    for x, y, z in initial:
        linear.insert({x: 1, y: -2, z: 1})
    for clause, sign in signed:
        linear.insert(independent_row(model, clause, sign))
    terms_checked = 0

    def compare(edge, other, terms):
        nonlocal terms_checked
        checkpoint(deadline)
        a, b = edge
        forms = {c: linear.reduce({c: 1}) for c in (*model.cards, model.start)}
        difference = Counter()
        direct_square(forms[a], forms[b], 1, difference)
        if other is not None:
            x, y = other
            direct_square(forms[x], forms[y], -1, difference)
        seen = set()
        for i, coefficient in terms:
            assert 0 <= i < len(model.clauses) and i not in seen and 0 < coefficient < prime
            seen.add(i)
            left, right = (model.steps[j] for j in model.clauses[i])
            direct_square(forms[right.current], forms[right.previous], -coefficient, difference)
            direct_square(forms[left.current], forms[left.previous], coefficient, difference)
            terms_checked += 1
        assert all(value % prime == 0 for value in difference.values())

    for step in result.get('additions', ()):
        a, center, b = step['wedge']
        assert len({a, center, b}) == 3 and {a, center, b} <= set(model.cards)
        compare((a, center), (b, center), step['terms'])
        linear.insert({a: 1, center: -2, b: 1})
    if result['status'] == 'UNSAT':
        a, b = result['collision']
        assert a != b and {a, b} <= set(model.cards)
        compare((a, b), None, result['terms'])
    return {'replayed_additions': len(result.get('additions', ())), 'replayed_terms': terms_checked}


def controls():
    started = process_time()
    counts = {}
    for prime in (3, 5):
        menu, possible, _ = literal_oracle(prime)
        hist = Counter()
        for (i, j), traces in possible.items():
            words = (menu[i], menu[j])
            for rows in sorted(traces):
                model = Model(words, rows, prime)
                result = project(model)
                other = rebuild(words, rows, prime)
                check_projection(other, result)
                eligible = chart_oracle(words, rows, prime)
                assert not eligible or result['status'] != 'UNSAT'
                hist[str(eligible) + '_' + result['status']] += 1
        counts[prime] = hist
    paths = {}
    for prime in (5, 7, 83):
        words = ((2, 0), (3, 0), (4, 1), (5, 1), (6, 1))
        rows = ((0, 1), (1, 2), (0, 2), (0, 3), (3, 1))
        model = Model(words, rows, prime)
        result = project(model)
        result['replay'] = check_projection(rebuild(words, rows, prime), result)
        assert result['status'] == ('OPEN' if prime == 5 else 'UNSAT')
        paths[prime] = result
    return {'tiny': counts, 'paths': paths, 'cpu_seconds': process_time() - started}


def run(name):
    start = process_time()
    names = ['', '_paths', '_short', '_sensitivity', '_integer']
    prior = sum(json.loads((RESULTS / f'{name}{suffix}.json').read_text())['cpu_seconds']
                for suffix in names if (RESULTS / f'{name}{suffix}.json').exists())
    primary, independent, graph, catalogue, _ = eye_models(name)
    results = []
    if name == 'january_50_5':
        budget = min(50, CATALOGUE_CPU - prior - 8)
        assert budget > 2
        result = project(primary, start + budget - 2)
        result['replay'] = check_projection(independent, result, start + budget - 1)
        results.append({'scope': [], 'projection': result})
    else:
        budget = min(95, CATALOGUE_CPU - prior - 8)
        _, csv = eye_inputs()
        source = replay_incidence(csv, catalogue, 'all', TARGET, False)
        masks = json.loads((RESULTS / f'{name}_sensitivity.json').read_text())
        patterns = tuple(masks['pattern_index'])
        for dropped, anchors, status, _, _ in masks['states']:
            if status != 'UNKNOWN':
                continue
            case = process_time()
            if case + 5 > start + budget:
                break
            kept = set(patterns) - {patterns[i] for i in dropped}
            words, links = incidence_words(independent.rows, source, kept, anchors)
            assert links.keys() <= graph.edges.keys()
            expected_links = {pair for pair, sources in graph.edges.items()
                              if any(s in kept and (not anchors or s[offset] != '.') for s, offset in sources)}
            main_words = union_words(primary.rows, expected_links)
            assert links.keys() == expected_links and words == main_words
            m = Model(main_words, primary.rows, primary.prime)
            other = rebuild(words, independent.rows, independent.prime)
            result = project(m, case + 4)
            result['replay'] = check_projection(other, result, case + 4.9)
            assert process_time() - case < 5
            results.append({'scope': dropped, 'projection': result})
    elapsed = process_time() - start
    assert elapsed < budget
    counts = Counter(entry['projection']['status'] for entry in results)
    save(f'{name}_quadratic', {'catalogue': name, 'counts': counts, 'results': results, 'cpu_seconds': elapsed})
    print(name, dict(counts), elapsed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', *RECIPES))
    name = parser.parse_args().stage
    if name == 'controls':
        save('quadratic_controls', controls())
    else:
        run(name)


if __name__ == '__main__':
    main()
