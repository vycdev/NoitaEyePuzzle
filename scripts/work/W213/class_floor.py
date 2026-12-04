"""Count classes when every class may run two uses ahead."""
from argparse import ArgumentParser
from itertools import combinations
import json
import time

from ortools.sat.python import cp_model

import audit
import frontier
import pricing
import screen
from work.W019.screen import exact_clique


def class_bound(bodies, priced, n=83, cap=5):
    levels = audit.projection_levels(bodies, n)
    cert = priced["price"]["certificate"]
    assert cert is not None
    scale = cert["scale"]
    weights = cert["weights"]
    maxima = {-1: None, 0: None, 1: None}
    count = 0
    for block in frontier.independent_cliques(levels, 2, cap):
        weight = sum(weights[a] for a in block)
        cost = frontier.column_cost(levels, block)
        assert weight + cert["intercept"] <= scale * cost
        record = (weight, tuple(sorted(block)))
        maxima[cost] = max(record, maxima[cost] or record)
        maxima[-1] = max(record, maxima[-1] or record)
        count += 1
    assert count == sum(priced["audited_cost_counts"].values())
    capacity, attaining = maxima[-1]
    total = sum(weights)
    assert total > 0 and capacity > 0
    assert total + 27 * cert["intercept"] == cert["objective"]
    return {"lower": -(-total // capacity), "total_weight": total, "capacity": capacity,
            "attaining_class": attaining, "all_columns_checked": count}, levels


def broad_clique(levels, cpu=12):
    strict = {a: {b for b, value in enumerate(row) if b != a and value <= 2}
              for a, row in enumerate(levels)}
    clash = {a: set(strict) - strict[a] - {a} for a in strict}
    order = sorted(clash, key=lambda a: (-len(clash[a]), a))
    incumbent = screen.independent_certificate(strict)
    start = time.process_time()
    trials = []
    while time.process_time() - start < cpu:
        target = len(incumbent) + 1
        status, found, nodes, seconds = exact_clique(clash, order, target, cpu - (time.process_time() - start))
        trials.append({"target": target, "status": status, "nodes": nodes, "cpu_seconds": seconds})
        if status != "found":
            break
        incumbent = found
    assert all(levels[a][b] > 2 for a, b in combinations(incumbent, 2))
    return {"labels": incumbent, "trials": trials, "size": len(incumbent)}


def witness_cover(bodies, lower, n=83, k=27, cap=5):
    start = time.process_time()
    deadline = start + 35
    _, columns, costs, matrix = frontier.columns_and_matrix(bodies, n, cap, deadline)
    _, indexes, hints = pricing.price(columns, costs, matrix, n, k, cap, deadline)
    model = cp_model.CpModel()
    incident = [[] for _ in range(n)]
    blocks, flags, savings = [], [], []
    for i in indexes:
        block = columns[i]
        if len(block) > 1:
            flag = model.new_bool_var(f"block_{i}")
            if i in hints:
                model.add_hint(flag, 1)
            blocks.append(block)
            flags.append(flag)
            savings.append((len(block) - 1) * flag)
            for a in block:
                incident[a].append(flag)
    for choices in incident:
        if len(choices) > 1:
            model.add_at_most_one(choices)
    score = sum(savings)
    model.add(score <= n - lower)
    model.maximize(score)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 2133
    solver.parameters.max_time_in_seconds = min(20, deadline - time.process_time())
    screen.check_time(deadline)
    status = solver.solve(model)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(solver.response_stats())
    row = {"status": solver.status_name(status), "sampled_columns": len(blocks),
           "wall_solver_seconds": solver.wall_time}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        partition = [list(block) for block, x in zip(blocks, flags) if solver.value(x)]
        placed = set(sum(partition, []))
        partition.extend([a] for a in range(n) if a not in placed)
        upper = len(partition)
        assert max(audit.replay_partition(bodies, partition, n, upper, cap)) <= 2
        assert upper >= lower
        row.update(upper=upper, partition=sorted(partition))
    row["cpu_seconds"] = time.process_time() - start
    return row


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    priced = json.loads((screen.OUT / "priced_panel.json").read_text())
    eyes = audit.csv_bodies()
    assert eyes == screen.read_eyes()
    report = []
    for packet in priced["rows"]:
        seed = packet["seed"]
        if seed is None:
            bodies = eyes
        else:
            cutoff, bins = (24, 3) if seed >= 2133100 else (0, 1)
            bodies, _ = audit.shuffle_again(eyes, seed, cutoff=cutoff, bins=bins)
        assert screen.signature(bodies) == packet["body_signature"]
        bound, levels = class_bound(bodies, packet)
        row = {"seed": seed, "weight_bound": bound}
        if seed is None:
            clique = broad_clique(levels)
            lower = max(clique["size"], bound["lower"])
            row["clique"] = clique
            row["lower"] = lower
            row["witness"] = witness_cover(bodies, lower)
            row["exact"] = row["witness"].get("upper") == row["lower"]
        report.append(row)
        print(seed, bound["lower"], row.get("clique", {}).get("size"),
              row.get("witness", {}).get("upper"), flush=True)
    screen.dump(screen.OUT / "class_floor.json",
                {"utc": args.utc, "rows": report, "cpu_seconds": time.process_time() - start})


if __name__ == "__main__":
    main()
