"""Use the run-local workspace and separate worker disk and memory thresholds."""

import asyncio
from dataclasses import dataclass
import shutil
import os
from types import FunctionType

import ps1690_runtime as previous
from fm1577_common import GIB, ROOT

WORK = ROOT/"generated/floorbound660_1701"
OUT = ROOT/"results/floorbound660_1701_20261123"
START = OUT/"START.json"
FREEZE = OUT/"FREEZE.json"
runtime = previous.runtime
ENV = {k:v.replace("poolstream660_1690", "floorbound660_1701") for k,v in previous.ENV.items()}
os.environ.update(ENV)
runtime.WORK, runtime.OUT, runtime.START, runtime.ENV = WORK, OUT, START, ENV
checkpoint, checked, pin, committed = (runtime.checkpoint, runtime.checked, runtime.pin, runtime.committed)


def begin(stage, cap=None):
    stop = runtime.begin(stage, cap)
    if shutil.disk_usage(WORK).free < 6*GIB:
        checkpoint(stage, "DISK_FLOOR")
        raise OSError("Free disk below 6 GiB")
    return stop


@dataclass(frozen=True)
class WorkerRoot:
    def __fspath__(self):
        return str(ROOT)

    def __truediv__(self, path):
        assert path == "scripts/sl1685_worker.py"
        return ROOT/"scripts/fb1701_worker.py"


class PerChildUsage:
    """Adjust the inherited watcher threshold only on the measured RSS side."""

    limit = 5 * GIB

    def __gt__(self, free):
        return free < 6 * GIB

    def __le__(self, rss):
        return rss >= self.limit


_worker = runtime.Workers.run


class Workers(runtime.Workers):
    def __init__(self):
        self.slots = asyncio.Semaphore(1)

    run = FunctionType(_worker.__code__, _worker.__globals__ |
                       {"ROOT": WorkerRoot(), "LIMIT": PerChildUsage()},
                       _worker.__name__, _worker.__defaults__, _worker.__closure__)
    run.__kwdefaults__ = _worker.__kwdefaults__
