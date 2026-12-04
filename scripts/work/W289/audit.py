"""Independently verify every sealed chart decision and forecast."""

import argparse
from collections import Counter
from time import process_time

from protocol import BULK, DOSES, FIT, HELD, P, RESULTS, charts, read_json, write_json
from independent_replay import direct_table
from partial_replay import candidate_from_basis, reduce_rows


def exact_prefix_dependencies(cells, p):
    """Solve each dependent row as a combination of earlier basis rows."""
    basis = []
    dependencies = []
    for i, (x, y) in enumerate(cells):
        row = tuple(x**a * y**b % p for a in range(4) for b in range(4))
        equations = [tuple(entry[j] for _, entry in basis) + (value,)
                     for j, value in enumerate(row)]
        reduced, pivots, inconsistent = reduce_rows(equations, len(basis), p)
        assert len(pivots) == len(basis)
        if inconsistent:
            basis.append((i, row))
        else:
            solution = candidate_from_basis(reduced, pivots, {}, len(basis), p)
            dependencies.append((i, tuple((position, a) for (position, _), a in zip(basis, solution) if a)))
    return len(basis), dependencies


def prefix_witness(dependencies, word, p):
    for i, support in dependencies:
        expected = sum(a * word[position] for position, a in support) % p
        if expected != word[i]:
            return [i, expected, word[i]]
    return None


def interpolation_basis(nodes, p):
    result = []
    for t in nodes:
        polynomial = [1]
        scale = 1
        for other in nodes:
            if other == t:
                continue
            polynomial = [a - other * b for a, b in zip([0, *polynomial], [*polynomial, 0])]
            scale = scale * (t - other) % p
        result.append(tuple(c * pow(scale, -1, p) % p for c in polynomial))
    return tuple(zip(*result))


def apply(rows, values, p):
    return tuple(sum(a * b for a, b in zip(row, values)) % p for row in rows)


def curve_coefficients(word, dose):
    matrix = interpolation_basis(tuple(range(1, 8)), P)
    power_series = []
    for curve in range(dose):
        start = 9 * curve
        values = tuple(t**3 * word[start + t - 1] % P for t in range(1, 10))
        polynomial = apply(matrix, values[:7], P)
        assert values == tuple(sum(a * t**i for i, a in enumerate(polynomial)) % P for t in range(1, 10))
        power_series.append(polynomial)

    coefficients = [0] * 16
    for degree in range(-3, 4):
        pairs = [(i, j) for j in range(4) for i in range(4) if i - j == degree]
        first_j = pairs[0][1]
        width = min(dose, len(pairs))
        values = tuple(series[degree + 3] * pow(s, -first_j, P) % P
                       for s, series in enumerate(power_series, 1))
        polynomial = apply(interpolation_basis(tuple(range(1, width + 1)), P), values[:width], P)
        assert values == tuple(sum(a * s**j for j, a in enumerate(polynomial)) % P for s in range(1, dose + 1))
        for (i, j), value in zip(pairs, polynomial):
            coefficients[4 * i + j] = value
    return tuple(coefficients), power_series[0]


def direct_polynomial(coefficients, x, y, p):
    return sum(value * x**i * y**j for (i, j), value in
               zip(((i, j) for i in range(4) for j in range(4)), coefficients)) % p


def direct_ridge(gain, slope, shift, offset):
    polynomial = {(0, 0): gain}
    for _ in range(3):
        product = Counter()
        for (i, j), value in polynomial.items():
            product[i + 1, j] += value
            product[i, j + 1] += slope * value
            product[i, j] += shift * value
        polynomial = product
    polynomial[0, 0] += offset
    return tuple(polynomial[i, j] % P for i in range(4) for j in range(4))


def legal_first_curve(polynomial, word):
    d = polynomial[3]
    coefficients = [0] * 16
    coefficients[:4] = d, *polynomial[2::-1]
    coefficients[4], coefficients[8], coefficients[12] = polynomial[4:]
    legal = []
    if all(len({sum(value * t**i for i, value in enumerate(axis)) % P for t in range(P)}) == P
           for axis in (coefficients[:4], coefficients[::4])):
        legal.append(tuple(coefficients))

    gain = polynomial[6]
    if gain:
        shift = polynomial[5] * pow(3 * gain, -1, P) % P
        for slope in range(1, P):
            if gain * slope**3 % P != polynomial[0]:
                continue
            x, y = FIT[0]
            offset = (word[0] - gain * (x + slope * y + shift)**3) % P
            if all((gain * (x + slope * y + shift)**3 + offset) % P == z
                   for (x, y), z in zip(FIT[:9], word)):
                legal.append(direct_ridge(gain, slope, shift, offset))
    assert len(legal) <= 1
    return legal[0] if legal else None


