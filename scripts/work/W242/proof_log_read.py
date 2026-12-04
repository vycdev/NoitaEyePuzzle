"""Recheck immutable stored W242 proof logs without searching a SAT formula."""

import json
import resource
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import proof_log as log
import shared as s
import work as w

CHECK_SECONDS = 70
PROCESS_CAP = 74


def worker():
    resource.setrlimit(resource.RLIMIT_CPU, (PROCESS_CAP, PROCESS_CAP))
    task = json.load(sys.stdin)
    case, phase, kind = task["serial"], task["phase"], task["kind"]
    path = w.GENERATED / f"rup_{case}_{phase}_{kind}.drat"
    assert s.record(path) == task["certificate"]
    formula, _ = log.build(task)
    assert log.formula_digest(formula) == task["formula_sha256"]
    checked = log.verify_rup(formula, path.read_text().splitlines(), process_time()+CHECK_SECONDS)
    assert checked["status"] in ("verified", "check_cap"), (case, phase, kind, checked)
    json.dump({**checked, "cpu_seconds": process_time()}, sys.stdout, separators=(",", ":"))


def run_job(pair):
    key, payload = pair
    row = w.launch("worker", payload, PROCESS_CAP, script=w.HERE / "proof_log_read.py")
    print(f"Stored proof {key}: {row.get('status', 'hard_cap')}", flush=True)
    return key, row


def main():
    start, wall = s.utc(), perf_counter()
    tasks = s.checked(w.bulk("tasks"), w.inputs()["tasks"])
    known_jobs = {**log.planned_jobs(tasks, w.forecasts()), **log.remaining_projections(tasks)}
    jobs = {}
    for name in ("proof_log", "proof_log_extra"):
        report = s.load(w.receipt(name))
        for key, result in report["jobs"].items():
            certificates = [attempt["certificate"] for attempt in result.get("attempts", [])
                            if "certificate" in attempt]
            if certificates:
                assert len(certificates) == 1
                jobs[key] = {**known_jobs[key], "formula_sha256": result["formula_sha256"],
                             "certificate": certificates[0]}
    with ThreadPoolExecutor(max_workers=2) as pool:
        replayed = dict(pool.map(run_job, jobs.items()))
    counts = Counter(row.get("status", "hard_cap") for row in replayed.values())
    s.save(w.receipt("proof_log_read"), {"began": start, "ended": s.utc(),
                                          "wall_seconds": perf_counter()-wall, "cap": CHECK_SECONDS,
                                          "source": s.record(w.HERE / "proof_log_read.py"),
                                          "counts": dict(counts), "results": replayed})
    print(dict(counts), flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        worker()
    else:
        main()
