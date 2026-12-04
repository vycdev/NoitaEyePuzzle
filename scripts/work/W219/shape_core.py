"""Decompose the holdout-only veto into phase shape and recurrence constraints."""
import itertools
import json
import os
import resource
import signal
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from math import floor
from time import perf_counter, process_time

import shared as s
import check
import solve
import two_sided
from independent import EqualityLinks, Glucose42, deterministic_model


def split_window(encoding, window):
    left, *middle, right = window
    left_equal = encoding.equal_pairs(left)
    right_equal = encoding.equal_pairs(right)
    shape_terms = []
    for equal_pairs in (left_equal, right_equal):
        shape_terms.append(-encoding.conjunction(equal_pairs))
        shape_terms.append(-encoding.conjunction([-value for value in equal_pairs]))
    for triple in middle:
        shape_terms.extend(-value for value in encoding.equal_pairs(triple))
    relation_terms = []
    for equal, (cell, _) in zip(right_equal, itertools.combinations(right, 2)):
        relation_terms.extend(-encoding.conjunction([equal, encoding.equal(cell, other)]) for other in left)
    return encoding.conjunction(shape_terms), encoding.conjunction(relation_terms)


def shape_replay(chart, window):
    left, *inner, right = [check.profile(chart, triple) for triple in window]
    return (sorted(left) == sorted(right) == [0, 1, 2]
            and all(row == (1, 1, 1) for row in inner))


def decide(solver, assumptions, deadline):
    while process_time() < deadline:
        solver.conf_budget(300)
        verdict = solver.solve_limited(assumptions=assumptions)
        if verdict is not None and process_time() < deadline:
            return solve.w149.sat_outcome(verdict)
    return "unknown"


def witnessed_chart(rows, solver, windows, closure):
    chart = tuple(map(int, solve.chart_string(rows, solver)))
    assert check.literal_legal_chart(s.SIZES, [], 0, chart)
    assert all(shape_replay(chart, window) for window in windows)
    assert all(check.literal_link(chart, windows[index]) for index in closure)
    return "".join(map(str, chart))


def verify_core(windows, core, deadline):
    labels, clauses, top = solve.sat_search.model(s.SIZES, [], 0)
    with solve.w149.solver_for(clauses) as solver:
        enc = solve.LinkClauses(labels, top, solver)
        for window in windows:
            outer_l, *middle, outer_r = [enc.kinds(triple) for triple in window]
            for row in middle:
                solver.add_clause([row[0]])
            solver.add_clause(list(outer_l[2:]))
            solver.add_clause(list(outer_r[2:]))
        return solve.w149.sat_outcome(
            solve.w149.search(solver, [-enc.bad(windows[i]) for i in core], deadline))


def measure(windows, core_enabled, deadline):
    rows, clauses, _ = deterministic_model(s.SIZES, [], 0)
    start = process_time()
    with Glucose42(bootstrap_with=clauses) as solver:
        enc = EqualityLinks(rows, solver.nof_vars(), solver)
        shapes, links = zip(*(split_window(enc, window) for window in windows))
        result = {"shape": decide(solver, list(shapes), start + 0.3 * max(0, deadline - start))}
        if result["shape"] == "unsat":
            return {**result, "full": "unsat_by_shape"}
        if result["shape"] == "sat":
            result["shape_chart"] = witnessed_chart(rows, solver, windows, [])
        now = process_time()
        full_budget = max(0, deadline - now) * (0.50 if core_enabled else 1.0)
        result["full"] = decide(solver, [*shapes, *links], now + full_budget)
        if result["full"] == "sat":
            result["full_chart"] = witnessed_chart(rows, solver, windows, range(len(windows)))
        elif result["full"] == "unsat" and core_enabled and result["shape"] == "sat":
            literals = set(solver.get_core())
            core = [i for i, var in enumerate(links) if var in literals]
            assert core
            deletion_witnesses = {}
            now = process_time()
            shrink_deadline = now + 0.6 * max(0, deadline - now)
            for i in core.copy():
                subset = [j for j in core if j != i]
                verdict = decide(solver, [*shapes, *(links[j] for j in subset)], shrink_deadline)
                if verdict == "unsat":
                    core = subset
                elif verdict == "sat":
                    deletion_witnesses[i] = witnessed_chart(rows, solver, windows, subset)
            result["core"] = core
            for i, encoded in deletion_witnesses.items():
                chart = tuple(map(int, encoded))
                assert not check.literal_link(chart, windows[i])
                assert all(check.literal_link(chart, windows[j]) for j in core if j != i)
            result["deletion_witnesses"] = deletion_witnesses
            result["inclusion_minimal"] = all(i in deletion_witnesses for i in core)
            result["alternate_core"] = verify_core(windows, core, deadline)
            assert result["alternate_core"] != "sat"
    return result


