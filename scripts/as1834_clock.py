"""Awake deadlines and small, exclusive stage receipts."""

from datetime import datetime, timezone
from functools import cache
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import json
import subprocess
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/alphasize_1834_20261126"
WORK = OUT / "generated"
STAGE_BOUNDS = {0: 20 * 60, 1: 25 * 60, 2: 75 * 60, 3: 15 * 60, 4: 20 * 60}


def read(name):
    return json.loads((OUT / f"{name}.json").read_text())


@cache
def start():
    return read("START")


def elapsed():
    return clock_gettime(CLOCK_UPTIME_RAW) - start()["start_awake"]


def tick(deadline=None):
    age = elapsed()
    hard = start()["hard_awake_seconds"]
    if not 0 <= age < hard or deadline is not None and age >= deadline:
        raise TimeoutError(f"Awake deadline at {age:.3f} seconds")
    return age


def disk_check():
    free = disk_usage(ROOT).free
    if free < 2 * (1 << 30):
        raise OSError("Fewer than 2 GiB free for this run")
    return free


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return round(process_time() + children.ru_utime + children.ru_stime, 6)


def checkpoint(name, status, **fields):
    result = dict(status=status, utc=datetime.now(timezone.utc).isoformat(),
                  awake_seconds=round(tick(), 3), cpu_seconds=cpu(), **fields)
    path = OUT / f"{name}.json"
    with path.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(f"{name} {status} at {result['awake_seconds']:.3f}s", flush=True)
    return result


def begin(stage):
    age = tick()
    deadline = STAGE_BOUNDS[0] if stage == 0 else min(
        age + STAGE_BOUNDS[stage], start()["hard_awake_seconds"] - 90)
    tick(deadline)
    if stage != 0:
        checkpoint(f"STAGE{stage}_START", "RUNNING", deadline_awake_seconds=round(deadline, 3),
                   free_bytes=disk_check())
    return lambda: tick(deadline)


def git(*args, timeout=40):
    disk_check()
    return subprocess.check_output(
        ["git", "-c", "pack.threads=1", "-c", "fetch.parallel=1", *args], cwd=ROOT,
        timeout=timeout, text=True,
    ).strip()
