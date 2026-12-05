"""Exact finite-sample ranking and threshold bounds for the measured scores."""

from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
import math
import time

from protocol import (
    BULK, EPS, METHODS, NOTE, OUT, ROOT, SOURCE_PATHS, digest, phase_path, pins,
    read, stream, utc, verify, verify_freeze, write,
)

TRIANGLE = ((Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)),
            (Fraction(0), Fraction(1)))
BOUNDARIES = ((1, 0, 0), (0, 1, 0), (1, 1, -1))
MARGIN = Fraction.from_float(EPS)
POP = getattr(int, "bit_count", lambda i: bin(i).count("1"))


def line(a, b):
    p, q, r = (Fraction.from_float(i) - Fraction.from_float(j) - MARGIN
               for i, j in zip(a, b))
    coefs = (p - r, q - r, r)
    common = math.lcm(*(x.denominator for x in coefs))
    integers = [int(x * common) for x in coefs]
    divisor = math.gcd(*integers) or 1
    return tuple(i // divisor for i in integers)


def at(eq, point):
    a, b, c = eq
    return a * point[0] + b * point[1] + c


def crosses(eq1, eq2):
    a, b, c = eq1
    d, e, f = eq2
    det = a * e - b * d
    if not det:
        return None
    x, y = Fraction(b * f - c * e, det), Fraction(c * d - a * f, det)
    return (x, y) if min(x, y, 1 - x - y) >= 0 else None


def wins(pairs, point):
    return [i for i, conditions in enumerate(pairs) if all(at(eq, point) > 0 for eq in conditions)]


def sweep(pairs):
    equations = [eq for signs in pairs for eq in signs]
    even = sum(1 << i for i in range(0, len(equations), 2))
    xs = {Fraction(0), Fraction(1)}
    for eq, other in combinations(equations + list(BOUNDARIES), 2):
        cross = crosses(eq, other)
        if cross is not None:
            xs.add(cross[0])
    samples, highest = 0, -1
    point = None
    sorted_x = sorted(xs)
    for left, right in zip(sorted_x, sorted_x[1:]):
        x = (left + right) / 2
        top = 1 - x
        flips = defaultdict(int)
        mask = 0
        for i, (a, b, c) in enumerate(equations):
            floor = a * x.numerator + c * x.denominator
            if floor > 0 or (floor == 0 and b > 0):
                mask |= 1 << i
            if b:
                root = Fraction(-floor, b * x.denominator)
                if 0 < root < top:
                    flips[root] |= 1 << i
        floors = [Fraction(0), *sorted(flips), top]
        for previous, following in zip(floors, floors[1:]):
            mask ^= flips.get(previous, 0)
            samples += 1
            count = POP(mask & (mask >> 1) & even)
            if count > highest:
                point = x, (previous + following) / 2
                highest = count
    assert point is not None and len(wins(pairs, point)) == highest
    return {"max": highest, "point": list(map(str, point)), "cells": samples}


def clip(poly, eq):
    if not poly or eq[0] == eq[1] == 0:
        return poly if eq[2] > 0 else ()
    result = []
    previous = poly[-1]
    last = at(eq, previous)
    for point in poly:
        here = at(eq, point)
        if last * here < 0:
            blend = last / (last - here)
            result.append(tuple(a + blend * (b - a) for a, b in zip(previous, point)))
        if here >= 0:
            result.append(point)
        previous, last = point, here
    return tuple(result)


def double_area(poly):
    if len(poly) < 3:
        return 0
    return abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(poly, poly[1:] + poly[:1])))


def fit_pair(poly, pair):
    for eq in pair:
        poly = clip(poly, eq)
    return poly if double_area(poly) > 0 else ()


class Capped(Exception):
    pass


