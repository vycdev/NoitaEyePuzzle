"""Check homogeneous degree-three consequences without a fitted chart."""

import argparse
from collections import Counter
from itertools import combinations
import json
from time import process_time

from run357 import CATALOGUE_CPU, RESULTS, eye_models, save
from commute_linear import BudgetReached, Echelon, add_scaled, checkpoint
from geometry import independent_wedges, wedge_row
from model import Model
from quadratic import direct_square, reduce_rows, square
from replay import Ascending, rebuild
from w357_controls import chart_oracle, literal_oracle


def times_linear(quadratic, linear, prime):
    n = prime + 1
    result = {}
    for key, coefficient in quadratic.items():
        a, b = divmod(key, n)
        for c, value in linear.items():
            x, y, z = sorted((a, b, c))
            index = (x * n + y) * n + z
            new = (result.get(index, 0) + coefficient * value) % prime
            if new:
                result[index] = new
            else:
                result.pop(index, None)
    return result


def degree_three(model, extra, deadline=float('inf')):
    prime = model.prime
    base = Echelon(prime)
    for wedge in (*independent_wedges(model), *extra):
        base.insert(wedge_row(wedge, prime))
    cards = model.cards
    variables = (*cards, model.start)
    forms = {v: base.reduce({v: 1})[0] for v in variables}
    factor = forms[cards[0]].copy()
    add_scaled(factor, forms[cards[1]], -1, prime)
    free = sorted(set().union(*forms.values()))
    degree_two, degree_three = Echelon(prime), Echelon(prime)
    generators, products, queries = [], 0, 0
    try:
        for a, b in model.clauses:
            left, right = model.steps[a].edge, model.steps[b].edge
            row = square(*right, forms, prime)
            add_scaled(row, square(*left, forms, prime), -1, prime)
            remainder = reduce_rows(degree_two, row.copy())
            if remainder:
                generators.append(row)
                degree_two.insert(remainder)
        for row in generators:
            for variable in free:
                checkpoint(deadline)
                degree_three.insert(times_linear(row, {variable: 1}, prime))
                products += 1
        for pair in combinations(cards, 2):
            checkpoint(deadline)
            query = times_linear(square(*pair, forms, prime), factor, prime)
            queries += 1
            if not reduce_rows(degree_three, query):
                return {'status': 'UNSAT', 'collision': pair, 'products': products,
                        'rank': len(degree_three.pivots), 'queries': queries}
        return {'status': 'OPEN', 'products': products, 'rank': len(degree_three.pivots), 'queries': queries}
    except BudgetReached:
        return {'status': 'UNKNOWN', 'products': products, 'rank': len(degree_three.pivots), 'queries': queries}


class PolynomialBasis:
    """Independent lexicographically ascending reduction on tuple monomials."""

    def __init__(self, prime):
        self.prime, self.basis = prime, {}

    def remainder(self, values):
        prime = self.prime
        row = {m: a % prime for m, a in values.items() if a % prime}
        remainder = {}
        while row:
            lead = min(row)
            pivot = self.basis.get(lead)
            if pivot is None:
                remainder[lead] = row.pop(lead)
                continue
            scale = row[lead]
            for monomial, factor in pivot.items():
                updated = (row.get(monomial, 0) - scale * factor) % prime
                if updated:
                    row[monomial] = updated
                else:
                    row.pop(monomial, None)
        return remainder

    def insert(self, row):
        r = self.remainder(row)
        if r:
            lead = min(r)
            normal = pow(r[lead], -1, self.prime)
            self.basis[lead] = {m: a * normal % self.prime for m, a in r.items()}


def cubic_replay(model, extra, result, deadline=float('inf')):
    assert result['status'] == 'UNSAT'
    left, right = result['collision']
    assert left < right and left in model.cards and right in model.cards
    prime = model.prime
    variables = (*model.cards, model.start)
    linear = Ascending(prime)
    for a, b, c in (*independent_wedges(model), *extra):
        linear.insert({a: 1, b: -2, c: 1})
    forms = {c: linear.reduce({c: 1}) for c in variables}
    free = sorted(set().union(*forms.values()), reverse=True)
    algebra = PolynomialBasis(prime)
    for i, j in reversed(model.clauses):
        a, b = model.steps[i], model.steps[j]
        original = Counter()
        direct_square(forms[a.previous], forms[a.current], 1, original)
        direct_square(forms[b.previous], forms[b.current], -1, original)
        for key in free:
            checkpoint(deadline)
            algebra.insert({tuple(sorted((*monomial, key))): coefficient for monomial, coefficient in original.items()})
    assert len(algebra.basis) == result['rank']
    query = Counter()
    direct_square(forms[left], forms[right], 1, query)
    anchor = forms[model.cards[0]].copy()
    for name, coefficient in forms[model.cards[1]].items():
        anchor[name] = anchor.get(name, 0) - coefficient
    expanded = Counter()
    for term, value in query.items():
        for name, coefficient in anchor.items():
            expanded[tuple(sorted((*term, name)))] += value * coefficient
    assert not algebra.remainder(expanded)
    return {'rank': len(algebra.basis), 'replayed_collision': result['collision']}


def controls():
    started = process_time()
    count = Counter()
    for prime in (3, 5):
        menu, possible, _ = literal_oracle(prime)
        for i, j in sorted(possible)[::7]:
            words = (menu[i], menu[j])
            for rows in sorted(possible[i, j])[::3]:
                result = degree_three(Model(words, rows, prime), ())
                expected = chart_oracle(words, rows, prime)
                if result['status'] == 'UNSAT':
                    assert not expected
                    cubic_replay(rebuild(words, rows, prime), (), result)
                count[f'{prime}_{expected}_{result["status"]}'] += 1
    for prime in (5, 7, 83):
        words = ((2, 0), (3, 0), (4, 1), (5, 1), (6, 1))
        rows = ((0, 1), (1, 2), (0, 2), (0, 3), (3, 1))
        result = degree_three(Model(words, rows, prime), ())
        assert result['status'] == ('OPEN' if prime == 5 else 'UNSAT')
        if prime != 5:
            cubic_replay(rebuild(words, rows, prime), (), result)
    return {'tiny': count, 'cpu_seconds': process_time() - started}


def run():
    name = 'january_50_5'
    start = process_time()
    receipts = [json.loads((RESULTS / f'{name}{suffix}.json').read_text())
                for suffix in ('', '_paths', '_quadratic')]
    prior = sum(record['cpu_seconds'] for record in receipts)
    budget = min(54, CATALOGUE_CPU - prior - 8)
    assert budget > 15
    extra = [step['wedge'] for step in receipts[-1]['results'][0]['projection']['additions']]
    primary, independent, _, _, _ = eye_models(name)
    result = degree_three(primary, extra, start + budget - 14)
    if result['status'] == 'UNSAT':
        try:
            result['replay'] = cubic_replay(independent, extra, result, start + budget - 1)
        except BudgetReached:
            result['unreplayed_status'] = result['status']
            result['status'] = 'UNKNOWN'
    total = process_time() - start
    assert total < budget
    save(f'{name}_cubic', {'catalogue': name, 'projection': result, 'cpu_seconds': total})
    print(name, result, total)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'january_50_5'))
    if parser.parse_args().stage == 'controls':
        save('cubic_controls', controls())
    else:
        run()


if __name__ == '__main__':
    main()
