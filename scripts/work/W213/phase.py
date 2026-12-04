"""Sensitivity to shared or panel-specific initial alias counts."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, product
import json
import time

import numpy as np
from ortools.sat.python import cp_model

import audit
from anchored_sat import decide as anchored_decide
import qualify
import screen

CPU_PACKET = 90
CELL_LIMIT = 18
SCOPES = ("shared", "per_body")


def directional(bodies, n):
    result = []
    for body in bodies:
        increments = np.zeros((len(body) + 1, n), dtype=np.int16)
        increments[np.arange(1, len(body) + 1), np.asarray(body, dtype=np.intp)] = 1
        counts = increments.cumsum(axis=0, dtype=np.int16)
        pairs = counts[:, :, None] - counts[:, None, :]
        result.append(pairs.max(axis=0).tolist())
    return result


def independent_directional(bodies, n):
    result = []
    for body in bodies:
        projected = [None] * n
        for a in range(n):
            projected[a] = [i for i, label in enumerate(body) if a == label]
        matrix = [[0] * n for _ in range(n)]
        for a, b in combinations(range(n), 2):
            events = sorted([(i, -1) for i in projected[b]] + [(i, 1) for i in projected[a]])
            current = 0
            for _, delta in events:
                current += delta
                matrix[a][b] = max(matrix[a][b], current)
                matrix[b][a] = max(matrix[b][a], -current)
        result.append(matrix)
    return result


def contexts(matrices, scope):
    if scope == "per_body":
        return matrices
    return [np.max(matrices, axis=0).tolist()]


def initial_counts(matrix, block, threshold):
    """Shortest-path potential. An update on the last pass proves a negative cycle."""
    offset = dict.fromkeys(block, 0)
    for _ in block:
        changed = False
        for a in block:
            for b in block:
                if a != b:
                    value = offset[b] + threshold - matrix[a][b]
                    if value < offset[a]:
                        offset[a] = value
                        changed = True
        if not changed:
            lowest = min(offset.values())
            return [offset[a] - lowest for a in block]
    return None


def genuine(matrices, block, threshold):
    return all(initial_counts(matrix, block, threshold) is not None for matrix in matrices)


def literal_offset(bodies, block, offset, threshold):
    owners = dict(zip(block, range(len(block))))
    for body in bodies:
        counts = list(offset)
        if max(counts) - min(counts) > threshold:
            return False
        for a in body:
            if a in owners:
                counts[owners[a]] += 1
            if max(counts) - min(counts) > threshold:
                return False
    return True


def brute_offset(bodies, block, threshold):
    return any(min(candidate) == 0 and literal_offset(bodies, block, candidate, threshold)
               for candidate in product(range(threshold + 1), repeat=len(block)))


def phase_levels(context):
    return [[max((m[a][b] + m[b][a] + 1) // 2 for m in context) for b in range(len(context[0]))]
            for a in range(len(context[0]))]


def replay(bodies, scope, partition, matrices, n, k, cap):
    assert len(partition) == k and sorted(label for block in partition for label in block) == list(range(n))
    witnesses = []
    for block in partition:
        assert 1 <= len(block) <= cap
        threshold = 1 if genuine(matrices, block, 1) else 2
        offsets = [initial_counts(matrix, block, threshold) for matrix in matrices]
        assert all(offset is not None and min(offset) == 0 and max(offset) <= threshold for offset in offsets)
        whole_contexts = [bodies] if scope == "shared" else [(body,) for body in bodies]
        for offset, raw in zip(offsets, whole_contexts, strict=True):
            assert literal_offset(raw, block, offset, threshold)
        witnesses.append({"class": block, "threshold": threshold, "initial_counts": offsets})
    return witnesses


def catalog(context, strict, cap, deadline):
    accepted = []
    for index, block in enumerate(screen.cliques(strict, (1 << len(strict)) - 1, cap)):
        if index % 256 == 0:
            screen.check_time(deadline)
        if genuine(context, block, 1):
            accepted.append(block)
    return accepted


def cover(context, strict_columns, broad, k, e, size_cap, deadline, witness):
    start = time.process_time()
    model = cp_model.CpModel()
    n = len(broad)
    incident = [[] for _ in range(n)]
    chosen = []
    for index, block in enumerate(strict_columns):
        if index % 1024 == 0:
            screen.check_time(deadline)
        flag = model.new_bool_var(f"strict_{index}")
        chosen.append(flag)
        for a in block:
            incident[a].append(flag)
    relaxed, occupied = [], []
    good_pairs = [(a, b) for a, b in combinations(range(n), 2) if broad[a] >> b & 1]
    forbidden = [(a, b) for a, b in combinations(range(n), 2) if not (broad[a] >> b & 1)]
    # Only nonzero directional peaks can tighten the range of an offset.
    directional_rows = [[(i, j, 2 - matrix[i][j])
                         for a, b in good_pairs for i, j in ((a, b), (b, a)) if matrix[i][j]]
                        for matrix in context]
    for slot in range(e):
        selectors = [model.new_bool_var(f"r{slot}_{v}") for v in range(n)]
        used = model.new_bool_var(f"used_{slot}")
        occupied.append(used)
        model.add(sum(selectors) >= used)
        model.add(sum(selectors) <= size_cap * used)
        if witness["capacity"] < size_cap:
            model.add(sum(selectors[a] for a in witness["labels"]) <= witness["capacity"])
        for a, b in forbidden:
            model.add_at_most_one(selectors[a], selectors[b])
        if relaxed:
            previous = relaxed[-1]
            for a, x in enumerate(selectors):
                model.add_bool_or(previous[:a]).only_enforce_if(x)
        relaxed.append(selectors)
        for a, x in enumerate(selectors):
            incident[a].append(x)
        for context_id, rows in enumerate(directional_rows):
            check_time = screen.check_time
            check_time(deadline)
            offsets = [model.new_int_var(0, 2, f"h{slot}_{context_id}_{a}") for a in range(n)]
            for a, b, d in rows:
                model.add(offsets[a] - offsets[b] <= d).only_enforce_if(selectors[a], selectors[b])
    for choices in incident:
        model.add_exactly_one(choices)
    model.add(sum(chosen) + sum(occupied) == k)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 2133
    screen.check_time(deadline)
    remaining = deadline - time.process_time()
    if remaining <= 0:
        raise screen.Capped
    solver.parameters.max_time_in_seconds = min(CELL_LIMIT, remaining)
    status = solver.solve(model)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(solver.response_stats())
    blocks = []
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        blocks.extend(list(block) for block, flag in zip(strict_columns, chosen) if solver.value(flag))
        for selectors, used in zip(relaxed, occupied):
            if solver.value(used):
                blocks.append([a for a, flag in enumerate(selectors) if solver.value(flag)])
    return {"solver_status": solver.status_name(status), "partition": sorted(blocks),
            "cpu_seconds": time.process_time() - start, "solver_wall_seconds": solver.wall_time,
            "variables": len(model.proto.variables), "constraints": len(model.proto.constraints),
            "branches": solver.num_branches, "conflicts": solver.num_conflicts}


def certify_refuted_pair_model(levels, n, k, e, cap, deadline):
    seconds = min(6, deadline - time.process_time())
    if seconds <= 0:
        return None
    return anchored_decide(levels, k, e, cap, seconds)


def evaluate(bodies, n=83, k=27, cap=5):
    start = time.process_time()
    deadline = start + CPU_PACKET
    both = directional(bodies, n)
    assert both == independent_directional(bodies, n)
    output = {"body_signature": screen.signature(bodies), "arms": {}}
    for scope in SCOPES:
        ctx = contexts(both, scope)
        levels = phase_levels(ctx)
        strict = screen.graph(levels, 1)
        broad = screen.graph(levels, 2)
        row = {"strict_pair_edges": sum(mask.bit_count() for mask in strict) // 2,
               "relaxed_pair_edges": sum(mask.bit_count() for mask in broad) // 2,
               "decisions": {}}
        bounds = screen.bound_table(strict, broad, cap, max(screen.CEILINGS))
        row["bounds"] = bounds
        assert audit.verify_bounds(levels, bounds, cap) == bounds["class_floors"]
        try:
            columns = catalog(ctx, strict, cap, deadline)
            row["strict_columns_by_size"] = dict(sorted(Counter(map(len, columns)).items()))
        except screen.Capped:
            columns = None
        for e in screen.CEILINGS:
            try:
                if bounds["class_floors"][e] > k:
                    decision = {"grade": "UNSAT_BOUND"}
                elif columns is None:
                    decision = {"grade": "UNKNOWN", "capped_during": "strict phase enumeration"}
                else:
                    decision = cover(ctx, columns, broad, k, e, cap, deadline, bounds["whole"])
                    decision["grade"] = "UNKNOWN"
                    if decision["partition"]:
                        witness = replay(bodies, scope, decision["partition"], ctx, n, k, cap)
                        count = sum(item["threshold"] == 2 for item in witness)
                        assert count <= e
                        decision.update(grade="SAT", exception_count=count, offset_witness=witness)
                    elif decision["solver_status"] == "INFEASIBLE":
                        independent = certify_refuted_pair_model(levels, n, k, e, cap, deadline)
                        decision["independent_pair_search"] = independent
                        if independent is not None and independent["solver_status"] == "UNSAT":
                            decision["grade"] = "UNSAT_TWO_SEARCHES"
            except screen.Capped:
                decision = {"grade": "UNKNOWN", "capped_during": "phase model construction"}
            row["decisions"][str(e)] = decision
        output["arms"][scope] = row
    output["cpu_seconds"] = time.process_time() - start
    return output


def controls():
    checked = 0
    for length in range(6):
        for word in product(range(3), repeat=length):
            bodies = (word, tuple((a + 1) % 3 for a in word[::-1]))
            matrices = directional(bodies, 3)
            assert matrices == independent_directional(bodies, 3)
            for scope in SCOPES:
                ctx = contexts(matrices, scope)
                for size in (1, 2, 3):
                    for block in combinations(range(3), size):
                        for limit in (1, 2):
                            raw_contexts = [bodies] if scope == "shared" else [(body,) for body in bodies]
                            assert genuine(ctx, block, limit) == all(
                                brute_offset(ctx_bodies, block, limit) for ctx_bodies in raw_contexts)
                            checked += 1
    for threshold in (1, 2):
        aabbcc = [tuple(a for a in range(3) for _ in range(2 * threshold))]
        context = directional(aabbcc, 3)
        assert all(genuine(context, block, threshold) for block in combinations(range(3), 2))
        assert not genuine(context, (0, 1, 2), threshold)
    plants = []
    for i in range(12):
        partition, original, dis, positive, negative = qualify.plant(i)
        rows = {}
        for label, bodies in (("legal", positive), ("violation", negative)):
            matrices = directional(bodies, 83)
            assert matrices == independent_directional(bodies, 83)
            counts = {}
            for scope in SCOPES:
                ctx = contexts(matrices, scope)
                valid = [genuine(ctx, p, 2) for p in partition]
                if all(valid):
                    witness = replay(bodies, scope, partition, ctx, 83, 27, 5)
                    counts[scope] = sum(item["threshold"] == 2 for item in witness)
                    if label == "legal":
                        assert counts[scope] <= original
                else:
                    assert label == "violation"
                    counts[scope] = "supplied_partition_fails"
            rows[label] = counts
        plants.append(rows)
    # A full model micro-suite, including a pairwise-compatible impossible class.
    examples = (
        (((0, 0, 1, 1, 2, 2),), 3, 1, 3, "SAT"),
        (((0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2),), 3, 1, 3, "UNSAT"),
        (((0, 1, 2, 0, 1, 2), (2, 1, 0, 2, 1, 0)), 3, 1, 3, "SAT"),
    )
    exact_checks = 0
    for bodies, n, k, cap, expected in examples:
        matrices = directional(bodies, n)
        for scope in SCOPES:
            ctx = contexts(matrices, scope)
            grades = phase_levels(ctx)
            strict, broad = screen.graph(grades, 1), screen.graph(grades, 2)
            deadline = time.process_time() + 4
            bounds = screen.bound_table(strict, broad, cap, 1)
            cols = catalog(ctx, strict, cap, deadline)
            row = cover(ctx, cols, broad, k, 1, cap, deadline, bounds["whole"])
            assert row["solver_status"] == ("OPTIMAL" if expected == "SAT" else "INFEASIBLE")
            assert bool(row["partition"]) == (expected == "SAT")
            if row["partition"]:
                witness = replay(bodies, scope, row["partition"], ctx, n, k, cap)
                assert sum(item["threshold"] == 2 for item in witness) <= 1
            exact_checks += 1
    return {"brute_phase_checks": checked, "synthetic_pairs": plants,
            "exact_micro_checks": exact_checks, "pairwise_traps": 2}


def panel():
    eyes = screen.read_eyes()
    assert eyes == audit.csv_bodies()
    rows = []
    for seed in [None, *range(2133100, 2133108)]:
        bodies = eyes if seed is None else audit.shuffle_again(eyes, seed, cutoff=24, bins=3)[0]
        row = evaluate(bodies)
        row["seed"] = seed
        rows.append(row)
        print(seed, {scope: {e: d["grade"] for e, d in data["decisions"].items()}
                     for scope, data in row["arms"].items()}, round(row["cpu_seconds"], 3), flush=True)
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
        validated = json.loads((screen.OUT / "phase_controls.json").read_text())
        assert validated["rows"]["exact_micro_checks"] == 6
        rows = panel()
    screen.dump(screen.OUT / f"phase_{args.stage}.json",
                {"utc": args.utc, "rows": rows, "cpu_seconds": time.process_time() - start})
    print(args.stage, time.process_time() - start, flush=True)


if __name__ == "__main__":
    main()
