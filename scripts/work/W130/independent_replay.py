"""Independent Lagrange and finite-value checks for the W130 main screen."""

from functools import lru_cache
from itertools import combinations, product

from algebra import interpolate, is_perm_poly


@lru_cache(maxsize=None)
def basis(nodes, p):
    result = []
    for node in nodes:
        others = [other for other in nodes if other != node]
        first = -sum(others)
        second = sum(a * b for a, b in combinations(others, 2))
        last = -others[0] * others[1] * others[2]
        inverse = pow((node**3 + first * node**2 + second * node + last) % p, -1, p)
        result.append(tuple(inverse * term % p for term in (last, second, first, 1)))
    return tuple(result)


def slice_coefficients(nodes, values, p):
    return tuple(sum(value * term for value, term in zip(values, terms)) % p
                 for terms in zip(*basis(nodes, p)))


def table_coefficients(rows, columns, grid, p):
    left = basis(rows, p)
    right = basis(columns, p)
    return tuple(sum(grid[x, y] * left[r][i] * right[c][j]
                     for r, x in enumerate(rows) for c, y in enumerate(columns)) % p
                 for i in range(4) for j in range(4))


def direct_slice(coefficients, p):
    d, c, b, a = coefficients
    return [(d + c * x + b * x * x + a * x * x * x) % p for x in range(p)]


def direct_table(coefficients, p):
    coordinates = range(p)
    # Expand all columns by the monomial coefficient formula instead of Horner.
    x_powers = [(1, x, x**2 % p, x**3 % p) for x in coordinates]
    columns = [tuple(sum(coefficients[4 * i + j] * y_power[j] for j in range(4)) % p
                     for i in range(4)) for y_power in x_powers]
    return [[sum(a * b for a, b in zip(x_power, column)) % p for column in columns]
            for x_power in x_powers]


def symbolic_plant(law, axes, permutations, p):
    (a, b), (c, d), (e, f) = axes
    output = []
    for x in range(p):
        row = []
        for y in range(p):
            u, v = (a * x + b) % p, (c * y + d) % p
            if law == 'sum_cube':
                z = u * u * u + 3 * u * u * v + 3 * u * v * v + v * v * v
            elif law == 'cube_sum':
                z = u * u * u + v * v * v
            elif law == 'cube_linear':
                z = u * u * u + v
            elif law == 'linear_sum':
                z = u + v
            elif law == 'higher':
                z = u * (u * u) ** 2 + v * (v * v * v) ** 2
            else:
                row_axis, column_axis, output_axis = permutations
                z = output_axis[(row_axis[u] + column_axis[v]) % p]
            row.append((e * z + f) % p)
        output.append(row)
    return output


def exhaustive_tiny(p):
    counts = [0] * 4
    coefficients_checked = checks = predictions = 0
    nodes = tuple(combinations(range(p), 4))
    for coefficients in product(range(p), repeat=4):
        values = direct_slice(coefficients, p)
        legal = sorted(values) == list(range(p))
        assert legal == is_perm_poly(coefficients, p)
        degree = max((i for i, value in enumerate(coefficients) if value), default=0)
        counts[degree] += legal
        coefficients_checked += 1
        for selected in nodes:
            observed = tuple(values[x] for x in selected)
            lagrange = slice_coefficients(selected, observed, p)
            linear = interpolate(zip(selected, observed), p)
            assert linear == lagrange == coefficients
            rebuilt = direct_slice(lagrange, p)
            for j in range(p):
                if j not in selected:
                    assert rebuilt[j] == values[j]
                    predictions += 1
            checks += 1
    return {'field': p, 'tuples': coefficients_checked, 'fits': checks,
            'holdouts': predictions, 'legal_by_degree': counts}
