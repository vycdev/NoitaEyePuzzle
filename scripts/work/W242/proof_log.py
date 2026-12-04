"""Turn targeted W242 contradictions into independently checked RUP proofs."""

import argparse
import hashlib
import json
import resource
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import work as w
import independent as ind
import shared as s
import solve
import verify
from pysat.solvers import Cadical195

CAP = {"batch": 120, "projection": 36}


class Clauses:
    def __init__(self, formula):
        self.formula = formula

    def add_clause(self, clause):
        self.formula.append(list(clause))


def build(task):
    p, training, kind = task["phase"], task["training"], task["kind"]
    if kind == "projection":
        return solve.w149.projected_model(s.SIZES, training, p), None
    labels, formula, top = solve.sat_search.model(s.SIZES, training, p)
    encoder = solve.LinkClauses(labels, top, Clauses(formula))
    windows = verify.direct_windows(task["arms"], p)
    query = []
    for i, forbidden in task["batch"]:
        bad = encoder.bad(windows[i])
        query.append(-bad if forbidden else bad)
    formula.append(query)
    return formula, labels


def verify_rup(formula, trace, deadline):
    """Check each retained learned clause by unit propagation in a different engine."""
    checked = deletions = 0
    with ind.Glucose42(bootstrap_with=formula) as checker:
        for index, line in enumerate(trace):
            if process_time() >= deadline:
                return {"status": "check_cap", "checked": checked, "deletions": deletions}
            fields = line.split()
            if fields[0] == "d":
                # Keeping deleted clauses only strengthens the RUP propagation check.
                deletions += 1
                continue
            assert fields[-1] == "0", line
            learned = [int(x) for x in fields[:-1]]
            if checker.propagate(assumptions=[-lit for lit in learned])[0]:
                return {"status": "non_rup", "checked": checked, "deletions": deletions, "line": index}
            checked += 1
            if not checker.add_clause(learned, no_return=False):
                return {"status": "verified", "checked": checked, "deletions": deletions,
                        "contradiction_line": index}
    return {"status": "no_contradiction", "checked": checked, "deletions": deletions}


def tiny():
    clauses = [[1, 2], [-1, 2], [1, -2], [-1, -2]]
    with Cadical195(bootstrap_with=clauses, with_proof=True) as solver:
        assert not solver.solve()
        proof = solver.get_proof()
    verified = verify_rup(clauses, proof, process_time()+1)
    assert verified["status"] == "verified"
    bad = verify_rup([[1, 2]], ["-2 0", "0"], process_time()+1)
    assert bad["status"] == "non_rup"
    return {"real_conflict": verified["status"], "invalid_trace": bad["status"]}


def formula_digest(formula):
    return hashlib.sha256(json.dumps(formula, separators=(",", ":")).encode()).hexdigest()


def worker():
    task = json.load(sys.stdin)
    cap = CAP[task["kind"]]
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
    formula, labels = build(task)
    attempts = []
    end_check = cap - 0.4
    for variant, end_solve in (("normal", cap * 0.53), ("plain", cap - 2.0)):
        with Cadical195(bootstrap_with=formula, with_proof=True) as solver:
            solver.configure({"seed": 149})
            if variant == "plain":
                solver.configure({"plain": 1})
            if labels is not None and task.get("hint"):
                w.set_hint(solver, labels, task["hint"])
            ans = solve.w149.search(solver, [], end_solve)
            attempt = {"variant": variant, "solve": solve.w149.sat_outcome(ans),
                       "conflicts": solver.accum_stats()["conflicts"], "process_cpu": process_time()}
            attempts.append(attempt)
            if ans is None:
                continue
            if ans is True:
                if labels is None:
                    attempt["members"] = [var-1 for var in solver.get_model() if 1 <= var <= sum(s.SIZES)]
                else:
                    attempt["chart"] = solve.chart_string(labels, solver)
                break
            trace = solver.get_proof()
        attempt["trace_lines"] = len(trace)
        attempt["verify"] = verify_rup(formula, trace, end_check)
        if attempt["verify"]["status"] != "verified":
            continue
        name = f"rup_{task['serial']}_{task['phase']}_{task['kind']}"
        certificate = w.GENERATED / f"{name}.drat"
        with certificate.open("x") as stream:
            for line in trace[:attempt["verify"]["contradiction_line"]+1]:
                print(line, file=stream)
        attempt["certificate"] = s.record(certificate)
        break
    json.dump({"attempts": attempts, "cpu_seconds": process_time(), "formula_clauses": len(formula),
               "formula_sha256": formula_digest(formula)},
              sys.stdout, separators=(",", ":"))


