"""Convert macOS live CPU samples to seconds before enforcing frozen case budgets."""

import ctypes
from hashlib import pbkdf2_hmac
import sys
from time import sleep
from unittest.mock import patch

import sj1902_intake as intake
import sj1902_run as blind
from ft1578_runtime import Child, ROOT, environment, pin, read, task_info, write
from wr1784_runtime import push

REAPED_S1 = {
    "returncode": 0, "watchdog": None, "reaped": True, "pid": 65800,
    "launched_utc": "2026-11-27T06:03:23.842+00:00",
    "finished_utc": "2026-11-27T06:29:40.731+00:00", "awake_seconds": 1576.881249,
    "cap_awake_seconds": 10853.17549620918, "cpu_seconds": 1562.688896,
    "peak_rss_bytes": 1461190656, "peak_sampled_threads": 1, "free_bytes_before": 126156800000,
}
TIMEBASE = (ctypes.c_uint32 * 2)()
assert ctypes.CDLL(None).mach_timebase_info(ctypes.byref(TIMEBASE)) == 0


def sampled_cpu(pid):
    rss, ticks_over_billion, threads = task_info(pid)
    seconds = None if ticks_over_billion is None else ticks_over_billion * TIMEBASE[0] / TIMEBASE[1]
    return rss, seconds, threads


def control():
    child = Child("sj1902_watchdog.py", ("control-worker",),
                  intake.WORK / "logs/guard-converted-control.log", 15)
    try:
        while True:
            _, sample, _ = sampled_cpu(child.proc.pid)
            got = child.poll("cpu" if sample is not None and sample >= 1 else None)
            if got:
                assert got["watchdog"] == "cpu" and 0.9 <= got["cpu_seconds"] < 1.5, got
                return got | {"live_sample_seconds": sample}
            sleep(.05)
    finally:
        if child.result is None:
            child.poll("interrupted")


def correction():
    receipt = intake.receipt
    out = intake.WORK / "solve/S1.arm-A.json"
    raw = read(out)
    assert raw["status"] == "CAPPED" and "key" not in raw
    assert raw["solver_cpu_seconds"] > blind.ARM_CPU
    got = control()
    before = receipt("STAGE1_INITIAL_START")
    write(before, read(receipt("STAGE1_START")))
    raw_pin = pin(out)
    recovered_reason = ("The unchanged solver reached its guard after a native SAT batch. "
                        "It emitted no key at any time. Its overrun is charged to measured CPU.")
    raw.update(reason="cpu cap with watchdog overrun", cap_note=recovered_reason)
    spec = read(receipt("PROTOCOL"))["packets"]["S1"]
    marked = REAPED_S1 | {"watchdog": "cpu", "overrun_seconds": REAPED_S1["cpu_seconds"] - blind.ARM_CPU,
                          "watchdog_observation": "internal guard at first return from native call"}
    blind.record_decision("S1", read(receipt("MENU_S1")), spec, raw, marked)
    first = {case: read(receipt(f"DECISION_{case}")) for case in ("S1", "S2")}
    accounted = sum(entry[f"{part}_cpu_seconds"] for entry in first.values()
                    for part in ("root", "proposal", "solver"))
    correction_receipt = receipt("GUARD_CORRECTION")
    intake.checkpoint("GUARD_CORRECTION", "LIVE_CPU_CONVERSION_VERIFIED",
                      recovered_case="S1", solver_output=raw_pin, reaped=REAPED_S1,
                      before=pin(before), first_invocation_measured_worker_cpu_seconds=accounted,
                      first_invocation_controller_cpu_unmeasured=True,
                      correction_invocation_cpu_seconds=intake.cpu(),
                      sanity_control=got, mach_timebase=dict(numer=TIMEBASE[0], denom=TIMEBASE[1]),
                      solver_ceiling_cpu_seconds=blind.ARM_CPU,
                      change="The live meter divided Mach ticks by 1e9 as if they were nanoseconds. "
                             "Convert the ticks using mach_timebase_info before applying the existing ceiling.",
                      recovered_case_scope=recovered_reason,
                      design_unchanged=True, vault_locked=True)
    commit = push("Record step 1902 process-level CPU ceiling enforcement",
                  [correction_receipt, before, ROOT / "scripts/sj1902_watchdog.py"])
    intake.checkpoint("GUARD_CORRECTION_PUSH", "ON_ORIGIN_MAIN", commit=commit)


def main():
    action = sys.argv[1]
    if action == "control-worker":
        pbkdf2_hmac("sha256", b"step 1902 CPU timer", b"practice", 100_000_000)
        raise RuntimeError("The live CPU control unexpectedly finished")
    environment(intake.WORK / "tmp")
    if action == "correct":
        correction()
    else:
        with (patch.object(blind, "task_info", sampled_cpu),
              patch.object(blind.joint.prior.paired, "task_info", sampled_cpu)):
            blind.solve_panel(action)


if __name__ == "__main__":
    main()
