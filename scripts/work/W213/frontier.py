"""Find the minimum number of lead-two classes in a zero-reset exact cover."""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from itertools import combinations
import json
import math
import time
import warnings

import numpy as np
from ortools.sat.python import cp_model
from scipy.optimize import linprog, OptimizeWarning
from scipy.sparse import csc_matrix

import audit
import qualify
import screen

SCALE = 1_000_000
CELL_CPU = 30
LP_LIMIT = 8
SAT_LIMIT = 18


def independent_cliques(levels, limit, cap):
    """Use degree order and set intersection, instead of numeric bits."""
    n = len(levels)
    neighbors = [{b for b in range(n) if b != a and levels[a][b] <= limit} for a in range(n)]
    order = sorted(range(n), key=lambda a: (-len(neighbors[a]), a))
    rank = {a: i for i, a in enumerate(order)}

    def descend(pre, rem):
        for v in sorted(rem, key=rank.__getitem__):
            rem.remove(v)
            full = (*pre, v)
            yield full
            if len(full) < cap:
                yield from descend(full, rem & neighbors[v])

    yield from descend((), set(order))


def strict_minimum(levels, cap, deadline):
    n = len(levels)
    columns = [[] for _ in range(n)]
    for block in independent_cliques(levels, 1, cap):
        mask = sum(1 << a for a in block)
        for a in block:
            columns[a].append(mask)
    adjacency = [{b for b in range(n) if a != b and levels[a][b] <= 1} for a in range(n)]
    remaining = set(range(n))
    components = []
    while remaining:
        reached = {min(remaining)}
        frontier = reached.copy()
        while frontier:
            adjacent = set().union(*(adjacency[a] for a in frontier))
            frontier = adjacent - reached
            reached |= frontier
        remaining -= reached
        components.append(sum(1 << a for a in reached))

    @lru_cache(maxsize=200_000)
    def minimum(mask):
        if not mask:
            return 0
        if minimum.cache_info().misses % 1024 == 0:
            screen.check_time(deadline)
        a = (mask & -mask).bit_length() - 1
        return 1 + min(minimum(mask ^ col) for col in columns[a] if mask & col == col)

    answer = sum(minimum(component) for component in components)
    return {"minimum": answer, "states": minimum.cache_info().misses,
            "component_sizes": sorted((c.bit_count() for c in components), reverse=True)}


def column_cost(levels, block):
    return int(any(levels[a][b] > 1 for a, b in combinations(block, 2)))


def columns_and_matrix(bodies, n, cap, deadline):
    levels = screen.pair_levels(bodies, n).tolist()
    adjacency = screen.graph(levels, 2)
    columns = []
    costs = []
    for i, block in enumerate(screen.cliques(adjacency, (1 << n) - 1, cap)):
        if i % 1024 == 0:
            screen.check_time(deadline)
        columns.append(block)
        costs.append(column_cost(levels, block))
    rows, col_ptr = [], [0]
    for block in columns:
        rows.extend((*block, n))
        col_ptr.append(len(rows))
    mat = csc_matrix((np.ones(len(rows)), np.asarray(rows), np.asarray(col_ptr)),
                     shape=(n + 1, len(columns)))
    return levels, columns, costs, mat


def lower_certificate(columns, costs, matrix, n, k, deadline):
    screen.check_time(deadline)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options detected.*")
        lp = linprog(costs, A_eq=matrix, b_eq=np.asarray([1] * n + [k]), method="highs",
                     options={"time_limit": min(LP_LIMIT, deadline - time.process_time()), "threads": 1})
    if not lp.success:
        return {"status": int(lp.status), "message": lp.message}
    weights = [round(SCALE * value) for value in lp.eqlin.marginals[:-1]]
    intercept = min(round(SCALE * lp.eqlin.marginals[-1]),
                    min(SCALE * cost - sum(weights[a] for a in block)
                        for block, cost in zip(columns, costs)))
    lower = sum(weights) + k * intercept
    return {"status": 0, "weights": weights, "intercept": intercept, "scale": SCALE,
            "objective": lower, "ceiling": (lower + SCALE - 1) // SCALE,
            "float_objective": lp.fun}


def upper_cover(columns, costs, n, k, deadline):
    model = cp_model.CpModel()
    used = []
    incident = [[] for _ in range(n)]
    for j, block in enumerate(columns):
        if j % 1024 == 0:
            screen.check_time(deadline)
        selected = model.new_bool_var(f"set_{j}")
        used.append(selected)
        for a in block:
            incident[a].append(selected)
    for choices in incident:
        model.add_exactly_one(choices)
    model.add(sum(used) == k)
    model.minimize(sum(u for u, cost in zip(used, costs) if cost))
    screen.check_time(deadline)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 2133
    solver.parameters.max_time_in_seconds = min(SAT_LIMIT, deadline - time.process_time())
    status = solver.solve(model)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(solver.response_stats())
    row = {"status": solver.status_name(status), "branches": solver.num_branches,
           "conflicts": solver.num_conflicts, "solver_wall_seconds": solver.wall_time}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        row.update(upper=round(solver.objective_value),
                   partition=sorted([list(block) for block, use in zip(columns, used) if solver.value(use)]))
    if status != cp_model.INFEASIBLE:
        row["solver_reported_lower"] = solver.best_objective_bound
    return row


