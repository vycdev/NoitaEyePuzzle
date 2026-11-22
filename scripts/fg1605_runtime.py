"""Clock, pins and single-child limits for the fresh W4 practice gate."""
from datetime import datetime, timezone
import os
import signal

import lg1603_runtime as watchdog
from fm1577_common import ROOT, awake, read, utc, write
from gp1581_runtime import pin

WORK = ROOT / "generated/fg1605"
OUT = ROOT / "results/freshgate960_1605_20261122"
START_UTC = datetime.fromisoformat("2026-11-22T10:37:20+00:00")
LIMIT = 4 * 3600
RUNG_899_LIMIT = 3 * 3600 + 15 * 60
RESERVE = 240
ORDER = ("EN0", "FI1", "FI0", "EN1")
CUTS = {960: (92, 95, 110, 94, 127, 115, 110, 111, 106),
        899: (86, 89, 103, 88, 119, 108, 103, 104, 99)}
SEED_TEXT = "Noita W4 floor-reader sealed practice | FRESHGATE960 | 1605 | 2026-11-22"


def cell(root, shuffle=False):
    return f"W4-29-{root}-floor" + ("-shuffle" if shuffle else "")


def setup():
    os.umask(0o077)
    for name in ("tmp", "cache", "logs", "outcomes"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    watchdog.WORK = WORK
    watchdog.OUT = OUT
    watchdog.LIMIT = LIMIT
    watchdog.RESERVE = RESERVE
    os.environ.update(watchdog.environment())
    if not (OUT / "START.json").exists():
        now = awake()
        elapsed = (datetime.now(timezone.utc) - START_UTC).total_seconds()
        write(OUT / "START.json", dict(utc=START_UTC.isoformat(), sampled_utc=utc(),
                                       start_awake=now-elapsed, hard_awake_seconds=LIMIT,
                                       start_disk_free_bytes=134000000*1024,
                                       resources_at_awake_anchor=watchdog.resources()))


def deadline(rung=None):
    start = read(OUT / "START.json")["start_awake"]
    return start + (RUNG_899_LIMIT if rung == 899 else LIMIT - RESERVE)


def begin(name, rung=None):
    check_time(deadline(rung))
    checkpoint(f"{name}_START", status="RUNNING", resources=watchdog.resources(),
               deadline_awake=deadline(rung))


def check_time(stop):
    if awake() >= stop:
        raise TimeoutError("The measured-awake deadline was reached")


def checkpoint(name, **kwargs):
    return watchdog.checkpoint(name, **kwargs)


def timed(label, cap, script, *args):
    # Use the step 1603 single-child RSS sampler and reaper.
    return watchdog.timed(label, cap, script, *args)


def committed(path):
    return watchdog.verify_commit(path, "origin/main")


def require_freeze():
    committed(OUT / "PLAN.md")
    committed(OUT / "PINS.json")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    for spec in read(OUT / "PINS.json")["files"]:
        watchdog.assert_pin(ROOT / spec["path"], spec)


def install_signal_handlers():
    def interrupted(signum, _frame):
        raise SystemExit(128 + signum)

    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, interrupted)
