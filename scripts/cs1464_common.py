"""Workspace, awake-time accounting and watchdog for CRIBSHAPE."""
from functools import cache
from pathlib import Path
import subprocess

import cf1453_watch as watchdog
from lb1394_common import awake
from sc1409_replay_io import read

WORK = Path("generated/cs1464")
OUT = Path("results/cribshape_1464_20261119")
PYTHON = watchdog.PYTHON
Job = watchdog.Job
checkpoint = watchdog.checkpoint
remaining = watchdog.remaining


@cache
def started():
    return read(OUT / "START.json")["awake_start"]


def setup():
    watchdog.WORK = WORK
    watchdog.OUT = OUT
    watchdog.started = started
    watchdog.setup()


def group(jobs):
    results = {}
    for i in range(0, len(jobs), 2):
        def lane(job):
            return (yield job)

        results.update(watchdog.supervise(**{j.name: lane(j) for j in jobs[i:i + 2]}))
    return results


def require_frozen():
    path = OUT / "FREEZE.json"
    committed = subprocess.check_output(["git", "show", f"HEAD:{path}"])
    assert path.read_bytes() == committed
    return read(path)
