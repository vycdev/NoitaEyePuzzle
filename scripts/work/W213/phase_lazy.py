"""Per-body phase feasibility using exact, literal-verified class cuts."""
from argparse import ArgumentParser
from itertools import combinations
import json
import random
import time

from ortools.sat.python import cp_model

import audit
import phase
import qualify
import screen
from work.W019.screen import exact_clique


def conflict_sets(levels, deadline):
    n = len(levels)
    graph = {a: {b for b in range(n) if levels[a][b] > 1} for a in range(n)}
    compat = {a: set(range(n)) - graph[a] - {a} for a in range(n)}
    best = screen.independent_certificate(compat)
    witnesses = {tuple(best)}
    for _ in range(4):
        remaining = deadline - time.process_time()
        if remaining <= 1:
            break
        order = sorted(graph, key=lambda a: (-len(graph[a]), a))
        status, found, _, _ = exact_clique(graph, order, len(best) + 1, min(2, remaining - 0.5))
        if status != "found":
            break
        best = sorted(found)
        witnesses.add(tuple(best))

    rng = random.Random(2133)
    for _ in range(128):
        order = list(range(n))
        rng.shuffle(order)
        rank = {v: i for i, v in enumerate(order)}
        subset = [order[0]]
        candidates = set(graph[subset[0]])
        while candidates:
            a = max(candidates, key=lambda v: (len(graph[v] & candidates), rank[v]))
            subset.append(a)
            candidates &= graph[a]
        witnesses.add(tuple(sorted(subset)))
    strongest = sorted(witnesses, key=lambda s: (-len(s), s))[:32]
    assert all(levels[a][b] > 1 for s in strongest for a, b in combinations(s, 2))
    return strongest


def first_cut(bodies, matrices, block, threshold):
    for body_index, (body, matrix) in enumerate(zip(bodies, matrices, strict=True)):
        if phase.initial_counts(matrix, block, threshold) is not None:
            continue
        for size in range(1, len(block) + 1):
            for subset in combinations(block, size):
                if phase.initial_counts(matrix, subset, threshold) is None:
                    assert not phase.brute_offset((body,), subset, threshold)
                    return subset, body_index
    return None


def lazy(bodies, matrices, n, k, e, cap, seconds):
    start = time.process_time()
    deadline = start + seconds
    levels = phase.phase_levels(matrices)
    strict = screen.graph(levels, 1)
    broad = screen.graph(levels, 2)
    witnesses = conflict_sets(levels, deadline)
    exact_columns = phase.catalog(matrices, strict, cap, deadline)
    model = cp_model.CpModel()
    incident = [[] for _ in range(n)]
    strict_flags = []
    for index, col in enumerate(exact_columns):
        if index % 1024 == 0:
            screen.check_time(deadline)
        x = model.new_bool_var(f"strict_{index}")
        strict_flags.append(x)
        for a in col:
            incident[a].append(x)
    slots, occupied = [], []
    forbidden = [(a, b) for a, b in combinations(range(n), 2) if levels[a][b] > 2]
    for j in range(e):
        selectors = [model.new_bool_var(f"relax_{j}_{a}") for a in range(n)]
        use = model.new_bool_var(f"used_{j}")
        model.add(sum(selectors) >= use)
        model.add(sum(selectors) <= cap * use)
        for a, b in forbidden:
            model.add_bool_or(selectors[a].Not(), selectors[b].Not())
        if slots:
            for a, select in enumerate(selectors):
                model.add_bool_or(slots[-1][:a]).only_enforce_if(select)
        occupied.append(use)
        slots.append(selectors)
        for j, select in enumerate(selectors):
            incident[j].append(select)
    for choices in incident:
        model.add_exactly_one(choices)
    model.add(sum(strict_flags) + sum(occupied) == k)
    for known in witnesses:
        model.add(sum(slot[a] for slot in slots for a in known) - sum(occupied) >= len(known) - k)

    cuts = {}
    rounds = []
    answer = {"grade": "UNKNOWN", "strict_columns": len(exact_columns), "clash_sets": witnesses}
    while time.process_time() < deadline:
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 1
        solver.parameters.random_seed = 2133
        solver.parameters.max_time_in_seconds = max(0, deadline - time.process_time())
        status = solver.solve(model)
        if status == cp_model.MODEL_INVALID:
            raise ValueError(solver.response_stats())
        rounds.append({"status": solver.status_name(status), "wall": solver.wall_time,
                       "conflicts": solver.num_conflicts, "branches": solver.num_branches})
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            break
        relaxed = [[a for a, x in enumerate(slot) if solver.value(x)]
                   for slot, use in zip(slots, occupied) if solver.value(use)]
        latest = [found for col in relaxed if (found := first_cut(bodies, matrices, col, 2))]
        if not latest:
            strict = [list(col) for col, flag in zip(exact_columns, strict_flags) if solver.value(flag)]
            partition = sorted(strict + relaxed)
            replayed = phase.replay(bodies, "per_body", partition, matrices, n, k, cap)
            count = sum(x["threshold"] == 2 for x in replayed)
            assert count <= e
            answer.update(grade="SAT", partition=partition, offset_witness=replayed, exceptions=count)
            break
        for bad, panel in latest:
            if bad not in cuts:
                cuts[bad] = panel
                for slot in slots:
                    model.add_bool_or([slot[a].Not() for a in bad])
    answer.update(rounds=rounds, cuts=[{"labels": a, "panel": panel} for a, panel in cuts.items()],
                  cpu_seconds=time.process_time() - start)
    return answer