def first_repeat(table):
    for axis, lines in (('row', table), ('column', tuple(zip(*table)))):
        for coordinate, line in enumerate(lines):
            previous = set()
            for j, value in enumerate(line):
                if value in previous:
                    return [axis, coordinate, line.index(value), j, value]
                previous.add(value)
    return None


def independent_projection(word, p):
    groups = {}
    identity = list(range(p))
    for k, swap in enumerate(charts(p)):
        naming = identity.copy()
        if swap:
            a, b = swap
            naming[a], naming[b] = b, a
        projected = tuple(naming[z] for z in word)
        groups.setdefault(projected, []).append(k)
    return groups


def audit_case(case, dose, sealed, specification):
    cells = FIT[:9 * dose]
    exact_rank, dependencies = specification
    assert exact_rank == sealed['rank']
    expected = {}
    counts = Counter()
    table_cells = 0
    proofs = {index: (status, data) for index, status, data in sealed['certificates']}
    assert len(proofs) == len(sealed['certificates'])
    survivors = {tuple(tuple(row) for row in item['table']): item for item in sealed['survivors']}
    assert len(survivors) == len(sealed['survivors'])
    for word, indices in independent_projection(case['labels'][:len(cells)], P).items():
        status, data = proofs.pop(indices[0])
        witness = prefix_witness(dependencies, word, P)
        counts[status] += len(indices)
        if witness:
            assert status == 'ambient_contradiction' and data == witness
            continue
        coefficients, polynomial = curve_coefficients(word, dose)
        if exact_rank != 16:
            coefficients = legal_first_curve(polynomial, word)
            if coefficients is None:
                assert status == 'no_extension' and data == list(polynomial)
                continue
        mismatch = next(([i, value, z] for i, ((x, y), z) in enumerate(zip(cells, word))
                         if (value := direct_polynomial(coefficients, x, y, P)) != z), None)
        if mismatch:
            assert status == 'fitted_contradiction' and data == [list(coefficients), *mismatch]
            continue
        table = tuple(tuple(row) for row in direct_table(coefficients, P))
        collision = first_repeat(table)
        if collision:
            assert status == 'illegal_table' and data == [list(coefficients), collision]
            continue
        assert status == 'accepted' and data == list(coefficients)
        forecast = tuple(table[x][y] for x, y in HELD)
        candidate = survivors[table]
        assert list(forecast) == candidate['normalized_forecast'] and data == candidate['coefficients']
        if table not in expected:
            expected[table] = {}
            table_cells += P**2
        for index in indices:
            correction = {a: b for a, b in zip(charts(P)[index], reversed(charts(P)[index]))}
            expected[table][index] = [correction.get(z, z) for z in forecast]
    assert not proofs and counts == sealed['outcomes']
    assert expected.keys() == survivors.keys()
    for table, forecasts in expected.items():
        pairs = survivors[table]['chart_forecasts']
        assert len(forecasts) == len(pairs) and dict(pairs) == forecasts
    return counts, len(sealed['certificates']), table_cells


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('fitted_hash')
    parser.add_argument('seal_hash')
    args = parser.parse_args()
    start = process_time()
    public = read_json(BULK / 'fitted.json', args.fitted_hash)
    seal = read_json(BULK / 'sealed.json', args.seal_hash)
    assert seal['fitted_hash'] == args.fitted_hash and seal['answer_hash'] == public['answer_hash']
    assert len(public['tickets']) == len(seal['tickets'])
    specifications = {dose: exact_prefix_dependencies(FIT[:9 * dose], P) for dose in DOSES}
    assert [rank for rank, _ in specifications.values()] == [7, 12, 16]
    assert len(set(FIT + HELD)) == 48
    totals = {dose: Counter() for dose in DOSES}
    certificates = table_cells = capped = 0
    for ticket, reported in zip(public['tickets'], seal['tickets']):
        capped += reported['capped']
        if not reported['capped']:
            assert len(ticket) == len(reported['cases'])
        for case in ticket:
            sealed_cases = reported['cases'].get(case['id'], {})
            if not reported['capped']:
                assert set(sealed_cases) == {'1', '2', '4'}
            for dose in DOSES:
                if str(dose) not in sealed_cases:
                    continue
                count, checks, cells = audit_case(case, dose, sealed_cases[str(dose)], specifications[dose])
                totals[dose].update(count)
                certificates += checks
                table_cells += cells
    summary = {'fitted_hash': args.fitted_hash, 'seal_hash': args.seal_hash, 'capped': capped,
               'ranks': {k: rank for k, (rank, _) in specifications.items()},
               'outcomes': totals, 'projected_words_verified': certificates,
               'accepted_table_cells_verified': table_cells, 'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(RESULTS / 'audit.json', summary)
    print(f'audit {digest}  {certificates} words  {table_cells} accepted table cells')


if __name__ == '__main__':
    main()
