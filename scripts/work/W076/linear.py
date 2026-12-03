"""Verify exactly which same-axis equalities are forced by supplied cells."""

from itertools import combinations
import json
from random import Random
from time import perf_counter

from orientation import CASES as ORIENTATION_CASES, SEED as ORIENTATION_SEED, paths_from_base
from qualify import ARMS, ORDER, OUT, columns_from_rows, make_tables
from six_cell import FIXTURE, FIXTURE_SUPPORTS, chart_draws, packet_report
from sparse_dose import fresh_quadratics


SEED = 20261203676
DOSES = (12, 16, 20, 24)
CASES = 128


def add_scaled(target, source, factor, order):
    for key, value in source.items():
        result = (target.get(key, 0) + factor * value) % order
        if result:
            target[key] = result
        elif key in target:
            del target[key]


def reduce_coefficients(line, basis, order):
    for j in sorted(basis):
        coeff = line.get(j, 0)
        if coeff:
            add_scaled(line, basis[j], -coeff, order)
    return line


def echelon(equations, order, track=False):
    basis, sources = {}, {}
    for index, row in enumerate(equations):
        line = dict(row)
        traced = {index: 1} if track else None
        for pivot in sorted(basis):
            weight = line.get(pivot, 0)
            if weight:
                add_scaled(line, basis[pivot], -weight, order)
                if track:
                    add_scaled(traced, sources[pivot], -weight, order)
        if line:
            pivot = min(line)
            factor = pow(line[pivot], -1, order)
            basis[pivot] = {j: value * factor % order for j, value in line.items()}
            if track:
                sources[pivot] = {j: value * factor % order for j, value in traced.items()}
    return basis, sources


def equal_pairs(signatures, order):
    axes = range(order), range(order, 2 * order), range(2 * order, len(signatures))
    pairs = []
    for axis in axes:
        groups = {}
        for index in axis:
            groups.setdefault(signatures[index], []).append(index)
        pairs.extend(pair for group in groups.values() for pair in combinations(group, 2))
    return sorted(pairs)


def graph_equalities(cells, order, letters):
    # Each edge gives potential[output] = potential[row] + C[letter].
    neighbors = [[] for _ in range(2 * order)]
    for x, b, y in cells:
        neighbors[x].append((y + order, b, 1))
        neighbors[y + order].append((x, b, -1))
    potentials = [None] * len(neighbors)
    roots = [None] * len(neighbors)
    for root, potential in enumerate(potentials):
        if potential is not None:
            continue
        potentials[root], roots[root] = {}, root
        pending = [root]
        while pending:
            here = pending.pop()
            for there, b, sign in neighbors[here]:
                if potentials[there] is None:
                    new = potentials[here].copy()
                    add_scaled(new, {b: 1}, sign, order)
                    potentials[there], roots[there] = new, root
                    pending.append(there)
    cycles = []
    for x, b, y in cells:
        constraint = potentials[x].copy()
        add_scaled(constraint, {b: 1}, 1, order)
        add_scaled(constraint, potentials[y + order], -1, order)
        if constraint:
            cycles.append(constraint)
    basis, _ = echelon(cycles, order)
    reduced = [tuple(sorted(reduce_coefficients(p.copy(), basis, order).items())) for p in potentials]
    signatures = list(zip(roots, reduced))
    signatures += [(None, tuple(sorted(reduce_coefficients({b: 1}, basis, order).items())))
                   for b in range(letters)]
    return equal_pairs(signatures, order)


def row_equations(cells, order):
    return [{x: 1, 2 * order + b: 1, order + y: order - 1} for x, b, y in cells]


def direct_equalities(equations, order, letters):
    upper, _ = echelon(equations, order)
    width = 2 * order + letters
    signatures = [{} for _ in range(width)]
    for i in range(width - 1, -1, -1):
        if i not in upper:
            signatures[i] = {i: 1}
        else:
            for j, value in upper[i].items():
                if j != i:
                    add_scaled(signatures[i], signatures[j], -value, order)
    return equal_pairs([tuple(sorted(row.items())) for row in signatures], order)