def clip_search(pairs, limit=30):
    start = time.process_time()
    feasible = [(double_area(fit_pair(TRIANGLE, pair)), i) for i, pair in enumerate(pairs)]
    order = [i for area, i in sorted(feasible) if area > 0]
    optimum, witness, states = 0, (Fraction(1, 3), Fraction(1, 3)), 0

    def search(poly, count, pending):
        nonlocal optimum, witness, states
        states += 1
        if time.process_time() - start > limit:
            raise Capped
        if count > optimum:
            optimum = count
            witness = tuple(sum(v[i] for v in poly) / len(poly) for i in (0, 1))
        if count + len(pending) <= optimum:
            return
        compatible = []
        for i in pending:
            overlap = fit_pair(poly, pairs[i])
            if overlap:
                compatible.append((i, overlap))
        if not compatible or count + len(compatible) <= optimum:
            return
        _, intersection = compatible[0]
        others = [i for i, _ in compatible[1:]]
        search(intersection, count + 1, others)
        search(poly, count, others)

    try:
        search(TRIANGLE, 0, order)
        status = "complete"
    except Capped:
        status = "capped"
    witnessed = len(wins(pairs, witness))
    assert witnessed >= optimum
    if status == "complete":
        assert witnessed == optimum
    return {"max": witnessed, "point": list(map(str, witness)), "states": states,
            "status": status, "cpu_seconds": time.process_time() - start}


def tiny():
    test = stream("combination_calibration")
    grid = [(Fraction(a, 16), Fraction(b, 16)) for a in range(17) for b in range(17 - a)]
    cases = []
    for _ in range(128):
        pairs = [tuple(tuple(test.randint(-5, 5) for _ in range(3)) for _ in range(2))
                 for _ in range(test.randint(1, 7))]
        cases.append(pairs)
    explicit = [
        ([((1, 0, 0), (0, 1, 0)), ((0, 0, 1), (-1, -1, 1))], 2),
        ([((2, 0, -1), (0, 0, 1)), ((-2, 0, 1), (0, 0, 1))], 1),
        ([((1, 0, -1), (0, 0, 1)), ((0, 0, 0), (0, 0, 1))], 0),
    ]
    for pairs, expected in explicit:
        assert sweep(pairs)["max"] == clip_search(pairs)["max"] == expected
    for pairs in cases:
        swept, clipped = sweep(pairs), clip_search(pairs)
        brute = max(len(wins(pairs, point)) for point in grid)
        assert clipped["status"] == "complete" and swept["max"] == clipped["max"] >= brute
    return {"seeded": len(cases), "explicit": len(explicit), "grid_points_per_case": len(grid)}


def dominates(higher, lower):
    return all(a >= b for a, b in zip(higher, lower))


def ranking(rows):
    eligible, constraints = [], []
    for score, truth in rows:
        natural = score["arms"]["natural"]
        row_lines, possible = [], True
        for i in range(2):
            true_col = truth ^ i
            authentic = [natural[m]["matrix"][i][true_col] for m in METHODS]
            crossed = [natural[m]["matrix"][i][true_col ^ 1] for m in METHODS]
            possible &= not dominates(crossed, authentic)
            row_lines.append(line(authentic, crossed))
        constraints.append(row_lines)
        if possible:
            eligible.append(score["id"])
    swept, clipped = sweep(constraints), clip_search(constraints)
    for result in (swept, clipped):
        point = tuple(map(Fraction, result["point"]))
        assert min(*point, 1 - sum(point)) >= 0
        result["wins"] = [rows[i][0]["id"] for i in wins(constraints, point)]
        assert len(result["wins"]) == result["max"]
        assert set(result["wins"]) <= set(eligible)
    if clipped["status"] == "complete":
        assert clipped["max"] == swept["max"]
    return {"pairs": len(rows), "nondominated_for_both": len(eligible),
            "sweep": swept, "clipping": clipped}


def mean_features(arm, which):
    return tuple(arm[method]["assignment_means"][which] for method in METHODS)


