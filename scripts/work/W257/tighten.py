"""Certified local reductions of the live W257 strict complements."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations
import json
import random
import time
import warnings

import numpy as np
from scipy.optimize import OptimizeWarning, linprog
from scipy.sparse import coo_array

from catalog import BULK, OUT, read_json, write_json
from interface import (SCALE, bridge_cases, clause_menu, condition, full_witness, labels, load_menu,
                       mask, proof_check, solve_residual)


def weight_vector(remainder, columns):
    positions = {a: i for i, a in enumerate(labels(remainder))}
    irow, icol = [], []
    for row, (_, group) in enumerate(columns):
        irow.extend([row] * len(group))
        icol.extend(positions[a] for a in group)
    matrix = coo_array((np.ones(len(irow)), (irow, icol)), shape=(len(columns), len(positions))).tocsc()
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options")
        found = linprog(-np.ones(len(positions)), A_ub=matrix, b_ub=np.ones(len(columns)),
                        bounds=(-5, 5), method="highs", options={"time_limit": 4.0, "threads": 1})
    if not found.success:
        return None
    return [round(x * SCALE) for x in found.x]


def clique_menu(remainder, columns, need, seed):
    available = tuple(labels(remainder))
    adjacent = {a: remainder ^ (1 << a) for a in available}
    for bits, group in columns:
        for a in group:
            adjacent[a] &= ~bits
    rng = random.Random(seed)
    candidates = set()
    for _ in range(3):
        order = list(available)
        rng.shuffle(order)
        rank = {a: i for i, a in enumerate(order)}
        for seed_label in order:
            found = 1 << seed_label
            remaining = adjacent[seed_label]
            while remaining:
                pivot = max(labels(remaining),
                            key=lambda a: ((remaining & adjacent[a]).bit_count(), rank[a]))
                found |= 1 << pivot
                remaining &= adjacent[pivot]
            if found.bit_count() >= need - 1:
                candidates.add(found)
    if not candidates:
        return []
    size = max(bits.bit_count() for bits in candidates)
    return sorted(bits for bits in candidates if bits.bit_count() == size)[:32]


def apply_row(remainder, slots, columns, step):
    vec = step.get("weights")
    if vec is not None:
        w = dict(zip(labels(remainder), vec, strict=True))
        assert all(type(v) is int for v in w.values())
        capacity = max(1, max(sum(w[a] for a in group) for _, group in columns))
        assert capacity == step["capacity"]
        need = sum(w.values())
        if need > slots * capacity:
            return [], 0, "weight"
        columns = [(bits, group) for bits, group in columns
                   if need - sum(w[a] for a in group) <= (slots - 1) * capacity]

    cliques = step.get("cliques", [])
    largest = 0
    for group in cliques:
        bits = mask(group)
        assert not bits & ~remainder
        # Independently test every pair of clique labels against the retained incidence.
        for pair in combinations(group, 2):
            pair_mask = mask(pair)
            assert all(pair_mask & block != pair_mask for block, _ in columns)
        if len(group) > slots:
            return [], 0, "clique"
        if len(group) == slots:
            columns = [(block, part) for block, part in columns if block & bits]
        if len(group) > largest.bit_count():
            largest = bits
    return columns, largest, None


def reduce_case(remainder, slots, columns, rounds=6):
    trace = []
    forced_all = []
    anchor = 0
    for index in range(rounds):
        remainder, slots, columns, forced, obstruction = condition(remainder, slots, columns)
        forced_all.extend(forced)
        if obstruction:
            return remainder, slots, columns, forced_all, 0, trace, obstruction[0]
        if len(columns) < slots:
            return remainder, slots, columns, forced_all, anchor, trace, "column_count"
        before = len(columns)
        vec = weight_vector(remainder, columns)
        step = {"forced": forced, "before": before}
        weighted = list(columns)
        if vec is not None:
            w = dict(zip(labels(remainder), vec, strict=True))
            step["weights"] = vec
            step["capacity"] = max(1, max(sum(w[a] for a in group) for _, group in columns))
            weighted, _, error = apply_row(remainder, slots, columns, step)
            if error:
                trace.append(step)
                return remainder, slots, [], forced_all, anchor, trace, error
        cliques = clique_menu(remainder, weighted, slots, 257200 + index)
        step["cliques"] = [list(labels(bits)) for bits in cliques]
        columns, anchor, error = apply_row(remainder, slots, columns, step)
        step["after"] = len(columns)
        trace.append(step)
        if error:
            return remainder, slots, [], forced_all, 0, trace, error
        if before == len(columns):
            return remainder, slots, columns, forced_all, anchor, trace, None
    # The anchor is still valid for this exact remainder and final set of columns.
    return remainder, slots, columns, forced_all, anchor, trace, None


def replay_reduction(remainder, slots, columns, trace):
    anchor = 0
    for step in trace:
        remainder, slots, columns, forced, terminal = condition(remainder, slots, columns)
        assert terminal is None and len(columns) == step["before"]
        assert [(a, tuple(group)) for a, group in step["forced"]] == forced
        columns, anchor, error = apply_row(remainder, slots, columns, step)
        if error:
            return remainder, slots, columns, anchor, error
        assert step["after"] == len(columns)
        if not len(columns):
            return remainder, slots, columns, anchor, "unsupported"
    return remainder, slots, columns, anchor, None


def tiny(deadline):
    """Check all explicit small residual covers, including ones removed by exact forcing."""
    rng = random.Random(257220)
    passed = Counter()
    for case in range(24):
        n = 7 + case % 5
        slots = 2 + case % 3
        alphabet = list(range(n))
        rng.shuffle(alphabet)
        planted = [tuple(sorted(alphabet[i::slots])) for i in range(slots)]
        menu = {(a,) for a in range(n)}
        for group in planted:
            for size in range(2, len(group) + 1):
                menu.update(combinations(group, size))
        if case % 2:
            menu.remove(planted[0])
            assert len(planted[0]) > 1
        else:
            for group in combinations(range(n), 3):
                if rng.randrange(7) == 0:
                    menu.add(group)
        columns = [(mask(group), group) for group in sorted(menu)]

        def all_covers(left, k, allowed):
            if not k or not left:
                return {()} if not k and not left else set()
            hit = left & -left
            return {tuple(sorted((group, *tail)))
                    for bits, group in allowed if bits & hit and not bits & ~left
                    for tail in all_covers(left ^ bits, k - 1, allowed)}

        whole = (1 << n) - 1
        before = all_covers(whole, slots, columns)
        rest, remaining, thin, forced, anchor, trace, error = reduce_case(whole, slots, columns)
        _, _, _, _, replay = replay_reduction(whole, slots, columns, trace)
        if replay:
            assert error == replay
        if error in ("size", "unsupported", "column_count", "weight", "clique"):
            assert not before
        else:
            retained = all_covers(rest, remaining, thin)
            lifted = {tuple(sorted((*(group for _, group in forced), *cover))) for cover in retained}
            assert lifted == before
            if retained and anchor:
                assert all(sum(not (mask(group) & anchor) for group in cover)
                           == remaining - anchor.bit_count() for cover in retained)
        passed["SAT" if before else "UNSAT"] += 1
        passed["cover_witnesses"] += len(before)
        passed["reduction_rounds"] += len(trace)
        assert time.process_time() < deadline
    assert passed["SAT"] == passed["UNSAT"] == 12
    return passed


def run(utc, cpu, conflicts):
    deadline = time.process_time() + cpu
    qualification = tiny(deadline)
    n, slots, sizes, optional, weights, strict, broad = load_menu(BULK / "checked.txt")
    joined = read_json(OUT / "join.json")
    only, residuals, counts = bridge_cases(n, slots, sizes, optional, strict, joined, weights, broad)
    decisions = []
    open_rows = []
    witness = None
    local_cache = {}
    for original in sorted(residuals):
        if time.process_time() >= deadline - 10:
            break
        rest, slots, columns, initial, error = condition(original, counts["residual_slots"], only)
        if error:
            assert error[0] != "empty"
            decisions.append({"original": str(original), "status": "REFUTED",
                              "source": error[0], "initial_only": True})
            continue
        key = (rest, slots)
        if key not in local_cache:
            local_cache[key] = reduce_case(rest, slots, columns)
        rest, slots, columns, forced, anchor, trace, error = local_cache[key]
        row = {"original": str(original), "core": str(rest), "slots": slots, "trace": trace,
               "anchor": list(labels(anchor)), "cols": len(columns)}
        if error in ("size", "unsupported", "column_count", "weight", "clique"):
            row.update(status="REFUTED", source=error)
        elif error == "empty":
            row.update(status="SAT", source=error)
            witness = full_witness(original, initial + forced, [], residuals, optional)
        else:
            row.update(status="PENDING")
            open_rows.append((row, columns, initial + forced))
        decisions.append(row)

    for index, (row, columns, forced) in enumerate(sorted(open_rows, key=lambda x: (x[0]["cols"], x[0]["core"]))):
        if witness or time.process_time() >= deadline - 10:
            break
        rest, slots, anchor = int(row["core"]), row["slots"], mask(row["anchor"])
        result, solution = solve_residual(rest, slots, columns, conflicts,
                                          BULK / f"tightened_{index:03d}.drup", deadline, anchor)
        row["status"] = result.pop("grade")
        row.update(result)
        if solution is not None:
            assert row["status"] == "SAT"
            witness = full_witness(int(row["original"]), forced, solution, residuals, optional)
        if index % 8 == 0:
            print("local bound residual", index, row["status"], len(columns), len(row["anchor"]), flush=True)
    by_status, by_selection = Counter(), Counter()
    for row in decisions:
        by_status[row["status"]] += 1
        by_selection[row["status"]] += len(residuals[int(row["original"])])
    remaining = len(residuals) - len(decisions)
    unopened = sum(len(v) for a, v in residuals.items() if not any(row["original"] == str(a) for row in decisions))
    by_status["PENDING"] += remaining
    by_selection["PENDING"] += unopened
    status = "SAT" if witness else "UNSAT" if by_status["REFUTED"] == len(residuals) else "UNKNOWN"
    output = {"utc": utc, "status": status, "counts": by_status, "selections": by_selection,
              "profile": Counter(row.get("source", "solver") for row in decisions),
              "qualification": qualification, "rows": decisions, "cpu_seconds": time.process_time()}
    if witness:
        output.update(witness)
    (OUT / "tightened.json").write_text(json.dumps(output, separators=(",", ":"), sort_keys=True)
                                       + "\n", encoding="utf-8")
    print(status, dict(by_status), dict(by_selection), flush=True)


def verify(utc):
    n, slots, sizes, optional, weights, strict, broad = load_menu(BULK / "checked.txt")
    only, residuals, counts = bridge_cases(n, slots, sizes, optional, strict,
                                          read_json(OUT / "join.json"), weights, broad)
    output = read_json(OUT / "tightened.json")
    replay = Counter()
    seen = set()
    for row in output["rows"]:
        original = int(row["original"])
        assert original in residuals and original not in seen
        seen.add(original)
        rest, slots, columns, _, initial = condition(original, counts["residual_slots"], only)
        if row.get("initial_only"):
            assert initial and initial[0] == row["source"]
            replay[row["source"]] += 1
            continue
        rest, slots, columns, anchor, error = replay_reduction(rest, slots, columns, row["trace"])
        if row["status"] != "REFUTED":
            replay["unproved"] += 1
        elif row.get("source") in ("clique", "weight"):
            assert row["source"] == error
            replay[error] += 1
        elif row.get("source") in ("size", "unsupported", "column_count"):
            _, _, revised, _, end = condition(rest, slots, columns)
            if row["source"] == "column_count":
                assert len(revised) < slots
            else:
                assert (end and end[0] == row["source"]) or error == row["source"]
            replay[row["source"]] += 1
        else:
            assert not error and slots == row["slots"] and int(row["core"]) == rest
            assert row["anchor"] == list(labels(anchor))
            clauses = clause_menu(rest, slots, columns, anchor)
            assert len(clauses) == row["clauses"]
            proof = (BULK / row["proof"]).read_text().splitlines()
            assert proof_check(clauses, proof) == row["rup_steps"]
            replay["rup"] += 1
    verified = sum(count for key, count in replay.items() if key != "unproved")
    assert verified == output["counts"].get("REFUTED", 0)
    write_json(OUT / "tightened_replay.json",
               {"utc": utc, "verified_obstructions": replay, "complete_refutation": verified == len(residuals),
                "cpu_seconds": time.process_time()})
    print("verified obstructions", dict(replay), flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("run", "verify"))
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", type=int, default=360)
    parser.add_argument("--conflicts", type=int, default=18000)
    args = parser.parse_args()
    if args.stage == "verify":
        verify(args.utc)
    else:
        run(args.utc, args.cpu, args.conflicts)


if __name__ == "__main__":
    main()
