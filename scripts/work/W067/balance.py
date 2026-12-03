"""Find legal charts using independent single-class prefix counts."""

import argparse
import itertools
import json
import math
import resource
import signal
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter, process_time

from ortools.sat.python import cp_model

import experiment as base
from followup import profile_agreement, witness


class Capped(Exception):
    pass


def prefix_columns(bodies, phase):
    return [
        [body[cell:cell + 3] for cell in range(phase, len(body) - 2, 3)]
        for body in bodies
    ]


def flags(mask, columns):
    """Return one bit for each body with a positive prefix excess."""
    positive = 0
    for body_index, triplets in enumerate(columns):
        excess = 0
        extremes = {0}
        for triplet in triplets:
            excess += sum((mask >> label) & 1 for label in triplet) - 1
            extremes.add(excess)
        assert extremes in ({0}, {0, 1}, {-1, 0})
        if 1 in extremes:
            positive |= 1 << body_index
    return positive


class Memberships(cp_model.CpSolverSolutionCallback):
    def __init__(self, variables, columns, deadline):
        super().__init__()
        self.variables = variables
        self.columns = columns
        self.deadline = deadline
        self.solutions = {}
        self.capped = False

    def on_solution_callback(self):
        if process_time() >= self.deadline:
            self.capped = True
            self.stop_search()
            return
        mask = sum(self.value(var) << label for label, var in enumerate(self.variables))
        if mask not in self.solutions:
            self.solutions[mask] = flags(mask, self.columns)


def members(size, num_labels, columns, deadline):
    if process_time() >= deadline:
        raise Capped
    model = cp_model.CpModel()
    labels = [model.new_bool_var(f"x{label}") for label in range(num_labels)]
    model.add(sum(labels) == size)
    for index, triplets in enumerate(columns):
        reset = model.new_bool_var(f"reset{index}")
        counts = Counter()
        for t, triplet in enumerate(triplets, start=1):
            counts.update(triplet)
            prefix = sum(labels[label] * n for label, n in counts.items())
            model.add_linear_constraint(prefix - reset, t - 1, t)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 67068
    solver.parameters.enumerate_all_solutions = True
    # The worker process enforces CPU time. This wall bound is only a fallback.
    solver.parameters.max_time_in_seconds = 3 * max(0.01, deadline - process_time())
    observer = Memberships(labels, columns, deadline)
    status = solver.solve(model, observer)
    if observer.capped or process_time() >= deadline or status in (cp_model.UNKNOWN, cp_model.FEASIBLE):
        raise Capped
    if status not in (cp_model.OPTIMAL, cp_model.INFEASIBLE):
        raise RuntimeError(solver.status_name(status))
    return observer.solutions, solver.num_branches, solver.num_conflicts


def combine(banks, sizes, deadline):
    n = sum(sizes)
    full = (1 << n) - 1
    solutions = 0
    best = None
    for mask2, marks2 in banks[sizes[2]].items():
        remainder = full ^ mask2
        for mask0, marks0 in banks[sizes[0]].items():
            if process_time() >= deadline:
                raise Capped
            if (mask0 & mask2) or (marks0 & marks2):
                continue
            mask1 = remainder ^ mask0
            if sizes[0] == sizes[1] and not (mask0 & (remainder & -remainder)):
                continue
            marks1 = banks[sizes[1]].get(mask1)
            if marks1 is None or marks1 & (marks0 | marks2):
                continue
            chart = [0 if (mask0 >> label) & 1 else 1 if (mask1 >> label) & 1 else 2
                     for label in range(n)]
            solutions += 1
            if best is None or chart < best:
                best = chart
    return solutions, best


def phase_search(sizes, bodies, phase, deadline):
    started = process_time()
    columns = prefix_columns(bodies, phase)
    row = {"phase": phase, "status": "unsat", "membership_banks": [], "chart_count": 0}
    banks = {}
    try:
        for size in dict.fromkeys((sizes[2], sizes[0], sizes[1])):
            bank, branches, conflicts = members(size, sum(sizes), columns, deadline)
            row["membership_banks"].append({
                "size": size, "count": len(bank), "branches": branches, "conflicts": conflicts,
            })
            if not bank:
                break
            banks[size] = bank
        else:
            count, chart = combine(banks, sizes, deadline)
            row["chart_count"] = count
            if chart is not None:
                row.update(status="sat", chart=chart)
    except Capped:
        row.update(status="unknown", chart_count=None)
    row["cpu_seconds"] = process_time() - started
    return row


