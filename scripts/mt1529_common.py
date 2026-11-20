"""Paths, clock and owned-child supervision for MISSTRACE29."""
import os
from pathlib import Path
import shutil
import signal
import subprocess

import kn25_1493_watch as watch
from lb1394_common import awake, utc
from sc1409_replay_io import pin, read, verify, write

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/mt1529"
OUT = ROOT / "results/misstrace29_1529_20261120"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
GIB = 1 << 30
PYTHON = Path.home() / "eyeloop/venv/bin/python"
SCRIPTS = ROOT / "scripts"
MISSES = ("391-open-en0", "400-graded-en1")
HITS = ("391-open-en1", "400-open-fi0", "400-graded-en0")
NULL = "391-shuffle"
FRACTIONS = (0, 5, 10, 20, 40)
SEEDS = (1529001, 1529002)
PREFIX = (37, 39, 45, 38, 52, 47, 45, 45, 43)


def terminate_owned(process):
    try:
        os.kill(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def setup():
    os.chdir(ROOT)
    watch.WORK, watch.OUT = WORK, OUT
    watch.remaining = remaining
    watch.terminate = terminate_owned
    watch.setup()
    os.environ["PYTHONPATH"] = str(SCRIPTS)


def remaining():
    return read(OUT / "START.json")["awake_clock"] + 10800 - awake()


def checkpoint(name, **fields):
    return watch.checkpoint(name, **fields)


def job(name, cap, args, *, solver=False, observe_lazy=False):
    def command(began):
        return [PYTHON, "-B", *args(began)] if solver else args(began)
    return watch.Job(name, cap, command, observe_lazy=observe_lazy)


def batch(tasks):
    pending = iter(tasks)
    results = {}

    def lane():
        for task in pending:
            if remaining() < task.cap + watch.RESERVE or shutil.disk_usage(WORK).free < 6 * GIB:
                results[task.name] = dict(reaped=False, status="NOT_LAUNCHED",
                                          remaining=remaining(), free=shutil.disk_usage(WORK).free)
                continue
            results[task.name] = yield task

    watch.supervise(first=lane(), second=lane())
    return results


def git(*args):
    return subprocess.check_output(["git", *map(str, args)], cwd=ROOT, timeout=30)


def copied(spec, target, base=LANE2):
    source = Path(spec["path"])
    if not source.is_absolute():
        source = base / source
    verify(dict(spec, path=str(source)))
    shutil.copy2(source, target)
    return verify(dict(spec, path=str(target)))


def outputs(name):
    return WORK / "outputs" / (name + ".json")


def run_worker(action, name, cap, *arguments):
    return job(name, cap, lambda began: [SCRIPTS / "mt1529_worker.py", action, outputs(name),
                                           began, began + cap - .8, *arguments], solver=True)
