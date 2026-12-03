"""Decide sparse supplied-chart compatibility with the complete cubic Latin family."""

from functools import lru_cache
from itertools import product

from algebra import evaluate_table, is_perm_poly, powers, solve
from family import ridge_coefficients, separated_coefficients


@lru_cache(maxsize=None)
def cube_values(p):
    return tuple(pow(x, 3, p) for x in range(p))


@lru_cache(maxsize=None)
def shapes(p):
    return ((1, 0, 0), *((3 * h * h % p, 3 * h % p, 1) for h in range(p)))


@lru_cache(maxsize=None)
def shape_values(p):
    cubes = cube_values(p)
    return (tuple(range(p)), *(tuple((cubes[(x + h) % p] - cubes[h]) % p for x in range(p))
                               for h in range(p)))


def two_from_shape(cells, u_values, v_values, p):
    x, y, z = cells[0]
    u0, v0 = u_values[x], v_values[y]
    differences = [((u_values[x] - u0) % p, (v_values[y] - v0) % p, (out - z) % p)
                   for x, y, out in cells[1:]]
    if not differences:
        return [(1, 1, (z - u0 - v0) % p), (1, 2, (z - u0 - 2 * v0) % p)]
    u1, v1, w1 = differences[0]
    assert u1 or v1
    for u, v, w in differences[1:]:
        determinant = (u1 * v - u * v1) % p
        if determinant:
            inverse = pow(determinant, -1, p)
            a = (w1 * v - w * v1) * inverse % p
            b = (u1 * w - u * w1) * inverse % p
            if a and b and all((a * u + b * v - w) % p == 0 for u, v, w in differences):
                return [(a, b, (z - a * u0 - b * v0) % p)]
            return []
    pivot = u1 or v1
    axis = 0 if u1 else 1
    if any((row[2] * pivot - row[axis] * w1) % p for row in differences):
        return []
    if v1:
        inv_v = pow(v1, -1, p)
        possibilities = ((a, (w1 - u1 * a) * inv_v % p) for a in range(1, p))
    else:
        a = w1 * pow(u1, -1, p) % p
        possibilities = ((a, b) for b in range(1, p))
    solutions = []
    for a, b in possibilities:
        if a and b:
            solutions.append((a, b, (z - a * u0 - b * v0) % p))
            if len(solutions) == 2:
                break
    return solutions


def separated(cells, p):
    rows = [(1, *powers(x, p)[1:], *powers(y, p)[1:], z) for x, y, z in cells]
    _, solution, inconsistent = solve(rows, 7, p)
    if inconsistent:
        return
    if solution is not None:
        d, *tail = solution
        if is_perm_poly((0, *tail[:3]), p) and is_perm_poly((0, *tail[3:]), p):
            yield separated_coefficients(d, tail[:3], tail[3:])
        return
    encodings = tuple(zip(shapes(p), shape_values(p)))
    for (x_shape, u), (y_shape, v) in product(encodings, repeat=2):
        for a, b, d in two_from_shape(cells, u, v, p):
            yield separated_coefficients(d, tuple(a * coeff % p for coeff in x_shape),
                                        tuple(b * coeff % p for coeff in y_shape))


@lru_cache(maxsize=None)
def square_roots(p):
    return tuple(tuple(x for x in range(p) if x * x % p == target) for target in range(p))


def quadratic_roots(a, b, c, p):
    if a:
        inv = pow(2 * a % p, -1, p)
        return tuple((root - b) * inv % p for root in square_roots(p)[(b * b - 4 * a * c) % p])
    if b:
        return ((-c * pow(b, -1, p)) % p,)
    return () if c else range(p)


def possible_offsets(positions, p):
    points = tuple(positions.items())
    if len(points) < 3:
        return range(p)
    (u, a), (v, b), (w, c) = points[:3]
    left, right = c - a, b - a
    components = tuple((left * (v**degree - u**degree) - right * (w**degree - u**degree)) % p
                       for degree in (1, 2, 3))
    return quadratic_roots(3 * components[0] % p, 3 * components[1] % p, components[2], p)


def ridge(cells, p):
    cubes = cube_values(p)
    for slope in range(1, p):
        positions, outputs = {}, {}
        for x, y, out in cells:
            projected = (x + slope * y) % p
            if positions.get(projected, out) != out or outputs.get(out, projected) != projected:
                break
            positions[projected] = out
            outputs[out] = projected
        else:
            pairs = tuple(positions.items())
            u, a = pairs[0]
            if len(pairs) == 1:
                for shift in range(p):
                    for gain in range(1, p):
                        yield ridge_coefficients(gain, slope, shift, (a - gain * cubes[(u + shift) % p]) % p, p)
                continue
            v, b = pairs[1]
            for shift in possible_offsets(positions, p):
                first = cubes[(u + shift) % p]
                second = cubes[(v + shift) % p]
                gain = (b - a) * pow((second - first) % p, -1, p) % p
                constant = (a - gain * first) % p
                if all((gain * cubes[(coord + shift) % p] + constant) % p == out
                       for coord, out in pairs[2:]):
                    yield ridge_coefficients(gain, slope, shift, constant, p)


def two_completions(cells, p):
    if not (p > 6 and p % 3 == 2):
        raise ValueError('requires a prime p > 6 with p congruent to 2 mod 3')
    if not cells or len({(x, y) for x, y, _ in cells}) != len(cells):
        raise ValueError('requires at least one transition and distinct cell coordinates')
    seen = []
    for method in (separated, ridge):
        for candidate in method(cells, p):
            assert candidate not in seen
            assert all(evaluate_table(candidate, x, y, p) == z for x, y, z in cells)
            seen.append(candidate)
            if len(seen) == 2:
                return seen
    return seen
