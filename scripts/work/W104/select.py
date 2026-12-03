"""Run W067's finite chart menu on training-only stdin workers and seal it."""

import argparse
import json
import os
import resource
import signal
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import common as c


THREADS = {
    "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1",
    "MKL_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1",
}


def finite_menu(serial, bodies):
    import numpy as np
    from scipy.linalg import null_space

    import ambiguity
    import spectral

    assert tuple(map(len, bodies)) == c.LENGTHS[:6]
    basis = null_space(np.ones((1, spectral.N)))
    phases, selected = [], None
    for phase in range(3):
        receipt, bank = spectral.phase_menu(bodies, phase, serial, basis)
        raw = {tuple(map(int, key)): loss for key, loss in bank}
        center = min(raw, key=lambda chart: (raw[chart], chart))
        nearby = ambiguity.radius_two(center, c.SIZES)
        windows = ambiguity.triplet_labels(bodies, phase)
        baseline = {chart for chart in raw if ambiguity.recurrence(windows, chart)}
        expanded = baseline | {chart for chart in nearby if ambiguity.recurrence(windows, chart)}
        assert len(baseline) == receipt["verified_candidates"]
        for chart in expanded:
            assert c.prior.valid(c.prior.split_score(bodies, phase, chart))
            assert ambiguity.prefix_identity(windows, chart)
        phases.append({
            "phase": phase, "raw": len(raw), "nearby": len(nearby), "union": len(raw.keys() | nearby),
            "center": "".join(map(str, center)), "center_loss": raw[center],
            "legal_baseline": ["".join(map(str, chart)) for chart in sorted(baseline)],
            "legal": ["".join(map(str, chart)) for chart in sorted(expanded)],
        })
        if expanded and selected is None:
            selected = {"phase": phase, "chart": phases[-1]["legal"][0]}
    return {"status": "finished", "selected": selected, "phases": phases}


def worker():
    resource.setrlimit(resource.RLIMIT_CPU, (c.BUDGET, c.BUDGET + 1))
    payload = json.load(sys.stdin)
    row = finite_menu(payload["serial"], payload["bodies"])
    used = process_time()
    if used >= c.BUDGET:
        row = {"status": "unknown", "cap": "measured"}
    print(json.dumps({**row, "cpu_seconds": used}), flush=True)


def run_worker(item):
    key, bodies = item
    result = subprocess.run(
        [sys.executable, "-B", str(c.SCRIPTS / "select.py"), "worker"],
        input=json.dumps({"serial": int(key[1:]), "bodies": bodies}), text=True,
        capture_output=True, env={**os.environ, **THREADS}, check=False,
    )
    if result.returncode == -signal.SIGXCPU:
        return key, {"status": "unknown", "cap": "SIGXCPU", "cpu_seconds": c.BUDGET}
    try:
        result.check_returncode()
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"Packet {key} worker exited: {result.stderr}") from exc
    return key, json.loads(result.stdout)


def select(cohort):
    started, wall = c.utc(), perf_counter()
    inputs = c.load(c.receipt(cohort, "inputs"))["files"]
    training_path = c.datafile(cohort, "training")
    c.verify(training_path, inputs["training"])
    training = c.load(training_path)
    assert len(training) == c.PACKETS
    with ThreadPoolExecutor(max_workers=2) as pool:
        selections = dict(pool.map(run_worker, training.items()))
    path = c.receipt(cohort, "selection")
    c.save(path, {
        "started_utc": started, "sealed_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "training": c.record(training_path), "budget_cpu_seconds": c.BUDGET,
        "threads": THREADS, "packets": selections,
    })
    c.save(c.receipt(cohort, "selection_seal"), {"selection": c.record(path), "utc": c.utc()})
    print(f"Sealed {len(selections)} training-only menus", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("main", "worker"))
    command = parser.parse_args().command
    if command == "worker":
        worker()
    else:
        select(command)
