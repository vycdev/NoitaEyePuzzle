"""Timed single-worker children for the synthetic endpoint repair."""
import os
from pathlib import Path
from functools import cache
import shutil

import cf1453_watch as watchdog
from lb1394_common import awake
from sc1409_replay_io import read

WORK = Path("generated/er1459")
OUT = Path("results/endrepair_1459_20261119")
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
GIB = 1 << 30
CAP = 1200


@cache
def started():
    return read(OUT / "START.json")["awake_start"]


def setup():
    watchdog.WORK = WORK
    watchdog.OUT = OUT
    watchdog.started = started
    watchdog.setup()
    os.environ["PYTHONPYCACHEPREFIX"] = str((WORK / "cache").resolve())


def ensure_time(stage):
    if watchdog.remaining() <= watchdog.RESERVE:
        raise RuntimeError(f"{stage}: awake-time reserve reached")
    if shutil.disk_usage(WORK).free < 6 * GIB:
        raise RuntimeError(f"{stage}: free disk below 6 GiB")


def children(jobs):
    """Each job is (name, cap, command), with the child deadline as its last argument."""
    def lane(name, cap, command):
        return (yield job(name, cap, command))

    return watchdog.supervise(**{name: lane(name, cap, cmd) for name, cap, cmd in jobs})


def job(name, cap, command):
    def argv(began):
        return [PYTHON, "-B", *command, str(began + cap - 0.75)]

    return watchdog.Job(name, cap, argv)


checkpoint = watchdog.checkpoint