def verify_certificate(levels, lp, count, n, k, cap, deadline):
    checked = 0
    costs = Counter()
    for block in independent_cliques(levels, 2, cap):
        if checked % 1024 == 0:
            screen.check_time(deadline)
        cost = int(max((levels[a][b] for a, b in combinations(block, 2)), default=0) == 2)
        costs[cost] += 1
        if lp["status"] == 0:
            assert sum(lp["weights"][a] for a in block) + lp["intercept"] <= lp["scale"] * cost
        checked += 1
    assert checked == count
    if lp["status"] == 0:
        assert len(lp["weights"]) == n
        numerator = sum(lp["weights"]) + k * lp["intercept"]
        assert numerator == lp["objective"] and math.ceil(numerator / lp["scale"]) == lp["ceiling"]
    return costs


def evaluate(bodies, n=83, k=27, cap=5):
    start = time.process_time()
    deadline = start + CELL_CPU
    row = {"body_signature": screen.signature(bodies)}
    try:
        # Keep a separate route to the pair levels for all certificate checks.
        second_levels = audit.projection_levels(bodies, n)
        levels, columns, costs, mat = columns_and_matrix(bodies, n, cap, deadline)
        assert levels == second_levels
        row["columns"] = dict(sorted(Counter(map(len, columns)).items()))
        row["strict_minimum"] = strict_minimum(second_levels, cap, deadline)
        row["lp"] = lower_certificate(columns, costs, mat, n, k, deadline)
        row["audited_cost_counts"] = verify_certificate(second_levels, row["lp"], len(columns), n, k, cap, deadline)
        row["certified_lower"] = max(0, (row["strict_minimum"]["minimum"] - k + cap - 2) // (cap - 1))
        if row["lp"]["status"] == 0:
            row["certified_lower"] = max(row["certified_lower"], row["lp"]["ceiling"])
        row["search"] = upper_cover(columns, costs, n, k, deadline)
        if "partition" in row["search"]:
            maxima = audit.replay_partition(bodies, row["search"]["partition"], n, k, cap)
            assert max(maxima) <= 2 and maxima.count(2) == row["search"]["upper"]
            assert row["certified_lower"] <= row["search"]["upper"]
            row["size_profile"] = Counter(map(len, row["search"]["partition"]))
            row["minimum_exact"] = row["certified_lower"] == row["search"]["upper"]
    except screen.Capped:
        row["capped"] = True
    row["cpu_seconds"] = time.process_time() - start
    return row


def controls():
    checked = []
    for i in range(12):
        _, cost, _, valid, invalid = qualify.plant(i)
        base = evaluate(valid)
        assert base["minimum_exact"] and base["search"]["upper"] == cost, base
        fault = evaluate(invalid)
        if i < 6:
            assert fault["minimum_exact"] and fault["search"]["upper"] == cost + 1, fault
        else:
            assert fault["search"]["status"] == "INFEASIBLE" and fault["lp"]["status"] == 2, fault
        checked.append({"seed": 2134000 + i, "legal": base, "violation": fault})
    return checked


def panel():
    eyes = screen.read_eyes()
    assert eyes == audit.csv_bodies()
    manifest = json.loads((screen.OUT / "panel.json").read_text())
    rows = []
    for name in manifest["packets"]:
        root = json.loads((screen.OUT / name).read_text())
        seed = root["seed"]
        bodies = eyes if seed is None else audit.shuffle_again(eyes, seed)[0]
        assert screen.signature(bodies) == root["body_signature"]
        result = evaluate(bodies)
        result.update(seed=seed, arm="eye" if seed is None else "whole")
        rows.append(result)
        print(result["arm"], seed, result.get("certified_lower"),
              result.get("search", {}).get("upper"), round(result["cpu_seconds"], 3), flush=True)
    for seed in range(2133100, 2133116):
        bodies, attempts = screen.read_shuffle(eyes, seed, cutoff=24, bins=3)
        assert (bodies, attempts) == audit.shuffle_again(eyes, seed, cutoff=24, bins=3)
        result = evaluate(bodies)
        result.update(seed=seed, arm="prefix24_thirds", shuffle_attempts=attempts)
        rows.append(result)
        print(result["arm"], seed, result.get("certified_lower"),
              result.get("search", {}).get("upper"), round(result["cpu_seconds"], 3), flush=True)
    return rows


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("controls", "panel"))
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    if args.stage == "controls":
        rows = controls()
    else:
        qualification = json.loads((screen.OUT / "frontier_controls.json").read_text())
        assert len(qualification["rows"]) == 12
        rows = panel()
    screen.dump(screen.OUT / f"frontier_{args.stage}.json",
                {"utc": args.utc, "rows": rows, "cpu_seconds": time.process_time() - start})
    print(args.stage, len(rows), time.process_time() - start, flush=True)


if __name__ == "__main__":
    main()
