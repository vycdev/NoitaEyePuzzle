"""A deterministic optimal evaluation stencil with output error and erasure correction."""

import json
from random import Random
from time import perf_counter

from family import family_of, ridge_coefficients, separated_coefficients
from fixed_queries import axis_difference
from independent_replay import direct_table, symbolic_plant
from near_alternatives import planted_coefficients
from partial_replay import candidate_from_basis, reduce_rows
from screen import LEGAL, OUT, P, make_table


SEED = 20261253130
SCHEDULES = ((0, 0), (1, 0), (2, 0), (4, 1), (8, 3), (16, 5), (37, 1))
CUBE_ROOTS = {pow(t, 3, P): t for t in range(P)}


def ridge_restriction(a, b, c, d):
    return tuple(value % P for value in (a * b**3, 3 * a * b**2 * c, 3 * a * b * (c**2 + b),
                                         a * (c**3 + 6 * b * c) + d,
                                         3 * a * (c**2 + b), 3 * a * c, a))


def read_restriction(values):
    constant = values[3]
    separated = separated_coefficients(constant, values[4:], values[2::-1])
    if family_of(separated, P) == 'separated':
        return separated
    a = values[6]
    if not a:
        return None
    c = values[5] * pow(3 * a % P, -1, P) % P
    b = CUBE_ROOTS[values[0] * pow(a, -1, P) % P]
    d = (constant - a * (c**3 + 6 * b * c)) % P
    if b and ridge_restriction(a, b, c, d) == tuple(values):
        return ridge_coefficients(a, b, c, d, P)
    return None


def horner(coefficients, point):
    value = 0
    for coefficient in reversed(coefficients):
        value = (value * point + coefficient) % P
    return value


def poly_division(quotient_times_denominator, denominator):
    assert denominator[-1] == 1
    remainder = list(quotient_times_denominator)
    quotient = [0] * (len(remainder) - len(denominator) + 1)
    degree = len(denominator) - 1
    for i in reversed(range(len(quotient))):
        quotient[i] = remainder[i + degree]
        for j, value in enumerate(denominator):
            remainder[i + j] = (remainder[i + j] - quotient[i] * value) % P
    return None if any(remainder) else tuple(quotient)


def recover_word(cells, budget):
    if len(cells) < 7 + 2 * budget:
        raise ValueError('fewer than seven evaluations plus twice the error budget')
    equations = []
    for point, response in cells:
        transformed = response * pow(point, 3, P) % P
        powers = [1]
        for _ in range(budget + 6):
            powers.append(powers[-1] * point % P)
        equations.append((*powers, *(-transformed * value % P for value in powers[:budget]),
                          transformed * powers[budget] % P))
    width = 7 + 2 * budget
    basis, pivots, inconsistent = reduce_rows(equations, width, P)
    if inconsistent:
        return None
    particular = candidate_from_basis(basis, pivots, {}, width, P)
    numerator = particular[:budget + 7]
    locator = (*particular[budget + 7:], 1)
    polynomial = poly_division(numerator, locator)
    if polynomial is None:
        return None
    locations = [(i, (out - horner(polynomial, i) * pow(pow(i, 3, P), -1, P)) % P) for i, out in cells]
    changes = {i: error for i, error in locations if error}
    table = read_restriction(polynomial)
    if table is None or len(changes) > budget:
        return None
    assert all(horner(locator, i) == 0 for i in changes)
    return table, polynomial, changes, len(pivots)


def times_linear(polynomial, root):
    result = [0] * (len(polynomial) + 1)
    for i, value in enumerate(polynomial):
        result[i] = (result[i] - root * value) % P
        result[i + 1] = (result[i + 1] + value) % P
    return result


def lagrange_replay(good_cells):
    assert len(good_cells) == 7
    result = [0] * 7
    for coordinate, output in good_cells:
        basis = [1]
        denominator = 1
        for other, _ in good_cells:
            if other != coordinate:
                basis = times_linear(basis, other)
                denominator = (denominator * (coordinate - other)) % P
        factor = output * coordinate**3 * pow(denominator, -1, P) % P
        result = [(a + factor * b) % P for a, b in zip(result, basis)]
    return tuple(result)


def ridge_census():
    checked = 0
    for b in range(1, P):
        for c in range(P):
            restriction = ridge_restriction(1, b, c, 0)
            form = ridge_coefficients(1, b, c, 0, P)
            assert read_restriction(restriction) == form
            linear, quadratic, cubic = restriction[4:]
            assert (quadratic**2 - 3 * cubic * linear) % P == -9 * b % P
            for t in range(1, P):
                y = pow(t, -1, P)
                expected = t**3 * (t + b * y + c)**3 % P
                assert sum(value * t**i for i, value in enumerate(restriction)) % P == expected
                checked += 1
    return checked


