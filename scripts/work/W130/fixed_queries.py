"""Certify an optimal fixed stencil for the cubic Latin family."""

from collections import Counter
from itertools import combinations, product
import json
from random import Random
from time import perf_counter

from algebra import is_perm_poly, solve
from family import separated_coefficients
from independent_replay import direct_slice
from partial import cube_values
from partial_replay import candidate_from_basis, reduce_rows
from screen import OUT, P


SEED = 20261233130


def axis_difference(c, b, a, p):
    if a:
        h = b * pow(3 * a % p, -1, p) % p
        slope = (3 * a * h * h - c) % p
        if slope:
            return (3 * a * h * h % p, b, a), (slope, 0, 0)
        old = 1 if a != p - 1 else 2
        new = (a + old) % p
        return (3 * new * h * h % p, 3 * new * h % p, new), (3 * old * h * h % p, 3 * old * h % p, old)
    if b:
        delta, total = b * pow(3, -1, p) % p, c * pow(b, -1, p) % p
        u, v = (total + delta) * pow(2, -1, p) % p, (total - delta) * pow(2, -1, p) % p
        return (3 * u * u % p, 3 * u % p, 1), (3 * v * v % p, 3 * v % p, 1)
    old = 1 if c != p - 1 else 2
    return ((c + old) % p, 0, 0), (old, 0, 0)


def difference_oracles():
    for wanted in product(range(P), repeat=3):
        first, second = axis_difference(*wanted, P)
        assert is_perm_poly((0, *first), P) and is_perm_poly((0, *second), P)
        assert tuple((a - b) % P for a, b in zip(first, second)) == wanted
    tiny = 11
    allowed = [triple for triple in product(range(tiny), repeat=3)
               if len(set(direct_slice((0, *triple), tiny))) == tiny]
    differences = {tuple((a - b) % tiny for a, b in zip(left, right)) for left, right in product(allowed, repeat=2)}
    assert len(differences) == tiny**3
    return {'field83_triples': P**3, 'field11_permutations': len(allowed), 'field11_differences': len(differences)}


def separated_row(x, y):
    return (1, x, x * x % P, x**3 % P, y, y * y % P, y**3 % P)


def inverse_of(rows, independent=False):
    transposed = tuple(zip(*rows))
    if independent:
        inverse = []
        for i in range(7):
            basis, pivots, inconsistent = reduce_rows([(*row, int(i == j)) for j, row in enumerate(transposed)], 7, P)
            if len(pivots) < 7 or inconsistent:
                return None
            inverse.append(tuple(candidate_from_basis(basis, pivots, {}, 7, P)))
        return tuple(inverse)
    inverse = []
    for i in range(7):
        rank, weights, inconsistent = solve([(*row, int(i == j)) for j, row in enumerate(transposed)], 7, P)
        if rank < 7 or inconsistent:
            return None
        inverse.append(tuple(weights))
    return tuple(inverse)


def prepare_separated(points, independent=False):
    rows = tuple(separated_row(x, y) for x, y in points)
    for selected in combinations(range(len(rows)), 7):
        inverse = inverse_of([rows[i] for i in selected], independent)
        if inverse is not None:
            extra = tuple(i for i in range(len(rows)) if i not in selected)
            return selected, inverse, tuple((i, rows[i]) for i in extra)
    return None


def apply_separated(prepared, outputs):
    selected, inverse, extra = prepared
    values = tuple(outputs[i] for i in selected)
    coefficients = tuple(sum(a * b for a, b in zip(row, values)) % P for row in inverse)
    if any(sum(a * b for a, b in zip(row, coefficients)) % P != outputs[i] for i, row in extra):
        return None
    return coefficients


def separated_legal(polynomial, independent=False):
    if polynomial is None:
        return False
    slices = ((0, *polynomial[1:4]), (0, *polynomial[4:]))
    if independent:
        return all(len(set(direct_slice(coefficients, P))) == P for coefficients in slices)
    return all(is_perm_poly(coefficients, P) for coefficients in slices)


def signature(outputs):
    start = outputs[0]
    denominator = next(((out - start) % P for out in outputs[1:] if out != start), None)
    if denominator is None:
        return None
    inv = pow(denominator, -1, P)
    return tuple((out - start) * inv % P for out in outputs)


def ridge_words(points, independent=False):
    cube = cube_values(P)
    for b in range(1, P):
        projections = tuple(x + b * y for x, y in points)
        for c in range(P):
            if independent:
                yield b, c, tuple((u + c)**3 % P for u in projections)
            else:
                yield b, c, tuple(cube[(u + c) % P] for u in projections)


def stencil_certificate(points, independent=False):
    prepared = prepare_separated(points, independent)
    if prepared is None:
        return {'valid': False, 'rank_below_seven': True}
    seen = {}
    collisions = Counter({'constant': 0, 'ridge_vs_ridge': 0, 'ridge_vs_separated': 0})
    witnesses = {}
    for b, c, word in ridge_words(points, independent):
        key = signature(word)
        if key is None:
            collisions['constant'] += 1
            witnesses.setdefault('constant', (b, c))
        elif key in seen:
            collisions['ridge_vs_ridge'] += 1
            witnesses.setdefault('ridge_vs_ridge', (seen[key], (b, c), key))
        else:
            seen[key] = (b, c)
        polynomial = apply_separated(prepared, word)
        if separated_legal(polynomial, independent):
            collisions['ridge_vs_separated'] += 1
            witnesses.setdefault('ridge_vs_separated', (b, c, polynomial, word))
    return {'valid': not any(collisions.values()), 'rank_below_seven': False,
            'collisions': dict(collisions), 'first_witnesses': witnesses, 'distinct_nonconstant_signatures': len(seen)}


def deficiency_witness(points):
    rows = [(*separated_row(x, y), 0) for x, y in points]
    basis, pivots, inconsistent = reduce_rows(rows, 7, P)
    assert len(pivots) < 7 and not inconsistent
    free = next(i for i in range(7) if i not in pivots)
    d, *tail = candidate_from_basis(basis, pivots, {free: 1}, 7, P)
    ax, bx = axis_difference(*tail[:3], P)
    ay, by = axis_difference(*tail[3:], P)
    first, second = (separated_coefficients(d, ax, ay), separated_coefficients(0, bx, by))
    assert first != second
    values = [tuple(sum(f[4 * i + j] * x**i * y**j for i in range(4) for j in range(4)) % P for x, y in points)
              for f in (first, second)]
    assert values[0] == values[1]
    return {'points': points, 'rank': len(pivots), 'coefficients': [first, second], 'word': values[0]}


def main():
    start = perf_counter()
    differences = difference_oracles()
    rng = Random(SEED)
    audit = None
    records = []
    for trial in range(1, 129):
        points = list(zip(rng.sample(range(P), 7), rng.sample(range(P), 7)))
        certificate = stencil_certificate(points)
        records.append({'trial': trial, 'points': points, 'certificate': certificate})
        if certificate['valid']:
            audit = stencil_certificate(points, independent=True)
            assert audit == certificate
            break
    controls = {'single_row': deficiency_witness([(0, y) for y in range(7)])}
    if audit is not None:
        controls['six_cell'] = deficiency_witness(records[-1]['points'][:6])
    receipt = {'seconds': perf_counter() - start, 'seed': SEED, 'qualified': audit is not None,
               'difference_oracles': differences, 'attempts': len(records), 'records': records,
               'independent': audit, 'controls': controls}
    (OUT / 'fixed_queries.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in receipt.items() if key not in ('records', 'controls')}, indent=2))


if __name__ == '__main__':
    main()
