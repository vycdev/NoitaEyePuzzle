"""Price every legal zero-reset class, then seek constructive packing witnesses."""
from argparse import ArgumentParser
from collections import Counter
import json
import random
import time
import warnings

import numpy as np
from ortools.sat.python import cp_model
from scipy.optimize import linprog, OptimizeWarning
from scipy.sparse import csc_matrix, hstack

import audit
import frontier
import qualify
import screen

SCALE = frontier.SCALE
CELL_CPU = 25
PRICE_CPU = 10
PACK_WALL = 12


def indexes(columns, costs, n, cap, deadline):
    padded = np.full((len(columns), cap), n, dtype=np.int16)
    incident = [[] for _ in range(n)]
    by_size = [[[] for _ in range(cap + 1)] for _ in range(n)]
    keep = set()
    for i, block in enumerate(columns):
        if i % 1024 == 0:
            screen.check_time(deadline)
        padded[i, :len(block)] = block
        if len(block) <= 2 or not costs[i]:
            keep.add(i)
        for label in block:
            incident[label].append(i)
            by_size[label][len(block)].append(i)
    rng = random.Random(2133)
    for lists in by_size:
        for block_size in range(3, cap + 1):
            values = lists[block_size]
            keep.update(rng.sample(values, min(8, len(values))))
    return padded, [np.asarray(index, dtype=np.intp) for index in incident], keep


