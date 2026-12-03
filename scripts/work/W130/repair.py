"""A 12-cell stencil that corrects one output error in a cubic Latin table."""

from itertools import combinations
import json
from math import comb
from random import Random
from time import perf_counter

from algebra import solve
from family import family_of
from independent_replay import direct_table, symbolic_plant
from near_alternatives import planted_coefficients
from partial_replay import candidate_from_basis, reduce_rows
from screen import LEGAL, OUT, P, make_table


SEED = 20261223130
EXPONENTS = tuple((i, j) for i in range(4) for j in range(4 - i))
ENCODED_TERMS = tuple(4 * i + j for i, j in EXPONENTS)


def design_rows(points):
    return [tuple(x**i * y**j % P for i, j in EXPONENTS) for x, y in points]


def primary_rank(matrix):
    return solve([(*row, 0) for row in matrix], len(EXPONENTS), P)[0]


def choose_stencil(rng):
    for attempt in range(1, 257):
        points = list(zip(rng.sample(range(P), 12), rng.sample(range(P), 12)))
        matrix = design_rows(points)
        if all(primary_rank(rows) == 10 for rows in combinations(matrix, 10)):
            for rows in combinations(matrix, 10):
                _, pivots, inconsistent = reduce_rows([(*row, 0) for row in rows], 10, P)
                assert len(pivots) == 10 and not inconsistent
            return attempt, points, matrix
    raise RuntimeError('256 trials exhausted without a certified stencil')


def first_ten_weights(matrix, target):
    rank, weights, inconsistent = solve([(*row, coefficient) for row, coefficient in zip(zip(*matrix[:10]), target)],
                                       10, P)
    assert rank == 10 and not inconsistent
    return weights


def code_matrices(design):
    parity = []
    for i, row in enumerate(design[10:]):
        weights = first_ten_weights(design, row)
        parity.append([*(-value % P for value in weights), int(i == 0), int(i == 1)])
    inverse = [first_ten_weights(design, tuple(int(i == j) for j in range(10))) for i in range(10)]
    return inverse, tuple(zip(*parity))


def project(pair):
    first, second = pair
    if first:
        return second * pow(first, -1, P) % P
    return P if second else None


def coefficients(word, inverse):
    result = [0] * 16
    for destination, coefficients_weights in zip(ENCODED_TERMS, inverse):
        result[destination] = sum(a * b for a, b in zip(coefficients_weights, word)) % P
    return tuple(result)


def syndrome(word, columns):
    return tuple(sum(value * column[i] for value, column in zip(word, columns)) % P for i in range(2))


def decode(word, inverse, columns, directions):
    difference = syndrome(word, columns)
    error = None
    if difference != (0, 0):
        location = directions.get(project(difference))
        if location is None:
            return None, None, None
        component = 0 if columns[location][0] else 1
        delta = difference[component] * pow(columns[location][component], -1, P) % P
        word = word.copy()
        word[location] = (word[location] - delta) % P
        error = (location, delta)
        assert syndrome(word, columns) == (0, 0)
    candidate = coefficients(word, inverse)
    return (candidate, error, word) if family_of(candidate, P) else (None, None, None)


def exhaustive_two_error_syndromes(columns, directions):
    accepted = 0
    for i, j in combinations(range(12), 2):
        for a in range(1, P):
            for b in range(1, P):
                result = tuple((a * u + b * v) % P for u, v in zip(columns[i], columns[j]))
                assert result != (0, 0)
                position = directions.get(project(result))
                assert position not in (i, j)
                accepted += position is not None
    return accepted


def triple_neighbors(columns, inverse, design):
    for i, j, k in combinations(range(12), 3):
        a, b = columns[i]
        c, d = columns[j]
        e, f = columns[k]
        inv = pow((a * d - b * c) % P, -1, P)
        error = [0] * 12
        error[i], error[j], error[k] = (c * f - e * d) * inv % P, (b * e - a * f) * inv % P, 1
        assert error[i] and error[j] and syndrome(error, columns) == (0, 0)
        diff = coefficients(error, inverse)
        assert [sum(design[r][t] * diff[j] for t, j in enumerate(ENCODED_TERMS)) % P
                for r in range(12)] == error
        yield (i, j, k), error, diff


def audit_plant(points, design, inverse, columns, directions, neighbors, law, axes):
    plant = make_table(law, axes, None, P)
    assert plant == symbolic_plant(law, axes, None, P)
    truth = planted_coefficients(plant)
    word = [plant[x][y] for x, y in points]
    basis, pivots, inconsistent = reduce_rows([(*row, value) for row, value in zip(design, word)], 10, P)
    assert len(pivots) == 10 and not inconsistent
    independent = candidate_from_basis(basis, pivots, {}, 10, P)
    assert independent == [truth[j] for j in ENCODED_TERMS]
    assert decode(word, inverse, columns, directions) == (truth, None, word)
    full_replay = direct_table(truth, P)
    assert full_replay == plant
    assert all(len(set(line)) == P for axis in (full_replay, zip(*full_replay)) for line in axis)
    for i in range(12):
        for delta in range(1, P):
            changed = word.copy()
            changed[i] = (changed[i] + delta) % P
            assert decode(changed, inverse, columns, directions) == (truth, (i, delta), word)

    legal_neighbors = []
    for affected, error, difference in neighbors:
        for scale in range(1, P):
            other = tuple((a + scale * b) % P for a, b in zip(truth, difference))
            if not family_of(other, P):
                continue
            legal_neighbors.append((affected, scale, other))
            for i, j in combinations(affected, 2):
                changed = word.copy()
                for location in (i, j):
                    changed[location] = (changed[location] + scale * error[location]) % P
                assert decode(changed, inverse, columns, directions)[0] == other
    return {'law': law, 'axes': axes, 'coefficients': truth, 'word': word, 'single_repairs': 12 * (P - 1),
            'legal_weight_three_neighbors': legal_neighbors, 'double_false_repairs': 3 * len(legal_neighbors)}


def main():
    start = perf_counter()
    rng = Random(SEED)
    stencils = []
    for _ in range(4):
        attempts, points, design = choose_stencil(rng)
        inverse, columns = code_matrices(design)
        directions = {project(column): i for i, column in enumerate(columns)}
        assert None not in directions and len(directions) == 12
        ambient = exhaustive_two_error_syndromes(columns, directions)
        neighbors = list(triple_neighbors(columns, inverse, design))
        assert ambient == 3 * len(neighbors) * (P - 1)
        plants = []
        for law in (*LEGAL, 'linear_sum'):
            axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
            plants.append(audit_plant(points, design, inverse, columns, directions, neighbors, law, axes))
        stencils.append({'attempts': attempts, 'points': points, 'parity_columns': columns, 'minor_checks': comb(12, 10),
                         'ambient_double_menu': comb(12, 2) * (P - 1)**2,
                         'ambient_false_repairs': ambient, 'neighbors_per_plant': len(neighbors) * (P - 1),
                         'plants': plants})
    result = {'seconds': perf_counter() - start, 'seed': SEED, 'stencils': stencils,
              'double_false_repairs': sum(plant['double_false_repairs'] for item in stencils for plant in item['plants']),
              'single_repairs': sum(plant['single_repairs'] for item in stencils for plant in item['plants'])}
    (OUT / 'repair.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in result.items() if key != 'stencils'}, indent=2))


if __name__ == '__main__':
    main()
