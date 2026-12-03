"""Closed forms and an independent exhaustive F11 census."""

from collections import Counter
from itertools import product
import json
from math import comb
from time import perf_counter

from algebra import evaluate, is_perm_poly
from independent_replay import direct_slice, slice_coefficients
from screen import OUT, P


def ridge_coefficients(a, b, c, d, p):
    result = [0] * 16
    for i in range(4):
        for j in range(4 - i):
            result[4 * i + j] = a * comb(3, i) * comb(3 - i, j) * b**j * c**(3 - i - j) % p
    result[0] = (result[0] + d) % p
    return tuple(result)


def separated_coefficients(constant, x_coefficients, y_coefficients):
    result = [0] * 16
    result[:4] = constant, *y_coefficients
    result[4], result[8], result[12] = x_coefficients
    return tuple(result)


def family_of(coefficients, p):
    if not any(coefficients[4 * i + j] for i in range(1, 4) for j in range(1, 4)):
        if is_perm_poly(coefficients[::4], p) and is_perm_poly(coefficients[:4], p):
            return 'separated'
    else:
        a = coefficients[12]
        if a:
            inverse = pow(3 * a % p, -1, p)
            b, c = coefficients[9] * inverse % p, coefficients[8] * inverse % p
            d = (coefficients[0] - a * c**3) % p
            if b and tuple(coefficients) == ridge_coefficients(a, b, c, d, p):
                return 'ridge'
    return None


def monic_polynomials(p):
    for degree in range(4):
        for lower in product(range(p), repeat=degree):
            yield (*lower, 1)


def multiply(first, second, p):
    result = [0] * (len(first) + len(second) - 1)
    for i, a in enumerate(first):
        for j, b in enumerate(second):
            result[i + j] = (result[i + j] + a * b) % p
    return tuple(result)


def divide_linear(polynomial, root, p):
    quotient = [0] * (len(polynomial) - 1)
    carry = 0
    for j in range(len(polynomial) - 1, 0, -1):
        carry = (polynomial[j] + root * carry) % p
        quotient[j - 1] = carry
    assert (polynomial[0] + root * carry) % p == 0
    return tuple(quotient)


def cubic_branches(p, counts):
    for leading in monic_polynomials(p):
        counts['monic_A'] += 1
        a_values = [evaluate(leading, y, p) for y in range(p)]
        roots = [y for y, a in enumerate(a_values) if a == 0]
        derivative = tuple(i * leading[i] % p for i in range(1, len(leading)))
        repeated = [y for y in roots if evaluate(derivative, y, p) == 0]
        assert len(repeated) <= 1
        # A of degree at most three cannot contain a repeated factor of degree two or more.
        divisor = divide_linear(leading, repeated[0], p) if repeated else leading
        b_max_degree = (len(leading) + 2) // 2
        multiplier_width = b_max_degree - len(divisor) + 2
        nodes = tuple(y for y, a in enumerate(a_values) if a)[:4]
        inverses = {y: pow(3 * a % p, -1, p) for y, a in enumerate(a_values) if a}
        for multiplier in product(range(p), repeat=multiplier_width):
            counts['enumerated_B'] += 1
            quadratic = multiply(divisor, multiplier, p)
            b_values = [evaluate(quadratic, y, p) for y in range(p)]
            targets = tuple(b_values[y]**2 * inverses[y] % p for y in nodes)
            linear = slice_coefficients(nodes, targets, p)
            c_values = direct_slice(linear, p)
            x_slices = [(0, c, b, a) for a, b, c in zip(a_values, b_values, c_values)]
            if any(len(set(direct_slice(row, p))) != p for row in x_slices):
                continue
            counts['valid_ABC'] += 1
            yield (linear, quadratic + (0,) * (4 - len(quadratic)),
                   leading + (0,) * (4 - len(leading)), x_slices)


def linear_branches(p, counts):
    for polynomial in monic_polynomials(p):
        counts['monic_C'] += 1
        c_values = [evaluate(polynomial, y, p) for y in range(p)]
        if 0 not in c_values:
            counts['nonvanishing_C'] += 1
            yield (polynomial + (0,) * (4 - len(polynomial)), (0,) * 4, (0,) * 4,
                   [(0, c, 0, 0) for c in c_values])


def formula_counts(p):
    assert p > 6 and p % 3 == 2
    normalized = {'linear_x_separated': (p - 1) * (p + 1),
                  'cubic_x_separated': p * (p - 1) * (p + 1),
                  'cubic_x_ridge': p * (p - 1)}
    return {'normalized': normalized,
            'expanded_total': sum(normalized.values()) * p * (p - 1),
            'expanded_separated': (p - 1)**2 * (p + 1)**2 * p,
            'expanded_ridge': (p - 1)**2 * p**2}


def exhaustive_census(p):
    counts = Counter()
    valid = Counter()
    other = []
    d_options = []
    for tail in product(range(p), repeat=3):
        polynomial = (0, *tail)
        values = direct_slice(polynomial, p)
        if len(set(values)) == p:
            d_options.append((polynomial, values))
    counts['D_options'] = len(d_options)
    for mode, branches in [('linear_x', linear_branches(p, counts)), ('cubic_x', cubic_branches(p, counts))]:
        for linear, quadratic, cubic, x_slices in branches:
            offsets = list(zip(*(direct_slice(row, p) for row in x_slices)))
            for d_coefficients, d_values in d_options:
                counts['tables_screened'] += 1
                outputs = [tuple((a + b) % p for a, b in zip(offset, d_values)) for offset in offsets]
                if not all(len(set(column)) == p for column in outputs):
                    continue
                assert all(len(set(row)) == p for row in zip(*outputs))
                coefficients = (*d_coefficients, *linear, *quadratic, *cubic)
                family = family_of(coefficients, p)
                valid[f'{mode}_{family}'] += 1
                if family is None:
                    other.append(coefficients)
    expected = formula_counts(p)
    return {'p': p, 'screen': dict(counts), 'valid': dict(valid), 'other': other,
            'formula': expected, 'qualified': valid == expected['normalized'] and not other}


def main():
    start = perf_counter()
    census = exhaustive_census(11)
    result = {'census': census, 'field83': formula_counts(P), 'seconds': perf_counter() - start}
    (OUT / 'family.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))
    assert census['qualified']


if __name__ == '__main__':
    main()