def first_certificate(cells, equations, pair, order, letters):
    basis, sources = echelon(equations, order, track=True)
    goal = dict(zip(pair, (1, order - 1)))
    remainder, weights = goal.copy(), {}
    for pivot in sorted(basis):
        factor = remainder.get(pivot, 0)
        if factor:
            add_scaled(remainder, basis[pivot], -factor, order)
            add_scaled(weights, sources[pivot], factor, order)
    assert not remainder
    summed = [0] * (2 * order + len(letters))
    samples = []
    for i, weight in sorted(weights.items()):
        x, b, y = cells[i]
        samples.append((x, letters[b], y, weight))
        summed[x] += weight
        summed[2 * order + b] += weight
        summed[order + y] -= weight
    assert {i: value % order for i, value in enumerate(summed) if value % order} == goal
    return {"forced_indices": pair, "letters": letters, "weighted_cells": samples}


def verify_fixture():
    extra_support = ((1, 1), (2, 3), (0, 1), (0, 3), (2, 4), (1, 2))
    intercalate = ((0, 0), (0, 1), (1, 0), (1, 1))
    for support in (*FIXTURE_SUPPORTS.values(), extra_support, intercalate):
        cells = [(x, b, FIXTURE[x][b]) for x, b in support]
        equations = row_equations(cells, 5)
        axes = graph_equalities(cells, 5, 5)
        assert axes and axes == direct_equalities(equations, 5, 5)
        first_certificate(cells, equations, axes[0], 5, list(range(5)))
    return 4


def prior_orientation_settings(candidates):
    sparse = json.loads((OUT / "sparse_dose.json").read_text(encoding="utf-8"))
    prior = {tuple(group["multipliers"]) for group in sparse["groups"]}
    remaining = [pair for pair in candidates if pair not in prior]
    oriented = set(Random(ORIENTATION_SEED).sample(remaining, ORIENTATION_CASES))
    return [pair for pair in remaining if pair not in oriented]


def main():
    start = perf_counter()
    fixtures = verify_fixture()
    squares, candidates = fresh_quadratics(replay=False)
    fresh = prior_orientation_settings(candidates)
    rng = Random(SEED)
    stats = {arm: {k: {"local": 0, "linear": 0, "additional": 0, "forced_pairs": 0} for k in DOSES}
             for arm in ARMS}
    pairs_drawn = rng.sample(fresh, CASES)
    example = None
    for case, (q, n) in enumerate(pairs_drawn, 1):
        shift, axes, letters = chart_draws(rng, 6)
        masks = {b: rng.sample(range(ORDER), ORDER) for b in letters}
        tables = make_tables(q, n, shift, axes, ORDER, squares)
        for k in DOSES:
            revealed = {b: masks[b][:k] for b in letters}
            for arm, table in tables.items():
                columns = columns_from_rows(table, revealed)
                tests = packet_report(columns)["failures"]
                local = bool(tests[1] or tests[2] or any(rec[-2] != rec[-1] for rec in paths_from_base(columns)))
                cells = [(r, bi, y) for bi, b in enumerate(letters) for r, y in sorted(columns[b].items())]
                equations = row_equations(cells, ORDER)
                equal = graph_equalities(cells, ORDER, len(letters))
                assert equal == direct_equalities(equations, ORDER, len(letters))
                assert not local or equal
                hit = bool(equal)
                stats[arm][k]["local"] += local
                stats[arm][k]["linear"] += hit
                stats[arm][k]["additional"] += hit and not local
                stats[arm][k]["forced_pairs"] += len(equal)
                if arm == "parker" and k == 16 and hit and not local and example is None:
                    example = {"case": case, **first_certificate(cells, equations, equal[0], ORDER, letters)}
    clean = all(stats[arm][k]["linear"] == 0 for arm in ("cyclic", "affine") for k in DOSES)
    receipt = {"seed": SEED, "doses": DOSES, "pairs": pairs_drawn, "case_count": CASES,
               "packets": CASES * len(DOSES) * len(ARMS), "fixture_checks": fixtures, "statistics": stats,
               "extra_example_at_16": example, "qualified_at_16": clean and stats["parker"][16]["additional"] >= 26,
               "seconds": perf_counter() - start}
    raw = json.dumps(receipt, indent=2) + "\n"
    (OUT / "linear.json").write_text(raw, encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key != "pairs"}, indent=2))


if __name__ == "__main__":
    main()
