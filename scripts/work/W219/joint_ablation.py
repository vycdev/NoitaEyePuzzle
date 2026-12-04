"""Independently replay joint vetoes with and without training constraints."""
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
import two_sided
from independent import EqualityLinks, Glucose42, deterministic_model, query


def joint(training, phase, windows, deadline):
    rows, clauses, _ = deterministic_model(s.SIZES, training, phase)
    with Glucose42(bootstrap_with=clauses) as solver:
        encoding = EqualityLinks(rows, solver.nof_vars(), solver)
        required = encoding.conjunction([encoding.link(window) for window in windows])
        outcome = query(solver, required, deadline)
        if outcome != "sat":
            return {"status": outcome}
        model = {var for var in solver.get_model() if var > 0}
        chart = tuple(next(cls for cls, var in enumerate(row) if var in model) for row in rows)
        assert check.literal_legal_chart(s.SIZES, training, phase, chart)
        assert all(check.literal_link(chart, window) for window in windows)
        return {"status": outcome, "chart": "".join(map(str, chart))}


def audit_case(item, deadline):
    arms, training, phase = item["arms"], item["training"], item["phase"]
    selected = item["selected"]
    schedule = list(itertools.product(selected, ("trained", "holdout_only")))
    windows = s.queries(arms, phase)
    result = {arm: {} for arm in selected}
    for serial, (arm, mode) in enumerate(schedule):
        now = process_time()
        share = max(0, deadline - now) / (len(schedule) - serial)
        index = s.ARMS.index(arm) * 12
        if share == 0:
            row = {"status": "unknown"}
        else:
            row = joint(training if mode == "trained" else [], phase, windows[index:index + 12], now + share)
        result[arm][mode] = row
        if mode == "trained" and row["status"] == "sat":
            raise ValueError(f"{arm} joint certificate replay found legal chart {row['chart']}")
    return result


def worker():
    item = json.load(sys.stdin)
    resource.setrlimit(resource.RLIMIT_CPU, (max(1, floor(60 - item["original_cpu"])),) * 2)
    result = audit_case(item, 59 - item["original_cpu"])
    json.dump({"comparisons": result, "cpu_seconds": process_time()}, sys.stdout, separators=(",", ":"))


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
    protocol = s.GENERATED / "joint_ablation_protocol.md"
    with protocol.open("xb") as stream:
        stream.write(s.NOTE.read_bytes())
    original_seal = two_sided.path("seal", True)
    s.save(s.RESULTS / "joint_ablation_freeze.json", {"utc": s.utc(), "protocol": s.record(protocol),
           "source": s.record(s.HERE / "joint_ablation.py"), "forecast_seal": s.record(original_seal)})
    original = s.checked(two_sided.path("forecasts"), s.load(original_seal)["forecasts"])
    files = two_sided.input_receipt()
    tasks, answers = [s.checked(two_sided.path(name), files[name]) for name in ("tasks", "answers")]
    payload = {}
    for key, row in original["packets"].items():
        if "joint_phase_statuses" not in row:
            continue
        selected = [arm for arm in s.ARMS[1:] if row["joint_phase_statuses"][arm] == ["unsat"] * 3]
        if selected:
            payload[key] = {**tasks[key], "phase": answers[key]["phase"], "original_cpu": row["cpu_seconds"],
                            "selected": selected}
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(run_job, payload.items()))
    totals = {arm: Counter() for arm in s.ARMS[1:]}
    for key, result in results.items():
        for arm in payload[key]["selected"]:
            counts = totals[arm]
            counts["selected"] += 1
            if result.get("hard_cap"):
                counts["hard_cap"] += 1
                continue
            row = result["comparisons"][arm]
            counts[f"trained_{row['trained']['status']}"] += 1
            counts[f"holdout_only_{row['holdout_only']['status']}"] += 1
            counts["confirmed_training_dependence"] += (row["trained"]["status"] == "unsat"
                                                       and row["holdout_only"]["status"] == "sat")
    result = {"began": start, "ended": s.utc(), "wall_seconds": perf_counter() - wall,
              "totals": {arm: dict(values) for arm, values in totals.items()}, "packets": results}
    s.save(s.RESULTS / "joint_ablation.json", result)
    print(result["totals"], flush=True)


if __name__ == "__main__":
    worker() if len(sys.argv) > 1 and sys.argv[1] == "worker" else main()
