"""Per-body phase feasibility with optional strict-class anchors."""
from argparse import ArgumentParser
from itertools import combinations
import time

from ortools.sat.python import cp_model

import audit
import phase
from phase_lazy import conflict_sets, first_cut
import qualify
import screen


def decide(bodies, n, k, e, cap, seconds):
    start = time.process_time()
    deadline = start + seconds
    matrices = phase.independent_directional(bodies, n)
    assert matrices == phase.directional(bodies, n)
    levels = phase.phase_levels(matrices)
    witnesses = conflict_sets(levels, deadline)
    anchors = witnesses[0]
    outside = sorted(set(range(n)) - set(anchors))
    extra_slots = k - len(anchors) + (cap - 1) * e
    if extra_slots < 0:
        return {"grade": "UNSAT_BOUND", "anchors": anchors, "cpu_seconds": time.process_time() - start}
    model = cp_model.CpModel()
    appears = [[] for _ in range(n)]
    slots = []

    def add_slot(allowed, threshold, anchor=None, previous=None):
        screen.check_time(deadline)
        i = len(slots)
        use = model.new_bool_var(f"used_{i}")
        members = {a: model.new_bool_var(f"slot_{i}_{a}") for a in allowed}
        if anchor is not None:
            members[anchor] = use
        population = sum(members.values())
        model.add(population >= use)
        model.add(population <= cap * use)
        for a, b in combinations(members, 2):
            if levels[a][b] > threshold:
                model.add_at_most_one(members[a], members[b])
        if previous is not None:
            for a, selector in members.items():
                model.add_bool_or(previous[b] for b in previous if b < a).only_enforce_if(selector)
        for a, choice in members.items():
            appears[a].append(choice)
        slots.append((threshold, members, use))
        return members

    for a in anchors:
        add_slot([b for b in outside if levels[a][b] <= 1], 1, anchor=a)
    previous = None
    for _ in range(extra_slots):
        previous = add_slot(outside, 1, previous=previous)
    previous = None
    for _ in range(e):
        previous = add_slot(range(n), 2, previous=previous)
    for choices in appears:
        model.add_exactly_one(choices)
    model.add(sum(use for _, _, use in slots) == k)
    relaxed_slots = [(members, use) for threshold, members, use in slots if threshold == 2]
    for incompatible in witnesses:
        intersection = sum(members[a] for members, _ in relaxed_slots for a in incompatible)
        model.add(intersection - sum(use for _, use in relaxed_slots) >= len(incompatible) - k)

    traced = []
    cuts = {}
    answer = {"grade": "UNKNOWN", "anchors": anchors, "extra_strict_slots": extra_slots,
              "variables": len(model.proto.variables), "constraints_at_root": len(model.proto.constraints)}
    while time.process_time() < deadline:
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 1
        solver.parameters.random_seed = 2133
        solver.parameters.max_time_in_seconds = max(0, deadline - time.process_time())
        status = solver.solve(model)
        if status == cp_model.MODEL_INVALID:
            raise ValueError(solver.response_stats())
        traced.append({"status": solver.status_name(status), "wall": solver.wall_time,
                       "conflicts": solver.num_conflicts, "branches": solver.num_branches})
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            break
        candidate = [(threshold, sorted(a for a, x in members.items() if solver.value(x)))
                     for threshold, members, use in slots if solver.value(use)]
        latest = {}
        for threshold, block in candidate:
            cut = first_cut(bodies, matrices, block, threshold)
            if cut:
                subset, message = cut
                latest[threshold, subset] = message
        if not latest:
            partition = sorted(block for _, block in candidate)
            offsets = phase.replay(bodies, "per_body", partition, matrices, n, k, cap)
            exceptions = sum(record["threshold"] == 2 for record in offsets)
            assert exceptions <= e
            answer.update(grade="SAT", partition=partition, offset_witness=offsets,
                          exceptions=exceptions)
            break
        for (threshold, subset), message in latest.items():
            if (threshold, subset) in cuts:
                continue
            cuts[threshold, subset] = message
            for slot_threshold, members, _ in slots:
                if slot_threshold == threshold and all(a in members for a in subset):
                    model.add_bool_or(members[a].Not() for a in subset)
    answer.update(rounds=traced, cpu_seconds=time.process_time() - start,
                  cuts=[{"threshold": threshold, "labels": subset, "body": message}
                        for (threshold, subset), message in cuts.items()])
    return answer


def controls():
    small = []
    for threshold in (1, 2):
        bodies = (tuple(a for a in range(3) for _ in range(2 * threshold)),)
        row = decide(bodies, 3, 1, 1, 3, 5)
        if threshold == 1:
            assert row["grade"] == "SAT"
        else:
            assert row["rounds"][-1]["status"] == "INFEASIBLE" and row["cuts"] == [
                {"threshold": 2, "labels": (0, 1, 2), "body": 0}
            ]
        small.append(row)
    planted = []
    for i in (0, 3, 6, 9):
        _, cost, _, legal, violation = qualify.plant(i)
        rows = {}
        for name, bodies in (("legal", legal), ("violation", violation)):
            row = decide(bodies, 83, 27, cost, 5, 12)
            if name == "legal":
                assert row["grade"] == "SAT", (i, row["rounds"], row["cpu_seconds"])
            rows[name] = row
        planted.append(rows)
    return {"tiny": small, "plants": planted}


def panel():
    eyes = audit.csv_bodies()
    result = {}
    for e in (3, 4):
        try:
            row = decide(eyes, 83, 27, e, 5, 35)
        except screen.Capped:
            row = {"grade": "UNKNOWN", "capped_during": "slot construction"}
        result[str(e)] = row
        print(e, row["grade"], len(row.get("cuts", [])), row.get("cpu_seconds"), flush=True)
    return result


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    checked = controls()
    screen.dump(screen.OUT / "phase_anchored_controls.json",
                {"utc": args.utc, "rows": checked, "cpu_seconds": time.process_time() - start})
    eye_start = time.process_time()
    rows = panel()
    screen.dump(screen.OUT / "phase_anchored_eye.json",
                {"utc": args.utc, "rows": rows, "cpu_seconds": time.process_time() - eye_start})


if __name__ == "__main__":
    main()
