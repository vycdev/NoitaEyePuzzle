"""Deterministic F83 products and two bounded complete-mapping constructions."""

from itertools import permutations
from random import Random

from core import complete, inversion_word, replay_word, star_decomposition

Q = 83
SEED = 40820261205
RANK41_TRIES = 8
RANK41_NODES = 50_000
POPCOUNT = getattr(int, "bit_count", lambda bits: bin(bits).count("1"))


def inverse(perm):
    return tuple(sorted(range(len(perm)), key=perm.__getitem__))


def unique_solution(q, equations, variables):
    rows = [[x % q for x in row] for row in equations]
    for col in range(variables):
        pivot = next((i for i in range(col, len(rows)) if rows[i][col]), None)
        if pivot is None:
            return None
        rows[col], rows[pivot] = rows[pivot], rows[col]
        factor = pow(rows[col][col], -1, q)
        rows[col] = [v * factor % q for v in rows[col]]
        for i, row in enumerate(rows):
            if i != col and row[col]:
                rows[i] = [(v - row[col] * w) % q for v, w in zip(row, rows[col])]
    if any(row[-1] for row in rows[variables:]):
        return None
    return tuple(row[-1] for row in rows[:variables])


def short_complete(q):
    attempts = 0
    for n in range(3, 7):
        allowed = [h for h in permutations(range(n))
                   if all(h[i] not in (i, (i + 1) % n) for i in range(n))]
        for a in range(1, q - 1):
            for h in allowed:
                rows = []
                for i in range(n):
                    row = [0] * (n + 1)
                    row[i] = 1
                    row[(i + 1) % n] = a
                    row[h[i]] = -1 - a
                    rows.append(row)
                rows.extend([[1, 0] + [0] * (n - 1), [0, 1] + [0] * (n - 2) + [1]])
                points = unique_solution(q, rows, n)
                attempts += 1
                if points is None or len(set(points)) != n:
                    continue
                m = tuple(a * x % q for x in range(q)) + (q,)
                changed_outputs = [m[x] for x in points]
                residual = list(range(q + 1))
                for y, successor in zip(changed_outputs, changed_outputs[1:] + changed_outputs[:1]):
                    residual[y] = successor
                word = inversion_word(q, m, star_decomposition(q, residual))
                perm = replay_word(q, word)
                assert complete(q, perm)
                return ({"points": points, "slope": a, "sum_permutation": h, "systems": attempts}, word)
    return {"systems": attempts, "status": "NO_WITNESS"}, None


def compatible_single_cycle(residual, x, y, final):
    while y in residual:
        y = residual[y]
    return (y == x) == final


def exact_cover(q, fixed, rational, node_cap):
    """Use bitsets for the still available rows of the input/output/sum cover."""
    inputs = sorted(set(range(q)) - fixed.keys())
    outputs = sorted(set(range(q)) - set(fixed.values()))
    sums = sorted(set(range(q)) - {(x + y) % q for x, y in fixed.items()})
    n = len(inputs)
    assert len(outputs) == len(sums) == n
    cols = [0] * (3 * n)
    col_for_sum = {z: i + 2 * n for i, z in enumerate(sums)}
    rows = []
    for i, x in enumerate(inputs):
        for j, y in enumerate(outputs, n):
            k = col_for_sum.get((x + y) % q)
            if k is None:
                continue
            bit = 1 << len(rows)
            for c in (i, j, k):
                cols[c] |= bit
            rows.append((x, y, i, j, k))
    choices = [(x, y, cols[i] | cols[j] | cols[k], (1 << i) | (1 << j) | (1 << k))
               for x, y, i, j, k in rows]
    residual = {rational[q]: q}
    selected = {}
    nodes = 0

    def visit(available, open_columns):
        nonlocal nodes
        if not open_columns:
            return True
        if nodes == node_cap:
            return False
        nodes += 1
        remaining = open_columns
        options = available
        best = len(choices) + 1
        while remaining:
            bit = remaining & -remaining
            remaining ^= bit
            col = bit.bit_length() - 1
            candidates = available & cols[col]
            count = POPCOUNT(candidates)
            if count == 0:
                return False
            if count < best:
                options, best = candidates, count
        while options and nodes < node_cap:
            bit = options & -options
            options ^= bit
            x, y, conflict, cover = choices[bit.bit_length() - 1]
            source = rational[x]
            next_open = open_columns ^ cover
            if not compatible_single_cycle(residual, source, y, next_open == 0):
                continue
            residual[source] = y
            selected[x] = y
            if visit(available & ~conflict, next_open):
                return True
            del residual[source], selected[x]
        return False

    success = visit((1 << len(rows)) - 1, (1 << len(cols)) - 1)
    return selected if success else None, nodes, len(rows)