def envelope(rows):
    points = [mean_features(score["arms"]["natural"], true) for score, true in rows]
    control = {}
    for arm in ("word_order", "same_section"):
        control[arm] = [(score["id"], (mean_features(score["arms"][arm], 0),
                                       mean_features(score["arms"][arm], 1)))
                        for score, _ in rows if score["arms"][arm] is not None]
    labels = tuple(control)
    mask_sets = {}
    for arm, menus in control.items():
        mask_sets[arm] = [
            sum(1 << i for i, true in enumerate(points) if any(dominates(null, true) for null in options))
            for _, options in menus
        ]
    all_points = (1 << len(points)) - 1
    best, retained_mask, exceptions = -1, 0, []
    for a, b in product(*(range(-1, len(control[arm])) for arm in labels)):
        upper = 0
        for arm, exception in zip(labels, (a, b)):
            for i, mask in enumerate(mask_sets[arm]):
                if i != exception:
                    upper |= mask
        retained = all_points ^ upper
        if POP(retained) > best:
            best, retained_mask, exceptions = POP(retained), retained, [a, b]
    ordered = [sorted((p[dim], i) for i, p in enumerate(points)) for dim in range(3)]
    directly_dominated = {}
    for arm, menus in control.items():
        directly_dominated[arm] = []
        for _, options in menus:
            rejected = set()
            for option in options:
                parts = [{i for _, i in axis[:bisect_left(axis, (cut, math.inf))]}
                         for axis, cut in zip(ordered, option)]
                rejected.update(set.intersection(*parts))
            directly_dominated[arm].append(rejected)
    other_best = max(
        len(set(range(len(points))) - set().union(*[
            doomed for arm, exception in zip(labels, (a, b))
            for i, doomed in enumerate(directly_dominated[arm]) if i != exception
        ]))
        for a, b in product(*(range(-1, len(control[arm])) for arm in labels))
    )
    assert best == other_best
    retained = [i for i in range(len(points)) if retained_mask & (1 << i)]
    accepted = {arm: [uid for uid, options in menus if any(dominates(option, points[i])
                for option in options for i in retained)] for arm, menus in control.items()}
    assert all(len(menu) <= 1 for menu in accepted.values())
    return {
        "true_assignments": len(points), "available_wrong_menus": {arm: len(menus) for arm, menus in control.items()},
        "max_true_retained": best, "retained": [rows[i][0]["id"] for i in retained],
        "accepted_wrong_menus": accepted,
        "allowed_exceptions": {arm: control[arm][i][0] if i >= 0 else None
                               for arm, i in zip(labels, exceptions)},
    }


def main():
    start = time.perf_counter()
    verify_freeze()
    protocol = (NOTE.read_text().split("### Follow-up 3", 1)[1]
                .split("\n### Follow-up ", 1)[0].split("\n## Results\n", 1)[0].strip())
    inputs = ["input_seal.json", "score_seal.json", "decision_seal.json",
              "topic_inputs.json", "topic_score_seal.json", "topic_replay.json"]
    write(OUT / "combination_freeze.json", {
        "utc": utc(), "protocol_sha256": digest(protocol.encode()),
        "inputs_and_code": pins([*(OUT / name for name in inputs),
                                 ROOT / "scripts/work/W421/combinations.py"]),
    })
    for name in inputs:
        seal = read(OUT / name)
        verify(seal.get("bulk", {}))
    controls = tiny()
    records = defaultdict(list)
    for a, b in zip(read(phase_path("validation", "scores")), read(phase_path("validation", "truth"))):
        assert a["id"] == b["id"]
        records["primary", a["source"]].append((a, b["column_order"]["natural"].index(0)))
    for a, b in zip(read(BULK / "topic_scores.json.gz"), read(BULK / "topic_truth.json.gz")):
        assert a["id"] == b["id"]
        records[b["cohort"], a["source"]].append((a, b["column_order"].index(0)))
    results = {source: {
        "rank": {cohort: ranking(records[cohort, source]) for cohort in ("primary", "within", "cross")},
        "absolute": envelope(records["primary", source]),
    } for source in SOURCE_PATHS}
    write(OUT / "combinations.json", {
        "utc": utc(), "freeze": pins([OUT / "combination_freeze.json"]), "controls": controls,
        "results": results, "wall_seconds": time.perf_counter() - start,
        "regenerate": "python3 -B scripts/work/W421/combinations.py",
    })


if __name__ == "__main__":
    main()