def controls():
    small = []
    for threshold in (1, 2):
        bodies = (tuple(a for a in range(3) for _ in range(2 * threshold)),)
        matrices = phase.directional(bodies, 3)
        cut = first_cut(bodies, matrices, (0, 1, 2), threshold)
        assert cut == ((0, 1, 2), 0)
        row = lazy(bodies, matrices, 3, 1, 1, 3, 5)
        if threshold == 1:
            assert row["grade"] == "SAT"
        else:
            assert row["rounds"][-1]["status"] == "INFEASIBLE" and row["cuts"] == [
                {"labels": (0, 1, 2), "panel": 0}
            ]
        small.append(row)
    planted = []
    for i in (0, 3, 6, 9):
        groups, e, _, legal, violation = qualify.plant(i)
        rows = {}
        for label, bodies in (("legal", legal), ("violation", violation)):
            matrices = phase.directional(bodies, 83)
            assert matrices == phase.independent_directional(bodies, 83)
            row = lazy(bodies, matrices, 83, 27, e, 5, 18)
            print("plant", i, label, row["grade"],
                  round(row["cpu_seconds"], 3), flush=True)
            if label == "legal":
                assert row["grade"] == "SAT", (i, row["rounds"], row["cpu_seconds"])
            rows[label] = row
        planted.append(rows)
    return {"tiny": small, "plants": planted}


def panel():
    eyes = audit.csv_bodies()
    matrices = phase.directional(eyes, 83)
    assert matrices == phase.independent_directional(eyes, 83)
    decisions = {}
    for ceiling in (3, 4):
        result = lazy(eyes, matrices, 83, 27, ceiling, 5, 60)
        decisions[str(ceiling)] = result
        print(ceiling, result["grade"], len(result["cuts"]), round(result["cpu_seconds"], 3), flush=True)
    return decisions


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("controls", "panel"))
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    if args.stage == "controls":
        rows = controls()
    else:
        validated = json.loads((screen.OUT / "phase_lazy_controls.json").read_text())
        assert len(validated["rows"]["plants"]) == 4
        rows = panel()
    screen.dump(screen.OUT / f"phase_lazy_{args.stage}.json",
                {"utc": args.utc, "rows": rows, "cpu_seconds": time.process_time() - start})
    print(args.stage, time.process_time() - start, flush=True)


if __name__ == "__main__":
    main()