def rounded_dual(float_dual, padded, costs, k):
    weights = np.asarray([round(SCALE * y) for y in float_dual], dtype=np.int64)
    with_sentinel = weights.copy()
    with_sentinel[-1] = 0
    exact_slack = SCALE * costs - with_sentinel[padded].sum(axis=1)
    z = min(weights[-1], int(exact_slack.min()))
    num = int(weights[:-1].sum() + k * z)
    return {"status": 0, "weights": weights[:-1].tolist(), "intercept": int(z), "scale": SCALE,
            "objective": num, "ceiling": (num + SCALE - 1) // SCALE}


def price(columns, costs, matrix, n, k, cap, deadline):
    start = time.process_time()
    limit = min(deadline, start + PRICE_CPU)
    padded, incident, chosen = indexes(columns, costs, n, cap, limit)
    obj = np.asarray(costs, dtype=np.int64)
    artificial = csc_matrix(([-1.0], ([n], [0])), shape=(n + 1, 1))
    rhs = np.asarray([1] * n + [k])
    answer = {"status": "incomplete", "iterations": 0, "certificate": None, "trace": []}
    primal_hint = {}
    for step in range(24):
        remaining = limit - time.process_time()
        if remaining <= 0:
            break
        ids = np.asarray(sorted(chosen), dtype=np.intp)
        master = hstack([matrix[:, ids], artificial], format="csc")
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options detected.*")
            lp = linprog(np.r_[obj[ids], 100], A_eq=master, b_eq=rhs, method="highs",
                         options={"time_limit": min(remaining, 3), "threads": 1})
        if not lp.success:
            answer["status"] = f"master_status_{lp.status}"
            break
        primal_hint = {int(i): float(x) for i, x in zip(ids, lp.x[:-1]) if x > 0.5}
        dual = lp.eqlin.marginals
        cert = rounded_dual(dual, padded, obj, k)
        if answer["certificate"] is None or cert["objective"] > answer["certificate"]["objective"]:
            answer["certificate"] = cert

        alpha = dual.copy()
        alpha[-1] = 0
        violations = alpha[padded].sum(axis=1) + dual[-1] - obj
        worst = float(violations.max())
        row = {"columns": len(ids), "master_objective": lp.fun, "artificial": float(lp.x[-1]),
               "max_full_violation": worst, "auditable_dual": cert["objective"]}
        answer["trace"].append(row)
        answer["iterations"] = step + 1
        if worst <= 1e-8:
            answer["status"] = "complete"
            break

        violations[ids] = -np.inf
        omitted = np.flatnonzero(violations > 1e-8)
        if not len(omitted):
            answer["status"] = "numerical_tolerance"
            break
        if len(omitted) > 256:
            select = np.argpartition(violations[omitted], -256)[-256:]
            omitted = omitted[select]
        chosen.update(omitted.tolist())
        for neighbors in incident:
            local = int(neighbors[np.argmax(violations[neighbors])])
            if violations[local] > 1e-8:
                chosen.add(local)
    answer["seconds"] = time.process_time() - start
    return answer, sorted(chosen), primal_hint


def find_packing(columns, costs, indexes, hints, n, k, lower, deadline):
    model = cp_model.CpModel()
    incident = [[] for _ in range(n)]
    eligible, selected, spending, savings = [], [], [], []
    for i in indexes:
        block = columns[i]
        if len(block) == 1:
            continue
        x = model.new_bool_var(f"block_{i}")
        eligible.append(i)
        selected.append(x)
        if i in hints:
            model.add_hint(x, 1)
        if costs[i]:
            spending.append(x)
        savings.append((len(block) - 1) * x)
        for a in block:
            incident[a].append(x)
    for choices in incident:
        if len(choices) > 1:
            model.add_at_most_one(choices)
    model.add(sum(savings) >= n - k)
    if lower:
        model.add(sum(spending) >= lower)
    model.minimize(sum(spending))
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 2133
    screen.check_time(deadline)
    remaining = deadline - time.process_time()
    if remaining <= 0:
        raise screen.Capped
    solver.parameters.max_time_in_seconds = min(PACK_WALL, remaining)
    status = solver.solve(model)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(solver.response_stats())
    row = {"solver_status": solver.status_name(status), "sampled_columns": len(eligible),
           "branches": solver.num_branches, "conflicts": solver.num_conflicts,
           "solver_wall_seconds": solver.wall_time}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        partition = [list(columns[i]) for i, x in zip(eligible, selected) if solver.value(x)]
        used = set(sum(partition, []))
        partition.extend([a] for a in range(n) if a not in used)
        while len(partition) < k:
            first = max(partition, key=len)
            partition.append([first.pop()])
        row["partition"] = sorted(partition)
    return row


def evaluate(bodies, n=83, k=27, cap=5):
    start = time.process_time()
    deadline = start + CELL_CPU
    report = {"body_signature": screen.signature(bodies)}
    try:
        independent = audit.projection_levels(bodies, n)
        levels, columns, costs, matrix = frontier.columns_and_matrix(bodies, n, cap, deadline)
        assert independent == levels
        price_row, indexes, hints = price(columns, costs, matrix, n, k, cap, deadline)
        report["price"] = price_row
        cert = price_row["certificate"] or {"status": 1}
        counts = frontier.verify_certificate(independent, cert, len(columns), n, k, cap, deadline)
        report["audited_cost_counts"] = counts
        report["lower"] = max(0, cert.get("ceiling", 0))
        if report["lower"] > k:
            report["grade"] = "UNSAT_BOUND"
        else:
            solution = find_packing(columns, costs, indexes, hints, n, k, report["lower"], deadline)
            report["packing"] = solution
            if solution.get("partition"):
                maxima = audit.replay_partition(bodies, solution["partition"], n, k, cap)
                assert max(maxima) <= 2
                report["upper"] = maxima.count(2)
                assert report["upper"] >= report["lower"]
                report["grade"] = "EXACT" if report["upper"] == report["lower"] else "INTERVAL"
            else:
                report["grade"] = "LOWER_ONLY"
    except screen.Capped:
        report["grade"] = "CAPPED"
    report["cpu_seconds"] = time.process_time() - start
    return report


def controls():
    checked = []
    for i in range(12):
        _, cost, _, valid, invalid = qualify.plant(i)
        base = evaluate(valid)
        assert base["grade"] == "EXACT" and base["upper"] == cost, base
        fault = evaluate(invalid)
        if i < 6:
            assert fault["grade"] == "EXACT" and fault["upper"] == cost + 1, fault
        else:
            assert fault["grade"] == "UNSAT_BOUND", fault
        checked.append({"seed": 2134000 + i, "legal": base, "violation": fault})
    return checked


def panel():
    eyes = screen.read_eyes()
    assert eyes == audit.csv_bodies()
    rows = []
    for seed in [None, *range(2133000, 2133004), *range(2133100, 2133104)]:
        cutoff, bins = (24, 3) if seed is not None and seed >= 2133100 else (0, 1)
        if seed is None:
            bodies = eyes
        else:
            bodies, attempts = audit.shuffle_again(eyes, seed, cutoff=cutoff, bins=bins)
            assert (bodies, attempts) == screen.read_shuffle(eyes, seed, cutoff=cutoff, bins=bins)
        row = evaluate(bodies)
        row["seed"] = seed
        rows.append(row)
        print(seed, row.get("lower"), row.get("upper"), row["grade"],
              round(row["cpu_seconds"], 3), flush=True)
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
        validated = json.loads((screen.OUT / "priced_controls.json").read_text())
        assert len(validated["rows"]) == 12
        rows = panel()
    screen.dump(screen.OUT / f"priced_{args.stage}.json",
                {"utc": args.utc, "rows": rows, "cpu_seconds": time.process_time() - start})
    print(args.stage, time.process_time() - start, flush=True)


if __name__ == "__main__":
    main()
