"""All-phase link entailment and equal-budget whole-chart census."""
import argparse
import itertools
import json
import os
import resource
import signal
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import shared as s
import model as w149
import sat_search


METHOD_SECONDS = 25
HARD_SECONDS = 60
MAX_CENSUS = 512
KINDS = ("perfect", "invalid", *itertools.permutations(range(3), 2))


def kind(classes):
    counts = tuple(classes.count(cls) for cls in range(3))
    if counts == (1, 1, 1):
        return "perfect"
    if 2 not in counts:
        return "invalid"
    return counts.index(2), counts.index(0)


def link(window, chart):
    first, *inner, last = (kind(tuple(chart[g] for g in triple)) for triple in window)
    return (isinstance(first, tuple) and isinstance(last, tuple) and first[1] == last[0]
            and all(value == "perfect" for value in inner))


class LinkClauses:
    """Encode the exact truth value of a held-out relation, without requiring it."""

    def __init__(self, labels, top, solver):
        self.labels = labels
        self.top = top
        self.solver = solver
        self.types = {}
        self.windows = {}

    def fresh(self):
        self.top += 1
        return self.top

    def kinds(self, triple):
        key = tuple(sorted(triple))
        if key in self.types:
            return self.types[key]
        row = tuple(self.fresh() for _ in KINDS)
        self.solver.add_clause(list(row))
        for a, b in itertools.combinations(row, 2):
            self.solver.add_clause([-a, -b])
        glyphs = sorted(set(key))
        for values in itertools.product(range(3), repeat=len(glyphs)):
            chart = dict(zip(glyphs, values))
            candidate = kind(tuple(chart[g] for g in key))
            effect = row[KINDS.index(candidate)]
            self.solver.add_clause([effect, *(-self.labels[g][chart[g]] for g in glyphs)])
        self.types[key] = row
        return row

    def bad(self, window):
        key = tuple(tuple(sorted(triple)) for triple in window)
        if key in self.windows:
            return self.windows[key]
        left, *middle, right = [self.kinds(triple) for triple in key]
        match = self.fresh()
        for i, a in enumerate(left):
            for j, b in enumerate(right):
                agrees = i >= 2 and j >= 2 and KINDS[i][1] == KINDS[j][0]
                self.solver.add_clause([-a, -b, match if agrees else -match])
        good_parts = [match, *(row[0] for row in middle)]
        bad = self.fresh()
        for part in good_parts:
            self.solver.add_clause([bad, part])
        self.solver.add_clause([-bad, *(-part for part in good_parts)])
        self.windows[key] = bad
        return bad


def chart_string(labels, solver):
    return "".join(map(str, w149.chart_from_model(labels, solver.get_model())))


def full_status(solver, labels, deadline):
    status = w149.search(solver, [], deadline)
    return w149.sat_outcome(status), chart_string(labels, solver) if status is True else None


def phase_start(sizes, training, phase, labels, solver, deadline):
    attempts = []
    status, chart = full_status(solver, labels, min(deadline, process_time() + 1.8))
    attempts.append(["full", status])
    if status == "unknown" and process_time() < deadline:
        projected, _, _ = w149.phase_projected(sizes, training, phase, min(deadline, process_time() + 4.0))
        attempts.append(["projection", projected])
        if projected == "unsat":
            status = "unsat"
        elif process_time() < deadline:
            status, chart = full_status(solver, labels, min(deadline, process_time() + 1.2))
            attempts.append(["full_resume", status])
    return {"phase": phase, "status": status, "witness": chart, "attempts": attempts}


def find_violations(windows, candidates, chart):
    return sorted(i for i in candidates if not link(windows[i], chart))


def direct(windows, labels, solver, top, row, deadline):
    remaining = set(range(len(windows)))
    witnesses, batches = [], []
    chart = row["witness"]
    if chart is not None:
        changed = find_violations(windows, remaining, tuple(map(int, chart)))
        if changed:
            witnesses.append({"chart": chart, "violates": changed})
            remaining.difference_update(changed)
    encoder = LinkClauses(labels, top, solver)
    while remaining and process_time() < deadline:
        ordered = sorted(remaining)
        scope = encoder.fresh()
        solver.add_clause([-scope, *(encoder.bad(windows[i]) for i in ordered)])
        answer = w149.search(solver, [scope], deadline)
        batches.append({"queried": ordered, "status": w149.sat_outcome(answer)})
        if answer is False:
            break
        if answer is None:
            break
        chart = chart_string(labels, solver)
        changed = find_violations(windows, remaining, tuple(map(int, chart)))
        assert changed
        witnesses.append({"chart": chart, "violates": changed})
        remaining.difference_update(changed)
    row["violations"] = witnesses
    row["batches"] = batches
    row["forced"] = sorted(remaining) if batches and batches[-1]["status"] == "unsat" else []
    row["unknown"] = sorted(remaining.difference(row["forced"]))