def run_job(item):
    key, payload = item
    result = w.launch("worker", payload, CAP[payload["kind"]], script=w.HERE / "proof_log.py")
    summary = [attempt.get("verify", {}).get("status", attempt["solve"]) for attempt in result.get("attempts", [])]
    print(f"Proof {key}: {summary} in {result['cpu_seconds']:.2f} CPU s", flush=True)
    return key, result


def planned_jobs(tasks, sealed):
    jobs = {}
    for key, result in sealed["packets"].items():
        if key not in tasks or tasks[key] is None:
            continue
        for p in range(3):
            rows = [result[mode]["phases"][p] for mode in w.METHODS if "phases" in result[mode]]
            batch = sorted({(int(i), val) for row in rows
                            for i, val in row.get("individual", {}).get("ruled_out", {}).items()})
            if batch:
                jobs[f"{key}/{p}/batch"] = {**tasks[key], "serial": key, "phase": p, "batch": batch,
                                              "kind": "batch", "hint": result["spectral"]["hints"][p]["chart"]}
            if key in ("07", "11") and any(["projection", "unsat"] in row["attempts"] for row in rows):
                jobs[f"{key}/{p}/projection"] = {**tasks[key], "serial": key, "phase": p, "kind": "projection"}
    return jobs


def remaining_projections(tasks):
    earlier = s.load(w.receipt("proof_log"))
    if not earlier["totals"].get("projection_verified"):
        return {}
    previous_replay = s.load(w.receipt("proof_replay"))
    jobs = {}
    for key, result in previous_replay["packets"].items():
        for row in result["phases"]:
            p = row["phase"]
            identifier = f"{key}/{p}/projection"
            if row["empty"] == "unknown" and identifier not in earlier["jobs"]:
                jobs[identifier] = {**tasks[key], "serial": key, "phase": p, "kind": "projection"}
    return jobs


def run(extra=False):
    begin, wall = s.utc(), perf_counter()
    tasks = s.checked(w.bulk("tasks"), w.inputs()["tasks"])
    sealed = w.forecasts()
    jobs = remaining_projections(tasks) if extra else planned_jobs(tasks, sealed)
    name = "proof_log_extra" if extra else "proof_log"
    protocol = w.GENERATED / f"{name}_protocol.md"
    with protocol.open("xb") as dst:
        dst.write(w.NOTE.read_bytes())
    s.save(w.receipt(f"{name}_freeze"), {"utc": begin, "note": s.record(protocol),
                                           "source": s.record(w.HERE / "proof_log.py"), "caps": CAP,
                                           "jobs": {key: value.get("batch") for key, value in jobs.items()}})
    validation = tiny()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(run_job, jobs.items()))
    totals = Counter()
    for key, row in results.items():
        kind = jobs[key]["kind"]
        last = row.get("attempts", [{}])[-1]
        status = last.get("verify", {}).get("status", last.get("solve", "hard_cap"))
        totals[f"{kind}_{status}"] += 1
    s.save(w.receipt(name), {"began": begin, "ended": s.utc(), "wall_seconds": perf_counter()-wall,
                                    "tiny": validation, "totals": dict(totals), "jobs": results})
    print(dict(totals), flush=True)
    assert not any(key.endswith("_sat") for key in totals), "A replay found a possible contradiction to the forecast"


def recheck():
    start, wall = s.utc(), perf_counter()
    tasks = s.checked(w.bulk("tasks"), w.inputs()["tasks"])
    all_jobs = {**planned_jobs(tasks, w.forecasts()), **remaining_projections(tasks)}
    replayed = {}
    for run_name in ("proof_log", "proof_log_extra"):
        report = s.load(w.receipt(run_name))
        for key, result in report["jobs"].items():
            verified = [a for a in result.get("attempts", []) if a.get("certificate")]
            if not verified:
                continue
            case, phase, kind = key.split("/")
            path = w.GENERATED / f"rup_{case}_{phase}_{kind}.drat"
            assert len(verified) == 1 and s.record(path) == verified[0]["certificate"]
            formula, _ = build(all_jobs[key])
            assert formula_digest(formula) == result["formula_sha256"]
            checked = verify_rup(formula, path.read_text().splitlines(), process_time()+32)
            assert checked["status"] == "verified", (key, checked)
            replayed[key] = checked
    s.save(w.receipt("proof_log_recheck"), {"began": start, "ended": s.utc(),
                                            "wall_seconds": perf_counter()-wall, "verified": replayed})
    print(f"Rechecked {len(replayed)} serialized proof logs", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "extra", "recheck", "worker"))
    {"run": run, "extra": lambda: run(extra=True), "recheck": recheck, "worker": worker}[parser.parse_args().stage]()
