"""Recheck a capped period-10, width-30 support setting with exact fast counts."""

import json
import signal
import subprocess
import time

import exception_minimum as intervals
from screen import RESULTS, inputs, matched_packet, set_cpu_limit, utc, write_receipt
from support_exceptions import kept, optimize_and_check, qualify_tiny
from support_minimum import FLAGS, run_child, total_cpu

ITEM_BUDGET = 1500
REPLAY_BUDGET = 110
SETTING = (10, 30)


def receipt(name):
    return json.loads((RESULTS / (name + ".json")).read_text())


def find(rows):
    return next((row for row in rows if (row["period"], row["cap"]) == SETTING), None)


def check(tapes, physical, prior, numeric, start_cpu, budget):
    period, cap = SETTING
    origins = prior["upper_witness"]["origins"] if prior else numeric["origins"]
    initial = max((origins, numeric["origins"], (0,) * len(tapes)),
                  key=lambda option: kept(physical, period, cap, option))
    try:
        primary = [(period, cap, tapes, initial, 0)]
        raw = [(period, cap, physical, initial, 0)]
        row, = optimize_and_check(primary, raw, start_cpu, budget, fast=True)
    except TimeoutError:
        return None
    except subprocess.CalledProcessError as error:
        if (error.returncode not in (-signal.SIGXCPU, -signal.SIGKILL)
                or total_cpu() - start_cpu < budget - 3):
            raise
        return None
    if prior is not None:
        assert prior["lower"] <= row["independent_exceptions"] <= prior["upper"]
    return row


def main():
    started = utc()
    start_cpu = total_cpu()
    wall_start = time.monotonic()
    old = receipt("support_exceptions")
    open_eye = find(old["eye_unresolved"])
    open_control = find(old["matched_histogram_control"]["unresolved"])
    if open_eye is None and open_control is None:
        return
    # Charge the aborted qualification and miscellaneous compilation/audit
    # CPU conservatively in addition to the measured stage receipts.
    prior_cpu = 115 + sum(receipt(name)["cpu_seconds"] for name in (
        "main", "clock", "clock_cuts", "cardinality", "compact_certificate", "support_minimum",
        "exceptions", "exception_minimum", "support_exceptions", "support_bounds",
    ))
    budget = min(REPLAY_BUDGET, int(ITEM_BUDGET - prior_cpu))
    if budget <= 0:
        return
    set_cpu_limit(budget)
    bounds = receipt("support_bounds")
    numeric = receipt("exception_minimum")
    try:
        assert not intervals.EXE.exists()
        build = run_child(["c++", *FLAGS, str(intervals.SOURCE), "-o", str(intervals.EXE)],
                          start_cpu, budget=budget)
        assert not build.stderr
        tiny = qualify_tiny(start_cpu, budget, fast=True)
        print(f"{utc()} optimized count qualified on {tiny} literal tuples", flush=True)

        tapes, physical, _, hashes, _ = inputs()
        assert hashes == receipt("main")["inputs"]
        eye = None
        if open_eye is not None:
            eye = check(tapes, physical, find(bounds["eye"]), find(numeric["eye"]), start_cpu, budget)
        comparison = None
        if open_control is not None:
            matched = old["matched_histogram_control"]
            sample, _ = matched_packet("histogram", tapes, matched["seed"])
            comparison = check(sample, sample, find(bounds["matched_histogram_control"]["table"]),
                               find(numeric["matched_histogram_control"]["eye_like_menu"]),
                               start_cpu, budget)
        result = {
            "started_utc": started, "finished_utc": utc(),
            "cpu_seconds": total_cpu() - start_cpu,
            "wall_seconds": time.monotonic() - wall_start,
            "budget_cpu": budget, "prior_cpu_conservative": prior_cpu,
            "tiny_cases": 192, "literal_tiny_tuples": tiny,
            "eye_attempted": open_eye is not None, "control_attempted": open_control is not None,
            "eye": eye, "matched_histogram_control": comparison,
        }
        print(write_receipt("support_fast.json", result), flush=True)
        for label, row in (("Eye", eye), ("histogram", comparison)):
            if row:
                print(label, row["common_exceptions"], row["independent_exceptions"])
        print(f"{result['cpu_seconds']:.3f} CPU s / {result['wall_seconds']:.3f} wall s")
    finally:
        intervals.EXE.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