def word_value(coefficients, point):
    column = pow(point, -1, P)
    return sum(coefficients[4 * i + j] * point**i * column**j for i in range(4) for j in range(4)) % P


def lower_bound_examples():
    receipts = []
    for e, r in SCHEDULES[1:]:
        points = list(range(1, 7 + 2 * e + r))
        retained = points[:7 + 2 * e - 1]
        agree = retained[:6]
        difference = [1]
        for root in agree:
            difference = times_linear(difference, root)
        xs, xt = axis_difference(*difference[4:], P)
        ys, yt = axis_difference(*difference[2::-1], P)
        first = separated_coefficients(difference[3], xs, ys)
        second = separated_coefficients(0, xt, yt)
        assert first != second and all(family_of(form, P) == 'separated' for form in (first, second))
        left, right = ([word_value(form, t) for t in retained] for form in (first, second))
        assert [t for t, a, b in zip(retained, left, right) if a == b] == agree
        word = [right[i] if 6 <= i < 6 + e else left[i] for i in range(len(retained))]
        distances = [sum(a != b for a, b in zip(word, output)) for output in (left, right)]
        assert distances == [e, e]
        receipts.append({'budget': (e, r), 'points': points, 'retained': retained, 'agreement': agree,
                         'forms': (first, second), 'ambiguous_word': word, 'distances': distances})
    return receipts


def audit_packet(rng, order, truth, clean_grid, budget, erasures, errors):
    requested = order[:7 + 2 * budget + erasures]
    removed = set(rng.sample(requested, erasures))
    retained = [point for point in requested if point not in removed]
    offsets = {point: rng.randrange(1, P) for point in rng.sample(retained, errors)}
    original = [(point, clean_grid[point][pow(point, -1, P)]) for point in retained]
    cells = [(point, (out + offsets.get(point, 0)) % P) for point, out in original]
    chosen, polynomial, found, rank = recover_word(cells, budget)
    reference = lagrange_replay([(p, out) for p, out in original if p not in offsets][:7])
    assert chosen == truth and polynomial == reference and found == offsets
    table = direct_table(chosen, P)
    assert all(len(set(line)) == P for axis in (table, zip(*table)) for line in axis)
    assert [(p, table[p][pow(p, -1, P)]) for p in retained] == original
    return {'error_budget': budget, 'erasures': sorted(removed), 'offsets': offsets, 'locator_rank': rank,
            'requested': requested}


def check_one_error_exhaustive(points, truth, table):
    word = [(t, table[t][pow(t, -1, P)]) for t in points]
    checks = 0
    for i, (t, out) in enumerate(word):
        for change in range(1, P):
            received = word.copy()
            received[i] = (t, (out + change) % P)
            chosen, _, found, _ = recover_word(received, 1)
            assert chosen == truth and found == {t: change}
            assert {v: (z - table[v][pow(v, -1, P)]) % P for v, z in received if z != table[v][pow(v, -1, P)]} == found
            checks += 1
    return checks


def main():
    start = perf_counter()
    ridge_checks = ridge_census()
    rng = Random(SEED)
    records = []
    for group in range(16):
        law = (*LEGAL, 'linear_sum')[group // 4]
        axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
        order = rng.sample(range(1, P), P - 1)
        plant = make_table(law, axes, None, P)
        assert plant == symbolic_plant(law, axes, None, P)
        truth = planted_coefficients(plant)
        packets = [audit_packet(rng, order, truth, plant, e, r, errors)
                   for e, r in SCHEDULES for errors in (e, e // 2)]
        exhaustive = check_one_error_exhaustive(order[:9], truth, plant) if group % 4 == 0 else 0
        records.append({'group': group + 1, 'law': law, 'axes': axes, 'cases': packets,
                        'exhaustive_single_errors': exhaustive})
    receipt = {'seconds': perf_counter() - start, 'seed': SEED, 'ridge_evaluations': ridge_checks,
               'benchmark_packets': sum(len(record['cases']) for record in records),
               'exhaustive_single_errors': sum(record['exhaustive_single_errors'] for record in records),
               'short_budget_ambiguities': lower_bound_examples(), 'records': records}
    (OUT / 'hyperbola.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in receipt.items() if key not in ('short_budget_ambiguities', 'records')}, indent=2))


if __name__ == '__main__':
    main()
