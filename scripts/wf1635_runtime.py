"""Use the existing serial awake-time watchdog for step 1635."""
import os
import signal

from fm1577_common import ROOT, awake, read
import lg1603_runtime as watchdog

WORK = ROOT / "generated/wf1635"
OUT = ROOT / "results/widthfive960_1635_20261122"
ASSETS = watchdog.ASSETS
CLOSEOUT = 240
PREFIX_BUDGET = 900
ENDING_BUDGET = 300


def setup():
    os.umask(0o077)
    for leaf in ("tmp", "cache", "logs", "outputs", "packets", "answers"):
        (WORK / leaf).mkdir(parents=True, exist_ok=True)
    watchdog.WORK, watchdog.OUT = WORK, OUT
    watchdog.LIMIT = read(OUT / "START.json")["hard_awake_seconds"]
    watchdog.RESERVE = CLOSEOUT
    os.environ.update(watchdog.environment())

    def interrupted(signum, _frame):
        raise SystemExit(128 + signum)

    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, interrupted)


def begin(stage, required=0, reserve=CLOSEOUT):
    if awake() + required + reserve > watchdog.end():
        raise TimeoutError(f"{stage} cannot fit in the remaining measured awake time")
    return checkpoint(stage + "_START", status="RUNNING", resources=watchdog.resources(),
                      reserved_awake_seconds=required)


def checkpoint(stage, **fields):
    return watchdog.checkpoint(stage, **fields)


def timed(label, cap, script, *args):
    if awake() + cap + CLOSEOUT > watchdog.end():
        raise TimeoutError(f"{label} cannot fit its frozen budget before closeout")
    return watchdog.timed(label, cap, script, *args)


def verify(spec):
    path = ROOT / spec["path"]
    assert watchdog.same_bytes(watchdog.pin(path), spec), path
    return path
