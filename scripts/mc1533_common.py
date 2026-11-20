"""Measured awake-time scheduling for this synthetic Noita study."""
from pathlib import Path
import os
import shutil

from mt1529_common import terminate_owned
import kn25_1493_watch as watch
from lb1394_common import awake, utc
from sc1409_replay_io import pin, read, verify, write

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
WORK = ROOT / "generated/mc1533"
OUT = ROOT / "results/movecube29_1533_20261120"
GIB = 1 << 30
RESERVE = 240
PYTHON = Path.home() / "eyeloop/venv/bin/python"
MISSES = ("391-open-en0", "400-graded-en1")
HIT = "391-open-en1"
NULL = "391-shuffle"
DEV = ("dev-en0", "dev-en1", "dev-en2")
LABELS = (*MISSES, HIT, NULL)
RUNG = (1, 2, 3, 5)
CAP = 600
TEXTS = 400
MINIMUM = 1007
MANIFEST = WORK / "roots.json"


def setup():
    os.chdir(ROOT)
    watch.WORK, watch.OUT = WORK, OUT
    watch.remaining = remaining
    watch.terminate = terminate_owned
    watch.setup()


def remaining():
    return watch.started() + 10800 - awake()


def checkpoint(name, **fields):
    return watch.checkpoint(name, **fields)


def output(name):
    return WORK / "outputs" / f"{name}.json"


def job(name, cap, args, *, script=True, deadline=None, observe_lazy=False):
    def command(began):
        return [PYTHON, "-B", *args(began)] if script else args(began)
    return watch.Job(name, cap, command, deadline=deadline, observe_lazy=observe_lazy)


def can_launch(task):
    return (remaining() >= task.cap + RESERVE and shutil.disk_usage(WORK).free >= 6 * GIB
            and (task.deadline is None or awake() + task.cap <= task.deadline))


def batch(tasks, on_result=None, lanes=2):
    pending = iter(tasks)
    completed = {}

    def worker():
        for task in pending:
            if not can_launch(task):
                if on_result:
                    on_result(task, None)
                continue
            result = yield task
            completed[task.name] = result
            if on_result:
                on_result(task, result)

    watch.supervise(**{f"worker{i}": worker() for i in range(lanes)})
    return completed


def compact_timing(row):
    return {key: row[key] for key in ("launched_utc", "free_bytes_before", "budget_seconds",
                                     "awake_seconds", "watchdog", "peak_rss_bytes",
                                     "returncode", "reaped", "cpu_seconds")}