def worker():
    item = json.load(sys.stdin)
    resource.setrlimit(resource.RLIMIT_CPU, (max(1, floor(60 - item["earlier_cpu"])),) * 2)
    deadline = 59 - item["earlier_cpu"]
    p = item["phase"]
    phases = [p, *(q for q in range(3) if q != p)]
    schedule = list(itertools.product(phases, enumerate(s.ARMS)))
    results = {arm: {} for arm in s.ARMS}
    for idx, (phase, (i, arm)) in enumerate(schedule):
        now = process_time()
        share = max(0, deadline - now) / (len(schedule) - idx)
        if share <= 0:
            results[arm][phase] = {"shape": "unknown", "full": "unknown"}
        else:
            windows = s.queries(item["arms"], phase)[i * 12:(i + 1) * 12]
            results[arm][phase] = measure(windows, phase == p and i != 0, now + share)
    json.dump({"phase": p, "results": results, "cpu_seconds": process_time()}, sys.stdout, separators=(",", ":"))


def run_job(pair):
    key, payload = pair
    env = {**os.environ, "TMPDIR": str(s.GENERATED), "OPENBLAS_NUM_THREADS": "1",
           "OMP_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}
    run = subprocess.run([sys.executable, "-B", __file__, "worker"], input=json.dumps(payload),
                         text=True, capture_output=True, env=env)
    if run.returncode in {-signal.SIGXCPU, -signal.SIGKILL}:
        output = {"hard_cap": True}
    elif run.returncode:
        raise RuntimeError(f"Case {key}: {run.returncode}\n{run.stderr}")
    else:
        output = json.loads(run.stdout)
    return key, output


def main():
    start, wall = s.utc(), perf_counter()
    protocol = s.GENERATED / "shape_core_protocol.md"
    with protocol.open("xb") as stream:
        stream.write(s.NOTE.read_bytes())
    original_seal = two_sided.path("seal", True)
    ablation_path = s.RESULTS / "joint_ablation.json"
    s.save(s.RESULTS / "shape_core_freeze.json", {"utc": s.utc(), "protocol": s.record(protocol),
           "source": s.record(s.HERE / "shape_core.py"), "forecast_seal": s.record(original_seal),
           "fixed_ablation": s.record(ablation_path)})
    original = s.checked(two_sided.path("forecasts"), s.load(original_seal)["forecasts"])
    files = two_sided.input_receipt()
    tasks, answers = [s.checked(two_sided.path(name), files[name]) for name in ("tasks", "answers")]
    ablation = s.load(ablation_path)["packets"]
    items = {}
    for key, row in original["packets"].items():
        extra = ablation.get(key, {})
        if "joint_phase_statuses" not in row or extra.get("hard_cap"):
            continue
        earlier = row["cpu_seconds"] + extra.get("cpu_seconds", 0)
        items[key] = {"arms": tasks[key]["arms"], "phase": answers[key]["phase"], "earlier_cpu": earlier}
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(run_job, items.items()))
    totals = {arm: Counter() for arm in s.ARMS}
    for key, packet in results.items():
        if packet.get("hard_cap"):
            for counts in totals.values():
                counts["hard_cap"] += 1
            continue
        for arm, phases in packet["results"].items():
            counts = totals[arm]
            q = str(packet["phase"])
            for p, row in phases.items():
                counts[f"shape_{row['shape']}"] += 1
                counts[f"full_{row['full']}"] += 1
                if p == q:
                    counts[f"true_phase_shape_{row['shape']}"] += 1
                    counts[f"true_phase_full_{row['full']}"] += 1
                    if "core" in row:
                        counts[f"core_size_{len(row['core'])}"] += 1
                        counts["inclusion_minimal"] += row["inclusion_minimal"]
                        counts["core_alternate_" + row["alternate_core"]] += 1
                        counts["core_deletion_witnesses"] += len(row["deletion_witnesses"])
            counts["all_phase_holdout_only_veto"] += all(row["full"].startswith("unsat") for row in phases.values())
            counts["some_phase_holdout_only_witness"] += any(row["full"] == "sat" for row in phases.values())
    result = {"began": start, "ended": s.utc(), "wall_seconds": perf_counter() - wall,
              "totals": {arm: dict(values) for arm, values in totals.items()}, "packets": results}
    s.save(s.RESULTS / "shape_core.json", result)
    print(result["totals"], flush=True)


if __name__ == "__main__":
    worker() if len(sys.argv) > 1 and sys.argv[1] == "worker" else main()
