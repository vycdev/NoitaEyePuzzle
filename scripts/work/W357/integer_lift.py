"""Lift short F83 proofs to exact integers and try their even-order exceptions."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from random import Random
from time import process_time

from run357 import CATALOGUE_CPU, RESULTS, TARGET, eye_models, save
from commute_linear import Echelon
from replay import independent_row
from reset_graph import eye_inputs, replay_incidence
from short_proof import check_small_proof


EXTENDED = ('september_100_3', 'constructive_100_2')
SEED = 2026120535704


def row_at(model, origin):
    kind, *data = origin
    if kind == 'midpoint':
        a, b, c = data
        return {a: 1, b: -2, c: 1}
    clause, negative = data
    return independent_row(model, clause, negative)


def exact_sum(model, terms):
    combined = Counter()
    for origin, scale in terms:
        for column, coefficient in row_at(model, origin).items():
            combined[column] += scale * coefficient
    return {col: value for col, value in combined.items() if value}


def lifted_tree(model, proof):
    prime = model.prime
    low = prime // 2
    if proof[0] == 'split':
        _, clause, plus, minus = proof
        return ['split', clause, lifted_tree(model, plus), lifted_tree(model, minus)]
    _, (a, b), terms = proof
    for k in range(1, prime):
        lift = [(origin, (k * value + low) % prime - low) for origin, value in terms]
        if exact_sum(model, lift) == {a: k, b: -k}:
            return ['collision', [a, b], k, lift]
    return ['open', [a, b]]


def check_lift(model, original, lifted):
    if original[0] == 'split':
        assert lifted[:2] == original[:2]
        return [*check_lift(model, original[2], lifted[2]), *check_lift(model, original[3], lifted[3])]
    if lifted[0] == 'open':
        assert lifted[1] == original[1]
        return [None]
    assert lifted[0] == 'collision' and lifted[1] == original[1]
    a, b = lifted[1]
    k, terms = lifted[2:]
    assert 0 < k < model.prime
    sources = {tuple(origin) for origin, _ in original[2]}
    sums = [0] * (model.prime + 1)
    for source, value in terms:
        assert tuple(source) in sources and value != 0
        if source[0] == 'midpoint':
            _, x, y, z = source
            sums[x] += value
            sums[y] -= 2 * value
            sums[z] += value
        else:
            _, index, bit = source
            before, after = (model.steps[i] for i in model.clauses[index])
            weight = -value if bit else value
            sums[after.current] += value
            sums[after.previous] -= value
            sums[before.current] -= weight
            sums[before.previous] += weight
    assert {i: value for i, value in enumerate(sums) if value} == {a: k, b: -k}
    return [k]


def edges_from_links(model, links):
    readings = {(step.panel, step.time): (step.previous, step.current) for step in model.steps}
    return [(readings[a], readings[b]) for a, b in links]


def equation(left, right, negative):
    a, b = left
    x, y = right
    sign = -1 if negative else 1
    result = Counter()
    for c, coefficient in ((b, 1), (a, -1), (y, -sign), (x, sign)):
        result[c] += coefficient
    return result


def echelon(prime, rows, anchor):
    basis = Echelon(prime)
    for row in [{anchor: 1}, *rows]:
        reduced, _ = basis.reduce({c: value % prime for c, value in row.items() if value % prime})
        if set(reduced) == {-1}:
            return None
        basis.insert(reduced)
    return basis


def positions(basis, variables, rng=None):
    forms = {v: basis.reduce({v: 1})[0] for v in variables}
    free = sorted(set().union(*forms.values()) - {-1})
    given = {k: rng.randrange(basis.prime) if rng is not None else 0 for k in free}
    given[-1] = 1
    return {v: sum(given[k] * value for k, value in form.items()) % basis.prime for v, form in forms.items()}


def even_witness(model, links, modulus, deadline, rng):
    prime = modulus // 2
    steps = edges_from_links(model, links)
    variables = sorted({v for pair in steps for segment in pair for v in segment})
    names = [v for v in variables if v in model.cards]
    from commute_linear import checkpoint

    for signs in product((0, 1), repeat=len(steps)):
        checkpoint(deadline)
        rows = [equation(a, b, negative) for (a, b), negative in zip(steps, signs)]
        odd = echelon(prime, rows, names[0])
        assert odd is not None
        for _ in range(512):
            checkpoint(deadline)
            coords = positions(odd, variables, rng)
            collisions = [(a, b) for a, b in combinations(names, 2) if coords[a] == coords[b]]
            bit = echelon(2, [*rows, *({a: 1, b: -1, -1: -1} for a, b in collisions)], names[0])
            if bit is None:
                continue
            parity = positions(bit, variables)
            chart = {v: coords[v] + prime * ((parity[v] - coords[v]) % 2) for v in variables}
            start = chart.pop(model.start, 0)
            unused = iter(sorted(set(range(modulus)) - set(chart.values())))
            for card in model.cards:
                if card not in chart:
                    chart[card] = next(unused)
            return {'modulus': modulus, 'coordinates': chart, 'start': start, 'sign_vector': signs}
    return None


def check_even(model, links, witness):
    modulus, chart = witness['modulus'], witness['coordinates']
    assert set(chart) == set(model.cards) and len(set(chart.values())) == len(chart)
    all_sites = {**chart, model.start: witness['start']}
    assert all(0 <= v < modulus for v in all_sites.values())
    for (a, b), (x, y) in edges_from_links(model, links):
        displacement = (all_sites[a] - all_sites[b]) % modulus
        other = (all_sites[x] - all_sites[y]) % modulus
        assert min(displacement, (-displacement) % modulus) == min(other, (-other) % modulus)
    return {'distinct_names': len(chart), 'checked_links': len(links)}


def controls():
    from short_proof import controls as proof_controls
    from model import Model
    from replay import rebuild
    proof_data = proof_controls()
    words = ((2, 0), (3, 0), (4, 1), (5, 1), (6, 1))
    rows = ((0, 1), (1, 2), (0, 2), (0, 3), (3, 1))
    model = Model(words, rows, 7)
    other = rebuild(words, rows, 7)
    proof = proof_data['proof']['proof']
    lifted = lifted_tree(model, proof)
    qualified = check_lift(other, proof, lifted)
    # The F5 ratio control is known feasible, so its F7 exclusion cannot give
    # an unqualified certificate over all groups of odd order.
    assert None in qualified or any(k % 5 == 0 for k in qualified)
    even_words = ((2, 0), (3, 0), (4, 1), (5, 1))
    even_rows = ((0, 1), (1, 2), (0, 3), (3, 2))
    even = rebuild(even_words, even_rows, 5)
    links = [((0, 2), (1, 2)), ((2, 2), (3, 2))]
    chart = {'modulus': 86, 'coordinates': {0: 0, 1: 1, 2: 2, 3: 44}, 'start': 0}
    checked = check_even(even, links, chart)
    generated = even_witness(even, links, 86, float('inf'), Random(SEED))
    assert generated
    return {'F7_integer_multipliers': qualified, 'even_supplied': checked,
            'even_generated': check_even(even, links, generated)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', *EXTENDED))
    name = parser.parse_args().stage
    start = process_time()
    if name == 'controls':
        save('integer_controls', controls())
        return
    suffixes = ('', '_paths', '_short', '_sensitivity')
    prior = sum(json.loads((RESULTS / f'{name}{suffix}.json').read_text())['cpu_seconds']
                for suffix in suffixes if (RESULTS / f'{name}{suffix}.json').exists())
    budget = min(45, CATALOGUE_CPU - prior - 8)
    assert budget > 0
    primary, independent, _, catalogue, _ = eye_models(name)
    _, csv = eye_inputs()
    incidence = replay_incidence(csv, catalogue, 'all', TARGET, False)
    short = json.loads((RESULTS / f'{name}_short.json').read_text())['proof']
    short['links'] = [(tuple(a), tuple(b)) for a, b in short['links']]
    check_small_proof(independent, short, incidence.origins)
    lifted = lifted_tree(primary, short['proof'])
    multipliers = check_lift(independent, short['proof'], lifted)
    evens = {}
    if None not in multipliers and 2 in multipliers:
        from commute_linear import BudgetReached
        for modulus in (86, 166):
            try:
                witness = even_witness(primary, short['links'], modulus, start + budget - 1, Random(SEED + modulus))
                evens[modulus] = None if witness is None else {
                    'witness': witness, 'independent_replay': check_even(independent, short['links'], witness)}
            except BudgetReached:
                evens[modulus] = 'UNKNOWN'
    spent = process_time() - start
    assert spent < budget
    save(f'{name}_integer', {'multipliers': multipliers, 'proof': lifted, 'even_core': evens, 'cpu_seconds': spent})
    print(name, multipliers, {m: bool(w) for m, w in evens.items()}, spent)


if __name__ == '__main__':
    main()
