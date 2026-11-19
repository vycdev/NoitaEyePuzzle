"""Clock, paths and bounded child supervision for the synthetic panel."""
from functools import cache
from pathlib import Path

import cf1453_watch as watchdog
from er1459_watch import job
from lb1394_common import awake
from sc1409_replay_io import read

WORK = Path("generated/rg1462")
OUT = Path("results/repairguide_1462_20261119")
PRIOR = Path("results/endrepair_1459_20261119")
OLD_WORK = Path("generated/er1459")
SCRIPT = "scripts/rg1462_run.py"
CHILD = "scripts/rg1462_child.py"


@cache
def started():
    return read(OUT / "START.json")["awake_start"]


def setup():
    watchdog.WORK = WORK
    watchdog.OUT = OUT
    watchdog.started = started
    watchdog.setup()


def check_time(stage):
    remaining = watchdog.remaining()
    print(f"{stage}: {remaining:.1f} awake seconds remain", flush=True)
    assert remaining > watchdog.RESERVE, stage
    return remaining


def output(name):
    return WORK / "outputs" / f"{name}.json"


def child(name, budget, *args):
    return job(name, budget, [CHILD, *args])


checkpoint = watchdog.checkpoint
