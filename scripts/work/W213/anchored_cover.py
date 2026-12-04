"""Minimum-class witness search anchored by a lead-two incompatibility clique."""
from argparse import ArgumentParser
from itertools import combinations
import json
import time

from ortools.sat.python import cp_model

import audit
import qualify
import screen


def decide(levels, anchors, k, cap, seconds, certificate=None):
    start = time.process_time()
    n = len(levels)
    assert all(levels[a][b] > 2 for a, b in combinations(anchors, 2))
    reserve = anchors + [None] * (k - len(anchors))
    others = sorted(set(range(n)) - set(anchors))
    model = cp_model.CpModel()
    appears = {a: [] for a in others}
    slots = []
    for c, anchor in enumerate(reserve):
        allowed = {a: model.new_bool_var(f"slot_{c}_{a}") for a in others
                   if anchor is None or levels[a][anchor] <= 2}
        slots.append(allowed)
        for a, x in allowed.items():
            appears[a].append(x)
        cards = sum(allowed.values())
        if anchor is None:
            model.add(cards >= 1)
        model.add(cards <= cap - int(anchor is not None))
        for a, b in combinations(allowed, 2):
            if levels[a][b] > 2:
                model.add_at_most_one(allowed[a], allowed[b])
        if certificate is not None:
            weights, capacity, total = certificate
            mass = sum(weights[a] * x for a, x in allowed.items())
            if anchor is not None:
                mass += weights[anchor]
            model.add_linear_constraint(mass, total - (k - 1) * capacity, capacity)
        if c > len(anchors):
            prev = slots[c - 1]
            for a, x in allowed.items():
                model.add_bool_or(prev[b] for b in prev if b < a).only_enforce_if(x)
    for choices in appears.values():
        model.add_exactly_one(choices)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 2133
    remaining = seconds - (time.process_time() - start)
    if remaining <= 0:
        return {"solver_status": "UNKNOWN", "cpu_seconds": time.process_time() - start}
    solver.parameters.max_time_in_seconds = remaining
    status = solver.solve(model)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(solver.response_stats())
    row = {"solver_status": solver.status_name(status), "cpu_seconds": time.process_time() - start,
           "wall_solver_seconds": solver.wall_time, "branches": solver.num_branches,
           "conflicts": solver.num_conflicts, "variables": len(model.proto.variables),
           "constraints": len(model.proto.constraints)}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        partition = [[a for a, x in slot.items() if solver.value(x)] for slot in slots]
        for group, anchor in zip(partition, reserve, strict=True):
            if anchor is not None:
                group.append(anchor)
            group.sort()
        assert len(partition) == k and sorted(sum(partition, [])) == list(range(n))
        row["partition"] = sorted(partition)
    return row


def verify_small():
    counts = {"SAT": 0, "UNSAT": 0}
    for i in range(12):
        groups, _, _, valid, invalid = qualify.plant(i)
        anchors = sorted(min(group) for group in groups)
        for bodies, legal in ((valid, True), (invalid, i < 6)):
            levels = audit.projection_levels(bodies, 83)
            row = decide(levels, anchors, 27, 5, 2)
            assert row["solver_status"] == ("OPTIMAL" if legal else "INFEASIBLE")
            if legal:
                assert max(audit.replay_partition(bodies, row["partition"], 83, 27, 5)) <= 2
            counts["SAT" if legal else "UNSAT"] += 1
    return counts


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    controls = verify_small()
    floor = json.loads((screen.OUT / "class_floor.json").read_text())["rows"][0]
    priced = json.loads((screen.OUT / "priced_panel.json").read_text())["rows"][0]
    eyes = audit.csv_bodies()
    assert screen.signature(eyes) == priced["body_signature"]
    levels = audit.projection_levels(eyes, 83)
    weights = priced["price"]["certificate"]["weights"]
    features = (weights, floor["weight_bound"]["capacity"], sum(weights))
    assert features[2] == floor["weight_bound"]["total_weight"]
    lower, upper = floor["lower"], floor["witness"]["upper"]
    anchors = sorted(floor["clique"]["labels"])
    rows = []
    deadline = time.process_time() + 75
    for target in range(lower, upper):
        remaining = deadline - time.process_time()
        if remaining <= 0:
            break
        row = decide(levels, anchors, target, 5, min(18, remaining), features)
        row["class_count"] = target
        rows.append(row)
        print(target, row["solver_status"], round(row["cpu_seconds"], 3), flush=True)
        if row.get("partition"):
            assert max(audit.replay_partition(eyes, row["partition"], 83, target, 5)) <= 2
            upper = target
            break
    screen.dump(screen.OUT / "anchored_cover.json",
                {"utc": args.utc, "lower": lower, "upper": upper, "rows": rows,
                 "controls": controls, "cpu_seconds": time.process_time() - start})


if __name__ == "__main__":
    main()