def high_complete(q, rng, numerator=1):
    rational = (q,) + tuple(numerator * pow(x, -1, q) % q for x in range(1, q)) + (0,)
    pairs = [(x, rational[x]) for x in range(1, q) if x < rational[x]]
    fixed_points = [x for x in range(1, q) if x == rational[x]]
    attempts = []
    for trial in range(RANK41_TRIES):
        chosen = [p[rng.randrange(2)] if trial else p[0] for p in pairs]
        chosen += fixed_points
        fixed = {x: rational[x] for x in sorted(chosen)}
        found, nodes, rows = exact_cover(q, fixed, rational, RANK41_NODES)
        attempts.append({"trial": trial, "nodes": nodes, "rows": rows, "found": found is not None})
        if found is None:
            continue
        full = {**fixed, **found, q: q}
        perm = tuple(full[x] for x in range(q))
        assert complete(q, perm)
        residual = [0] * (q + 1)
        for x, y in full.items():
            residual[rational[x]] = y
        stars = star_decomposition(q, residual)
        assert len(stars) == q - len(chosen)
        word = inversion_word(q, rational, stars)
        assert replay_word(q, word) == perm
        return {"attempts": attempts, "prescribed_inputs": sorted(chosen)}, word
    return {"attempts": attempts, "status": "UNKNOWN_NO_WITNESS"}, None


def affine(rng, q):
    return [rng.randrange(1, q), rng.randrange(q)]


def random_word(q, rng):
    return [{"affine": affine(rng, q), "outer_inversions": [rng.randrange(q) for _ in range(i % 3)],
             "inverse": bool(rng.randrange(2))} for i in range(12)]


def direct_product(q, terms):
    perm = tuple(range(q))
    for term in terms:
        primitive = replay_word(q, term)
        if term.get("inverse"):
            primitive = inverse(primitive)
        perm = tuple(primitive[y] for y in perm)
    return perm


def controls(q=Q):
    rng = Random(SEED)
    identity = {"affine": [1, 0], "outer_inversions": []}
    translate = {"affine": [1, 7], "outer_inversions": []}
    inv = {"affine": [1, 0], "outer_inversions": [0]}
    double = {"affine": [1, 0], "outer_inversions": [0, 1]}
    short_receipt, short_word = short_complete(q)
    rational = (q,) + tuple(pow(x, -1, q) for x in range(1, q)) + (0,)
    res = list(range(q + 1))
    cycle = [q] + list(range(1, 40)) + [0]
    for x, y in zip(cycle, cycle[1:] + cycle[:1]):
        res[x] = y
    long_word = inversion_word(q, rational, star_decomposition(q, res))
    assert len(long_word["outer_inversions"]) == 40

    mixed = random_word(q, rng)
    high_receipt, high_word = high_complete(q, rng)
    cases = [("identity", identity), ("translation", translate), ("inversion", inv),
             ("two_inversions", double), ("near_affine_complete", short_word),
             ("long_noncomplete", long_word), ("rank41_complete", high_word)]
    out = [{"id": name, "word": word, "permutation": replay_word(q, word)}
           for name, word in cases if word is not None]
    out.append({"id": "mixed_inverse", "terms_in_application_order": mixed,
                "permutation": direct_product(q, mixed)})
    if high_word is None:
        squares = {x * x % q for x in range(1, q)}
        for a in range(1, q - 1):
            for b in range(a + 1, q - 1):
                candidate = tuple((a if x in squares else b) * x % q for x in range(q))
                if complete(q, candidate):
                    out.append({"id": "cyclotomic_complete_fallback", "permutation": candidate,
                                "slopes": [a, b]})
                    break
            else:
                continue
            break
    return out, {"near_affine_complete": short_receipt, "rank41_complete": high_receipt}, rng
