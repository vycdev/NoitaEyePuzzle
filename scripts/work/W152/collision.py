"""Exact collision conditions on an affine intercept space."""

import itertools
from collections import Counter, defaultdict

from join import Direct, Forest, canonical, insert, solve_rows
from study import PAIRS, f5_cases

EVERY_POINT = (0, 0, 0, 0)


def forest_coordinates(model, anchors):
    pivots = dict(model.pivots)
    for label, rhs in zip(anchors, range(len(anchors))):
        root, scale, c0, c1 = model.form[label]
        model.eliminate_root(pivots, root, scale, c0, c1, rhs)
    for label, (root, scale, c0, c1) in model.form.items():
        if root in pivots:
            v0, v1, value = pivots[root]
            yield label, (), (c0 - scale * v0, c1 - scale * v1, scale * value)
        else:
            yield label, ((root, scale),), (c0, c1, 0)


def explicit_coordinates(model, anchors):
    # Rebuild solely from the explicit equation basis. Intercept columns remain
    # formal even where the basis also has equations constraining their values.
    basis = dict(model.base)
    p = model.p
    result = {p: ({}, (1, 0, 0)), p + 1: ({}, (0, 1, 0))}
    for label, value in zip(anchors, range(len(anchors))):
        assert insert(basis, {model.rank[label]: 1}, value, p)
    for col in range(p - 1, -1, -1):
        if col not in basis:
            result[col] = ({col: 1}, (0, 0, 0))
            continue
        row, value = basis[col]
        free = defaultdict(int)
        affine = [0, 0, value]
        for j, scale in row.items():
            if j == col:
                continue
            terms, c = result[j]
            for k, coefficient in terms.items():
                free[k] = (free[k] - scale * coefficient) % p
            for k in range(3):
                affine[k] = (affine[k] - scale * c[k]) % p
        result[col] = ({j: x for j, x in free.items() if x}, tuple(affine))
    for label, col in model.rank.items():
        free, affine = result[col]
        yield label, tuple(sorted(free.items())), affine


def restrict(row, space, p):
    *coefficients, rhs = row
    for lead, replacement, value in space:
        scale = coefficients[lead] % p
        if not scale:
            continue
        coefficients = [x - scale * y for x, y in zip(coefficients, replacement)]
        rhs -= scale * value
    coefficients = [x % p for x in coefficients]
    rhs %= p
    lead = next((x for x in coefficients if x), 0)
    if not lead:
        return None if rhs else EVERY_POINT
    normalized = pow(lead, -1, p)
    return tuple(x * normalized % p for x in (*coefficients, rhs))


def collision_planes(coordinates, intercepts, space, p):
    groups = defaultdict(list)
    for _, free, affine in coordinates:
        groups[free].append(affine)
    recorded = set()
    for charts in groups.values():
        converted = [(*(a * left + b * right for left, right in zip(*intercepts)), constant)
                     for a, b, constant in charts]
        for x, y in itertools.combinations(converted, 2):
            c0, c1, c2, constant = (a - b for a, b in zip(x, y))
            row = restrict((c0, c1, c2, -constant), space, p)
            if row == EVERY_POINT:
                return {EVERY_POINT}
            if row is not None:
                recorded.add(row)
    return recorded


def planes_for_pair(models, anchors, comp, space, p):
    primary = collision_planes(forest_coordinates(models[0], anchors), comp, space, p)
    independent = collision_planes(explicit_coordinates(models[1], anchors), comp, space, p)
    assert primary == independent, (anchors, comp, space, primary, independent)
    return primary


def all_pair_planes(cache, anchors, slopes, space):
    conversion = {8: (1, 0, 0), 10: (slopes[14], 1, 0), 14: (0, 1, 0), 17: (0, 0, 1)}
    planes = set()
    for pair in PAIRS:
        composition = tuple(conversion[j] for j in pair)
        both = planes_for_pair(cache.fetch(pair, slopes), anchors, composition, space, cache.p)
        if EVERY_POINT in both:
            return {EVERY_POINT}, pair
        planes.update(both)
    return planes, None


def remaining(space, planes, p):
    free = sorted(set(range(3)) - {j for j, _, _ in space})
    total = p**len(free)
    if EVERY_POINT in planes:
        return total, ()
    blocked = set()
    for row in planes:
        lead = next(j for j in free if row[j])
        other = [j for j in free if j != lead]
        assert row[lead] == 1
        for coords in itertools.product(range(p), repeat=len(other)):
            values = dict(zip(other, coords))
            values[lead] = (row[3] - sum(row[k] * values[k] for k in other)) % p
            blocked.add(tuple(values[k] for k in free))
        if len(blocked) == total:
            return total, ()
    if not blocked:
        return 0, solve_rows(space, p)
    survivors = []
    for coords in itertools.product(range(p), repeat=len(free)):
        if coords in blocked:
            continue
        b = [0, 0, 0]
        for k, value in zip(free, coords):
            b[k] = value
        for lead, row, rhs in reversed(space):
            b[lead] = (rhs - sum(x * y for x, y in zip(row, b))) % p
        survivors.append(tuple(b))
    return len(blocked), tuple(sorted(survivors))


def tiny_collision_oracle():
    p = 5
    totals = Counter()
    anchors = (0, 1)
    comp = ((1, 0, 0), (0, 1, 0))
    charts = [(0, 1, *free) for free in itertools.product(range(p), repeat=3)]
    coincident = [(chart, {(i, j) for i, j in itertools.combinations(range(p), 2)
                           if chart[i] == chart[j]}) for chart in charts]
    for case, _ in f5_cases():
        for slopes in case.eligible:
            models = (Forest(p, case.alphabet, case.arrows, slopes),
                      Direct(p, case.alphabet, case.arrows, slopes))
            systems = tuple(canonical([*((a, b, 0, rhs) for a, b, rhs in m.project(anchors)),
                                       (0, 0, 1, 0)], p) for m in models)
            assert systems[0] == systems[1]
            totals["slope_profiles"] += 1
            if systems[0] is None:
                continue
            points = solve_rows(systems[0], p)
            planes = planes_for_pair(models, anchors, comp, systems[0], p)
            blocked, rest = remaining(systems[0], planes, p)
            survivors = set(rest)
            totals["affine_intercept_profiles"] += len(points)
            totals["forced_collision_profiles"] += blocked
            answers = {}
            for chart, equalities in coincident:
                b = []
                for a, arrows in zip(slopes, case.arrows):
                    choices = {(chart[y] - a * chart[x]) % p for x, y in arrows}
                    b.append(range(p) if not choices else choices if len(choices) == 1 else ())
                for b0, b1 in itertools.product(*b):
                    key = (b0, b1, 0)
                    answers[key] = answers.get(key, equalities) & equalities
            assert set(points) == answers.keys()
            assert survivors == {key for key, equalities in answers.items() if not equalities}
    return dict(totals)
