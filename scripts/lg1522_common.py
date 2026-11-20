"""Scoped receipts and timed, reaped children for the 31-card puzzle checks."""
from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import subprocess
import sys

from lb1394_common import awake, utc
from sc1409_replay_io import read, write

WORK = Path("generated/lg1522")
OUT = Path("results/ljgrade31_1522_20261120")
COPY = WORK / "job_copy"
LONG = Path("results/eagersuffix30_1487_20261120")
PLAN = COPY / LONG / "LONGJOB_PLAN.json"
THRESHOLDS = Path("results/deckclause_1483_20261119/PINS.json")
LABELS = ("en0", "en1", "fi0", "fi1", "null")
GIB = 1 << 30
MINIMUM = 1007
READABLE = -2.46


def setup():
    for path in (WORK / "tmp", WORK / "cache", WORK / "runs", OUT):
        path.mkdir(parents=True, exist_ok=True)
    for variable in ("TMP", "TEMP", "TMPDIR"):
        os.environ[variable] = str((WORK / "tmp").resolve())
    os.environ["PYTHONPYCACHEPREFIX"] = str((WORK / "cache").resolve())
    os.environ["XDG_CACHE_HOME"] = str((WORK / "cache").resolve())
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                     "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[variable] = "1"


def initialize():
    start = datetime(2026, 11, 20, 15, 42, 12, tzinfo=timezone.utc)
    elapsed = (datetime.now(timezone.utc) - start).total_seconds()
    write(OUT / "START.json", dict(utc=start.isoformat(), elapsed_at_capture=elapsed,
                                  awake_origin=awake() - elapsed, clock="CLOCK_UPTIME_RAW",
                                  free_bytes=18160000 * 1024, disk_floor_bytes=6 * GIB,
                                  worker_slots=2, awake_cap_seconds=14400))


def remaining():
    return read(OUT / "START.json")["awake_origin"] + 14400 - awake()


def checkpoint(name, **fields):
    data = dict(utc=utc(), remaining_seconds=remaining(),
                free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", data)
    return data


def run_child(name, command, budget, deadline=None):
    """Run a single solver process with a deadline and always reap that PID."""
    now = awake()
    free = shutil.disk_usage(WORK).free
    limit = min(budget, remaining() - 90, deadline - now if deadline is not None else budget)
    timing = WORK / "runs" / f"{name}.timing.json"
    launch = dict(utc=utc(), free_bytes_before=free, budget_seconds=budget, allowed_seconds=limit)
    write(timing, dict(launch, status="CHECKED"))
    if free < 6 * GIB or limit <= 0:
        write(timing, dict(launch, status="NOT_LAUNCHED"))
        raise RuntimeError(f"{name}: disk floor or awake time limit")
    with (WORK / "runs" / f"{name}.log").open("w") as log:
        process = subprocess.Popen([str(arg) for arg in command], stdout=log, stderr=subprocess.STDOUT)
        timed_out = False
        try:
            process.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            timed_out = True
        finally:
            if process.poll() is None:
                process.kill()
            process.wait()
            write(timing, dict(launch, status="REAPED", rc=process.returncode,
                               awake_seconds=awake() - now, timed_out=timed_out))
    return read(timing)


def python():
    return [sys.executable, "-B"]