def worker(budget):
    resource.setrlimit(resource.RLIMIT_CPU, (math.ceil(budget), math.ceil(budget) + 1))
    payload = json.load(sys.stdin)
    for phase in range(3):
        row = phase_search(payload["sizes"], payload["bodies"], phase, deadline=budget)
        print(json.dumps(row), flush=True)
        if row["status"] != "unsat":
            break
    print(json.dumps({"cpu_seconds": process_time()}), flush=True)


def check_prefix_identity():
    compared = accepted = 0
    chart = (0, 1, 2)
    for body in itertools.product(range(3), repeat=9):
        c = Counter()
        excess_by_class = [{0} for _ in chart]
        for t, cells in enumerate(prefix_columns([body], 0)[0], start=1):
            c.update(cells)
            for label in chart:
                excess_by_class[label].add(c[label] - t)
        algebra = (
            all(max(excess) - min(excess) <= 1 for excess in excess_by_class)
            and sum(1 in excess for excess in excess_by_class) <= 1
        )
        direct = base.valid(base.split_score([body], 0, chart))
        assert algebra == direct, (body, excess_by_class)
        compared += 1
        accepted += algebra
    return {"three_triplet_traces": compared, "legal_traces": accepted}


def tiny():
    started, wall = base.utc(), perf_counter()
    counts = Counter(check_prefix_identity())
    for sizes, bodies in base.tiny_cases():
        expected, num_charts = base.literal_first(sizes, bodies)
        deadline = process_time() + 3
        for phase, first in expected:
            search = phase_search(sizes, bodies, phase, deadline)
            literal_count = sum(
                base.valid(base.split_score(bodies, phase, chart))
                for chart in itertools.product(range(3), repeat=sum(sizes))
                if all(chart.count(c) == size for c, size in enumerate(sizes))
                and (sizes[0] != sizes[1] or base.canonical(chart) == chart)
            )
            assert search["status"] == ("sat" if first is not None else "unsat")
            assert search["chart_count"] == literal_count
            if first is not None:
                assert tuple(search["chart"]) == first
            counts["phase_attempts"] += 1
            counts["complete_charts"] += literal_count
        counts["cases"] += 1
        counts["canonical_charts_before_phase_checks"] += num_charts
    out = dict(counts, started_utc=started, ended_utc=base.utc(), wall_seconds=perf_counter() - wall)
    base.save_json(base.RESULTS / "balance_tiny.json", out)
    print(json.dumps(out), flush=True)


def run(sizes, bodies, budget=base.CPU_SECONDS):
    call = subprocess.run(
        [sys.executable, "-B", str(Path(__file__)), "worker", str(budget)],
        input=json.dumps({"sizes": sizes, "bodies": bodies}),
        text=True,
        capture_output=True,
        check=False,
    )
    rows = [json.loads(line) for line in call.stdout.splitlines()]
    if call.returncode == -signal.SIGXCPU:
        if not rows or "status" in rows[-1]:
            if not rows or (rows[-1]["status"] == "unsat" and rows[-1]["phase"] != 2):
                rows.append({"phase": len(rows), "status": "unknown", "chart_count": None,
                             "hard_cpu_signal": True})
            rows.append({"cpu_seconds": budget})
    else:
        call.check_returncode()
    assert rows[-1].keys() == {"cpu_seconds"}
    return {"attempts": rows[:-1], **rows[-1]}


def select(dataset):
    filename = "training.json" if dataset == "original" else "fresh_training.json"
    source = base.GENERATED / filename
    training = base.load_json(source)
    assert len(training) == 16
    assert all(tuple(map(len, bodies)) == base.LENGTHS[:6] for bodies in training.values())
    started, wall = base.utc(), perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        workers = pool.map(lambda bodies: run(base.SIZES, bodies), training.values())
        results = dict(zip(training, workers))
    path = base.RESULTS / f"{dataset}_balance_selection.json"
    base.save_json(path, {
        "started_utc": started, "sealed_utc": base.utc(), "wall_seconds": perf_counter() - wall,
        "opened_input": filename, "training_sha256": base.digest(source), "prediction": base.PREDICTION,
        "cpu_seconds_per_packet": base.CPU_SECONDS, "source_sha256": base.digest(Path(__file__)),
        "packets": results,
    })
    base.save_json(base.RESULTS / f"{dataset}_balance_seal.json",
                   {"selection_sha256": base.digest(path), "sealed_utc": base.utc()})
    print(f"Sealed {len(results)} prefix-count selections for {dataset}", flush=True)


