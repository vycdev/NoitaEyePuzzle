"""Supply strict groups first and solve the small residual phase partition."""
from argparse import ArgumentParser
from functools import lru_cache
from itertools import combinations
import random
import time

from ortools.sat.python import cp_model

import audit
import phase
import qualify
import screen


def residual(matrices, levels, remaining, groups, cap, deadline):
    calls = 0

    @lru_cache(maxsize=30_000)
    def search(available, k):
        nonlocal calls
        calls += 1
        screen.check_time(deadline)
        if not k:
            return () if not available else None
        if not k <= len(available) <= k * cap:
            return None
        if k == 1:
            return (available,) if phase.genuine(matrices, available, 2) else None
        anchor = min(available, key=lambda a: sum(levels[a][b] <= 2 for b in available))
        neighbors = tuple(b for b in available if b != anchor and levels[anchor][b] <= 2)
        lo = max(1, len(available) - (k - 1) * cap)
        hi = min(cap, len(neighbors) + 1, len(available) - k + 1)
        for size in range(hi, lo - 1, -1):
            for i, followers in enumerate(combinations(neighbors, size - 1)):
                if i % 64 == 0:
                    screen.check_time(deadline)
                if any(levels[a][b] > 2 for a, b in combinations(followers, 2)):
                    continue
                block = tuple(sorted((anchor, *followers)))
                if not phase.genuine(matrices, block, 2):
                    continue
                remainder = tuple(a for a in available if a not in block)
                suffix = search(remainder, k - 1)
                if suffix is not None:
                    return (block, *suffix)
        return None

    blocks = search(tuple(sorted(remaining)), groups)
    return blocks, calls


def sample_columns(columns, n):
    keep = set()
    by_label_size = {}
    for i, block in enumerate(columns):
        if len(block) <= 3:
            keep.add(i)
        else:
            for a in block:
                by_label_size.setdefault((a, len(block)), []).append(i)
    rng = random.Random(2133)
    for a in range(n):
        for size in (4, 5):
            options = by_label_size.get((a, size), [])
            keep.update(rng.sample(options, min(8, len(options))))
    return [columns[i] for i in sorted(keep)]


def solve(bodies, n, k, e, cap, deadline):
    start = time.process_time()
    answer = {"grade": "UNKNOWN", "rounds": []}
    try:
        matrices = phase.independent_directional(bodies, n)
        assert matrices == phase.directional(bodies, n)
        levels = phase.phase_levels(matrices)
        strict = screen.graph(levels, 1)
        catalog = phase.catalog(matrices, strict, cap, deadline)
        used = sample_columns(catalog, n)
        answer.update(catalog_size=len(catalog), sampled_size=len(used))
        model = cp_model.CpModel()
        incidence = [[] for _ in range(n)]
        flags = []
        for i, block in enumerate(used):
            use = model.new_bool_var(f"group_{i}")
            flags.append(use)
            for a in block:
                incidence[a].append(use)
        loose = [model.new_bool_var(f"loose_{a}") for a in range(n)]
        for a in range(n):
            model.add_exactly_one([*incidence[a], loose[a]])
        model.add(sum(flags) == k - e)
        model.add_linear_constraint(sum(loose), e, cap * e)
        clash = screen.independent_certificate({a: set(screen.members(strict[a])) for a in range(n)})
        model.add(sum(loose[a] for a in clash) >= len(clash) - k + e)

        while time.process_time() < deadline:
            solver = cp_model.CpSolver()
            solver.parameters.num_search_workers = 1
            solver.parameters.random_seed = 2133
            solver.parameters.max_time_in_seconds = max(0, deadline - time.process_time())
            status = solver.solve(model)
            if status == cp_model.MODEL_INVALID:
                raise ValueError(solver.response_stats())
            round_ = {"status": solver.status_name(status), "wall": solver.wall_time,
                      "branches": solver.num_branches, "conflicts": solver.num_conflicts}
            answer["rounds"].append(round_)
            if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
                break
            labels = tuple(a for a, x in enumerate(loose) if solver.value(x))
            groups, nodes = residual(matrices, levels, labels, e, cap, deadline)
            round_.update(loose=labels, residual_nodes=nodes, residual_feasible=groups is not None)
            if groups is not None:
                partition = sorted([list(col) for col, flag in zip(used, flags) if solver.value(flag)]
                                   + [list(block) for block in groups])
                witness = phase.replay(bodies, "per_body", partition, matrices, n, k, cap)
                chosen = sum(w["threshold"] == 2 for w in witness)
                assert chosen <= e
                answer.update(grade="SAT", partition=partition, exceptions=chosen, offset_witness=witness)
                break
            # A legal cover of a superset can be restricted to these labels
            # and refined to exactly e groups by peeling off singletons.
            model.add_bool_or(loose[a].Not() for a in labels)
    except screen.Capped:
        answer["budget_reached"] = True
    answer["cpu_seconds"] = time.process_time() - start
    return answer


def controls(deadline):
    checked = {}
    for threshold in (1, 2):
        bodies = (tuple(a for a in range(3) for _ in range(2 * threshold)),)
        matrices = phase.independent_directional(bodies, 3)
        levels = phase.phase_levels(matrices)
        got, _ = residual(matrices, levels, (0, 1, 2), 1, 3, deadline)
        assert (got is not None) == (threshold == 1)
        assert phase.brute_offset(bodies, (0, 1, 2), 2) == (got is not None)
    for i in (1, 10):
        _, cost, _, legal, _ = qualify.plant(i)
        row = solve(legal, 83, 27, cost, 5, min(deadline, time.process_time() + 16))
        assert row["grade"] == "SAT", row
        checked[str(2134000 + i)] = row
    return checked


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    deadline = start + 125
    verified = controls(deadline)
    screen.dump(screen.OUT / "phase_split_controls.json",
                {"utc": args.utc, "rows": verified, "cpu_seconds": time.process_time() - start})
    eye_start = time.process_time()
    eyes = audit.csv_bodies()
    rows = {}
    for e in (3, 4):
        row = solve(eyes, 83, 27, e, 5, min(deadline, time.process_time() + 42))
        rows[str(e)] = row
        print(e, row["grade"], len(row["rounds"]), round(row["cpu_seconds"], 3), flush=True)
    screen.dump(screen.OUT / "phase_split_eye.json",
                {"utc": args.utc, "rows": rows, "cpu_seconds": time.process_time() - eye_start})


if __name__ == "__main__":
    main()
