"""Find small trades of a linear orthomorphism and certify their minimum size."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
import json
from time import perf_counter

from qualify import ORDER, OUT


def cycle_types(size, minimum=2):
    if size == 0:
        yield ()
    for length in range(minimum, size + 1):
        for tail in cycle_types(size - length, length):
            yield (length, *tail)


def representative(lengths):
    image = []
    for length in lengths:
        start = len(image)
        image.extend(range(start + 1, start + length))
        image.append(start)
    return tuple(image)


def templates(size):
    derangements = [perm for perm in permutations(range(size))
                    if all(i != value for i, value in enumerate(perm))]
    for lengths in cycle_types(size):
        pi = representative(lengths)
        for sigma in derangements:
            if all(a != b for a, b in zip(pi, sigma)):
                yield pi, sigma


def normalized_solution(p, slope, pi, sigma):
    size = len(pi)
    matrix = [[0] * size for _ in pi]
    for i, (a, b) in enumerate(zip(pi, sigma)):
        matrix[i][i] = -1
        matrix[i][a] = slope
        matrix[i][b] = 1 - slope
    reduced = [row[2:] + [-row[1]] for row in matrix]  # x_0=0, x_1=1
    nvars = size - 2
    pivots = []
    for col in range(nvars):
        row = len(pivots)
        pivot = next((j for j in range(row, size) if reduced[j][col] % p), None)
        if pivot is None:
            continue
        reduced[row], reduced[pivot] = reduced[pivot], reduced[row]
        inv = pow(reduced[row][col] % p, -1, p)
        reduced[row] = [value * inv % p for value in reduced[row]]
        for j, line in enumerate(reduced):
            weight = line[col] % p
            if j != row and weight:
                reduced[j] = [(a - weight * b) % p for a, b in zip(line, reduced[row])]
        pivots.append(col)
    if any(row[-1] % p for row in reduced[len(pivots):]):
        return None

    point = [0, 1] + [0] * nvars
    for r, col in enumerate(pivots):
        point[col + 2] = reduced[r][-1] % p
    basis = []
    for free in sorted(set(range(nvars)) - set(pivots)):
        vector = [0] * size
        vector[free + 2] = 1
        for r, col in enumerate(pivots):
            vector[col + 2] = -reduced[r][free] % p
        basis.append(vector)
    return distinct_point(point, basis, p)


def distinct_point(point, basis, p):
    constraints = [[] for _ in basis]
    for i, j in combinations(range(len(point)), 2):
        last = next((k for k in range(len(basis) - 1, -1, -1) if basis[k][i] != basis[k][j]), None)
        if last is None:
            if point[i] == point[j]:
                return None
        else:
            constraints[last].append((i, j))
    for k, vector in enumerate(basis):
        forbidden = {(point[j] - point[i]) * pow((vector[i] - vector[j]) % p, -1, p) % p
                     for i, j in constraints[k]}
        parameter = next(value for value in range(p) if value not in forbidden)
        point = [(v + parameter * w) % p for v, w in zip(point, vector)]
    assert len(set(point)) == len(point)
    return point


def homogeneous_feasible(p, slope, pi, sigma):
    size = len(pi)
    kernel = [[int(i == j) for j in range(size)] for i in range(size)]
    for i, (a, b) in enumerate(zip(pi, sigma)):
        residuals = [(slope * v[a] - v[i] - (slope - 1) * v[b]) % p for v in kernel]
        choice = next((j for j, value in enumerate(residuals) if value), None)
        if choice is None:
            continue
        pivot = kernel.pop(choice)
        factor = pow(residuals.pop(choice), -1, p)
        kernel = [[(value - residual * factor * leading) % p for value, leading in zip(v, pivot)]
                  if residual else v for v, residual in zip(kernel, residuals)]
    # Each nontrivial equality removes at most a 1/p fraction of the kernel.
    return all(any(vector[i] != vector[j] for vector in kernel) for i, j in combinations(range(size), 2))


def verify_witness(p, slope, point, pi, sigma):
    theta = [slope * x % p for x in range(p)]
    changes = sorted((x, theta[point[j]]) for x, j in zip(point, pi))
    for x, image in changes:
        assert theta[x] != image
        theta[x] = image
    assert set(theta) == set(range(p)) == {(y - x) % p for x, y in enumerate(theta)}
    for i, j in enumerate(sigma):
        assert (theta[point[i]] - point[i]) % p == (slope - 1) * point[j] % p
    return tuple(changes)


def brute_possible(p, slope, size):
    for support in combinations(range(p), size):
        expected = {(slope - 1) * x % p for x in support}
        for to in permutations(support):
            if any(x == y for x, y in zip(support, to)):
                continue
            if {(slope * y - x) % p for x, y in zip(support, to)} == expected:
                return True
    return False


def tiny_audit():
    cases = 0
    for p in (7, 11):
        for size in (2, 3, 4):
            rules = tuple(templates(size))
            for slope in range(2, p):
                yes = brute_possible(p, slope, size)
                assert yes == any(normalized_solution(p, slope, *rule) is not None for rule in rules)
                assert yes == any(homogeneous_feasible(p, slope, *rule) for rule in rules)
                cases += 1
    return cases


def main():
    start = perf_counter()
    tiny = tiny_audit()
    p = ORDER
    results = {}
    for size in range(2, 8):
        rules = tuple(templates(size))
        hits = Counter()
        stored = {a: [] for a in range(2, p)}
        digest = sha256()
        for a in range(2, p):
            seen = set()
            for pi, sigma in rules:
                point = normalized_solution(p, a, pi, sigma)
                independent = homogeneous_feasible(p, a, pi, sigma)
                assert (point is not None) == independent
                digest.update(bytes((a, *pi, *sigma, int(independent))))
                if point is None:
                    continue
                hits[a] += 1
                changes = verify_witness(p, a, point, pi, sigma)
                if changes not in seen and len(stored[a]) < 4:
                    stored[a].append({"changes": changes, "points": point, "pi": pi, "sigma": sigma})
                    seen.add(changes)
        results[size] = {"templates_per_slope": len(rules), "tested": len(rules) * (p - 2),
                         "feasible_templates": sum(hits.values()), "slopes": dict(hits),
                         "examples": {a: items for a, items in stored.items() if items},
                         "classification_digest": digest.hexdigest()}
    feasible = [k for k, record in results.items() if record["feasible_templates"]]
    receipt = {"order": p, "minimum_support": min(feasible) if feasible else None, "small_order_checks": tiny,
               "results": results, "seconds": perf_counter() - start}
    data = json.dumps(receipt, separators=(",", ":")) + "\n"
    assert len(data.encode()) < 2 ** 20
    (OUT / "sparse.json").write_text(data, encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key != "results"}, indent=2))


if __name__ == "__main__":
    main()
