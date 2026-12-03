"""Dense elimination and explicit offset replay for sparse transition packets."""

from itertools import product

from family import family_of, ridge_coefficients, separated_coefficients
from independent_replay import direct_table


def reduce_rows(equations, width, p):
    matrix = [list(row) for row in equations]
    pivot_columns = []
    for column in range(width):
        position = len(pivot_columns)
        pivot_at = next((i for i in range(position, len(matrix)) if matrix[i][column]), None)
        if pivot_at is None:
            continue
        matrix[position], matrix[pivot_at] = matrix[pivot_at], matrix[position]
        inverse = pow(matrix[position][column] % p, -1, p)
        pivot = [entry * inverse % p for entry in matrix[position]]
        matrix[position] = pivot
        for i, row in enumerate(matrix):
            factor = row[column]
            if i != position and factor:
                matrix[i] = [(a - factor * b) % p for a, b in zip(row, pivot)]
        pivot_columns.append(column)
    inconsistent = any(row[-1] for row in matrix[len(pivot_columns):])
    return matrix[:len(pivot_columns)], pivot_columns, inconsistent


def candidate_from_basis(basis, pivots, known, width, p):
    result = [0] * width
    for column, value in known.items():
        result[column] = value
    for row, column in zip(basis, pivots):
        result[column] = (row[-1] - sum(row[j] * value for j, value in known.items())) % p
    return result


def direct_polynomials(p):
    for which in range(-1, p):
        if which == -1:
            yield (1, 0, 0), tuple(range(p))
        else:
            coeff = (3 * which**2 % p, 3 * which % p, 1)
            yield coeff, tuple(((x + which)**3 - which**3) % p for x in range(p))


def replay_separated(cells, p):
    equations = [(1, x, x**2 % p, x**3 % p, y, y**2 % p, y**3 % p, z) for x, y, z in cells]
    basis, pivots, inconsistent = reduce_rows(equations, 7, p)
    if inconsistent:
        return
    if len(pivots) == 7:
        constant, *tail = candidate_from_basis(basis, pivots, {}, 7, p)
        candidate = separated_coefficients(constant, tail[:3], tail[3:])
        if all(len({sum(coeff * t**i for i, coeff in enumerate(axis)) % p for t in range(p)}) == p
               for axis in (candidate[::4], candidate[:4])):
            yield candidate
        return
    encodings = tuple(direct_polynomials(p))
    for (x_shape, xs), (y_shape, ys) in product(encodings, repeat=2):
        basis, pivots, inconsistent = reduce_rows([(1, xs[x], ys[y], z) for x, y, z in cells], 3, p)
        if inconsistent:
            continue
        free = [axis for axis in range(3) if axis not in pivots]
        for values in product(*(range(1 if j else 0, p) for j in free)):
            d, a, b = candidate_from_basis(basis, pivots, dict(zip(free, values)), 3, p)
            if a and b:
                yield separated_coefficients(d, tuple(a * coeff % p for coeff in x_shape),
                                             tuple(b * coeff % p for coeff in y_shape))


def replay_ridge(cells, p):
    cube = [x * x * x % p for x in range(p)]
    for b in range(1, p):
        paired = dict.fromkeys(((x + b * y) % p, z) for x, y, z in cells)
        if len(paired) != len({u for u, _ in paired}) or len(paired) != len({z for _, z in paired}):
            continue
        (u, a), *rest = paired
        for c in range(p):
            first = cube[(u + c) % p]
            if not rest:
                for gain in range(1, p):
                    yield ridge_coefficients(gain, b, c, (a - gain * first) % p, p)
                continue
            v, z = rest[0]
            second = cube[(v + c) % p]
            if any(((z - a) * (cube[(w + c) % p] - first) - (value - a) * (second - first)) % p
                   for w, value in rest[1:]):
                continue
            gain = (z - a) * pow((second - first) % p, -1, p) % p
            yield ridge_coefficients(gain, b, c, (a - gain * first) % p, p)


def bidegree_space(cells, p):
    rows = [tuple(x**i * y**j % p for i in range(4) for j in range(4)) + (z,) for x, y, z in cells]
    basis, pivots, inconsistent = reduce_rows(rows, 16, p)
    rank = len(pivots)
    candidate = tuple(candidate_from_basis(basis, pivots, {}, 16, p)) if rank == 16 and not inconsistent else None
    return rank, inconsistent, candidate


def replay_packet(cells, p):
    rank, inconsistent, candidate = bidegree_space(cells, p)
    if inconsistent:
        return [], rank, 'incompatible'
    if rank == 16:
        table = direct_table(candidate, p)
        latin = all(len(set(line)) == p for axes in (table, zip(*table)) for line in axes)
        assert latin == (family_of(candidate, p) is not None)
        fits = [candidate] if latin else []
        return fits, rank, 'unique' if fits else 'incompatible'
    fits = []
    for method in (replay_separated, replay_ridge):
        for candidate in method(cells, p):
            assert candidate not in fits
            fits.append(candidate)
            if len(fits) == 2:
                return fits, rank, 'unresolved'
    return fits, rank, 'unresolved'
