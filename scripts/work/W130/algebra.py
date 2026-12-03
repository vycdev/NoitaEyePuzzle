"""Finite-field algebra for a supplied transition chart."""

from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W076"))
from linear import echelon


def solve(equations, width, p):
    """Return rank and the unique solution, or the homogeneous inconsistency flag."""
    sparse = [{j: entry for j, entry in enumerate(row) if entry} for row in equations]
    basis, _ = echelon(sparse, p)
    rank = len(basis) - int(width in basis)
    if width in basis or rank != width:
        return rank, None, width in basis
    solution = [0] * width
    for j in reversed(range(width)):
        solution[j] = (basis[j].get(width, 0) - sum(
            value * solution[k] for k, value in basis[j].items() if j < k < width
        )) % p
    return rank, solution, False


@lru_cache(maxsize=None)
def powers(value, p):
    return (1, value, value * value % p, value * value * value % p)


def evaluate(coefficients, value, p):
    result = 0
    for coefficient in reversed(coefficients):
        result = (result * value + coefficient) % p
    return result


def is_perm_poly(coefficients, p):
    _, linear, quadratic, cubic = coefficients
    if cubic:
        return p % 3 == 2 and (quadratic * quadratic - 3 * cubic * linear) % p == 0
    return quadratic == 0 and linear != 0


def interpolate(points, p):
    rank, coefficients, inconsistent = solve([(*powers(x, p), z) for x, z in points], 4, p)
    assert rank == 4 and not inconsistent
    return tuple(coefficients)


def monomials(x, y, p):
    return tuple(a * b % p for a, b in product(powers(x, p), powers(y, p)))


def coefficient_table(cells, p):
    return solve([(*monomials(x, y, p), z) for (x, y), z in cells.items()], 16, p)


def evaluate_table(coefficients, x, y, p):
    in_x = [evaluate(coefficients[i:i + 4], y, p) for i in range(0, 16, 4)]
    return evaluate(in_x, x, p)


def first_collision(values):
    seen = {}
    for i, value in enumerate(values):
        if value in seen:
            return seen[value], i, value
        seen[value] = i
    return None


def latin_collisions(table):
    for axis, slices in (('row', table), ('column', zip(*table))):
        for index, values in enumerate(slices):
            collision = first_collision(values)
            if collision is not None:
                yield (axis, index, *collision)