def grade(dataset):
    path = base.RESULTS / f"{dataset}_balance_selection.json"
    seal = base.load_json(base.RESULTS / f"{dataset}_balance_seal.json")
    assert seal["selection_sha256"] == base.digest(path)
    selection = base.load_json(path)
    assert selection["prediction"] == base.PREDICTION
    prefix = "" if dataset == "original" else "fresh_"
    training, holdout, answers = (
        base.load_json(base.GENERATED / f"{prefix}{name}.json") for name in ("training", "holdout", "answers")
    )
    controls = base.load_json(base.GENERATED / "fresh_reset.json") if prefix else {}
    assert selection["training_sha256"] == base.digest(base.GENERATED / f"{prefix}training.json")
    comparisons = (
        (base.load_json(base.RESULTS / "selection.json"), base.load_json(base.RESULTS / "audit_sat_selection.json"))
        if dataset == "original" else (base.load_json(base.RESULTS / "fresh_sat_selection.json"),)
    )
    patterns = {*base.ARMS, "reset"} if prefix else set(base.ARMS)
    counts, matched, rows = Counter(), Counter(), {}
    for packet, predicted in selection["packets"].items():
        attempts = predicted["attempts"]
        end = witness(attempts, training[packet])
        truth = answers[packet]
        status, arm = end["status"], truth["arm"]
        counts[f"{arm}_{status}"] += 1
        result = {"arm": arm, "pair": truth["pair"], "phase": end["phase"], "status": status, "pass": None,
                  "chart_count": end["chart_count"], "phases": attempts}
        if status == "sat":
            chart, phase = end["chart"], end["phase"]
            fit = base.split_score(holdout[packet], phase, chart)
            result.update(holdout=fit, **{"pass": base.passes(fit)})
            result["true_chart"] = tuple(chart) == base.canonical(truth["chart"])
            result["true_phase"] = phase == truth["phase"]
            if result["true_phase"]:
                result["profile_agreement"] = profile_agreement(holdout[packet], phase, chart, truth["chart"])
        elif status == "unsat":
            result["pass"] = False
        counts[f"{arm}_pass"] += result["pass"] is True
        if packet in controls:
            result["reset_pass"] = result["pass"]
            if status == "sat":
                fit = base.split_score(controls[packet]["holdout"], end["phase"], end["chart"])
                result.update(reset_holdout=fit, reset_pass=base.passes(fit))
            counts["reset_pass"] += result["reset_pass"] is True
            counts[f"reset_{status}"] += 1
        for index, comparison in enumerate(comparisons):
            for a, b in zip(attempts, comparison["packets"][packet]["attempts"]):
                assert a["phase"] == b["phase"]
                if "unknown" not in (a["status"], b["status"]):
                    assert a["status"] == b["status"]
                    if a["status"] == "sat":
                        assert a["chart"] == b["chart"]
                    matched[f"solver_{index}_{a['status']}"] += 1
        rows[packet] = result
    intervals = {
        arm: [counts[f"{arm}_pass"], counts[f"{arm}_pass"] + counts[f"{arm}_unknown"]]
        for arm in sorted(patterns)
    }
    other = patterns - {"plant"}
    possible = intervals["plant"][1] >= 7 and all(intervals[arm][0] <= 1 for arm in other)
    certain = intervals["plant"][0] >= 7 and all(intervals[arm][1] <= 1 for arm in other)
    base.save_json(base.RESULTS / f"{dataset}_balance_grade.json", {
        "graded_utc": base.utc(), "counts": dict(counts), "matched": dict(matched),
        "pass_intervals": intervals, "qualification": "qualified" if certain else "unknown" if possible else "failed",
        "packets": rows,
    })
    print(json.dumps(intervals), flush=True)


def main():
    commands = {
        "tiny": tiny, "worker": lambda: worker(args.budget),
        "select-original": lambda: select("original"), "select-fresh": lambda: select("fresh"),
        "grade-original": lambda: grade("original"), "grade-fresh": lambda: grade("fresh"),
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=commands)
    parser.add_argument("budget", nargs="?", type=float)
    args = parser.parse_args()
    commands[args.command]()


if __name__ == "__main__":
    main()