def census(windows, labels, solver, row, deadline):
    charts = []
    remaining = set(range(len(windows)))
    violations = []
    chart = row["witness"]
    status = "sat" if chart is not None else "unknown"
    if chart is None and process_time() < deadline:
        status, chart = full_status(solver, labels, deadline)
    while chart is not None:
        charts.append(chart)
        changed = find_violations(windows, remaining, tuple(map(int, chart)))
        if changed:
            violations.append({"chart": chart, "violates": changed})
            remaining.difference_update(changed)
        solver.add_clause([-label[int(c)] for label, c in zip(labels, chart)])
        status, chart = full_status(solver, labels, deadline)
        if len(charts) >= MAX_CENSUS:
            break
    row["charts"] = charts
    row["census"] = {"sat": "limit", "unsat": "complete", "unknown": "unknown"}[status]
    row["violations"] = violations
    row["forced"] = sorted(remaining) if status == "unsat" else []
    row["unknown"] = sorted(remaining.difference(row["forced"]))


def merged(phases, count):
    any_witness = any(row["witness"] or row.get("violations") or row.get("charts") for row in phases)
    result = []
    for index in range(count):
        refuted = any(index in witness["violates"] for row in phases for witness in row.get("violations", ()))
        proved = all(row["status"] == "unsat" or index in row.get("forced", ()) for row in phases)
        result.append("counterexample" if refuted else "forced" if any_witness and proved else "unknown")
    return result


def compare(sizes, training, windows, method, seconds=METHOD_SECONDS):
    start = process_time()
    deadline = start + seconds
    phases, open_phases = [], []
    try:
        # Keep the query formula out of phase feasibility decisions.
        for phase in range(3):
            labels, clauses, top = sat_search.model(sizes, training, phase)
            solver = w149.solver_for(clauses)
            open_phases.append((phase, labels, solver, top))
            phases.append(phase_start(sizes, training, phase, labels, solver, deadline))
        unresolved = [item for item in open_phases if phases[item[0]]["status"] != "unsat"]
        unresolved.sort(key=lambda item: (phases[item[0]]["status"] == "unknown", item[0]))
        for serial, (phase, labels, solver, top) in enumerate(unresolved):
            now = process_time()
            share = max(0, deadline - now) / (len(unresolved) - serial)
            row = phases[phase]
            if method == "direct":
                direct(windows[phase], labels, solver, top, row, now + share)
            else:
                census(windows[phase], labels, solver, row, now + share)
        return {"method": method, "phases": phases, "forecast": merged(phases, len(windows[0])),
                "cpu_seconds": process_time() - start}
    finally:
        for _, _, solver, _ in open_phases:
            solver.delete()


def worker():
    resource.setrlimit(resource.RLIMIT_CPU, (HARD_SECONDS, HARD_SECONDS))
    task = json.load(sys.stdin)
    windows = [s.queries(task["arms"], phase) for phase in range(3)]
    payload = {mode: compare(s.SIZES, task["training"], windows, mode)
               for mode in ("direct", "census")}
    json.dump({"methods": payload, "cpu_seconds": process_time()}, sys.stdout, separators=(",", ":"))


def run_job(pair):
    key, task = pair
    if task is None:
        return key, {"unavailable": True}
    env = {**os.environ, "TMPDIR": str(s.GENERATED), "OPENBLAS_NUM_THREADS": "1",
           "OMP_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}
    run = subprocess.run([sys.executable, "-B", __file__, "worker"], input=json.dumps(task), env=env,
                         text=True, capture_output=True)
    if run.returncode in {-signal.SIGXCPU, -signal.SIGKILL}:
        output = {"hard_cap": True, "cpu_seconds": HARD_SECONDS}
    elif run.returncode != 0:
        raise RuntimeError(f"Case {key} exited {run.returncode}\n{run.stderr}")
    else:
        output = json.loads(run.stdout)
    print(f"Case {key}: {output.get('cpu_seconds', 0):.2f} CPU s", flush=True)
    return key, output


def main():
    start, wall = s.utc(), perf_counter()
    tasks = s.checked(s.GENERATED / "tasks.json", s.inputs()["tasks"])
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(run_job, tasks.items()))
    forecasts = s.GENERATED / "forecasts.json"
    s.save(forecasts, {"began": start, "sealed": s.utc(), "wall_seconds": perf_counter() - wall,
                       "packets": results})
    s.save(s.RESULTS / "seal.json", {"sealed": s.utc(), "forecasts": s.record(forecasts)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "worker"))
    {"run": main, "worker": worker}[parser.parse_args().stage]()
