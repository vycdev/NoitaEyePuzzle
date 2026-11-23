"""Use the run-local workspace and separate worker disk and memory thresholds."""

from dataclasses import dataclass
import os
from types import FunctionType

import ps1690_runtime as previous
from fm1577_common import GIB, ROOT

WORK = ROOT/"generated/topkpair660_1693"
OUT = ROOT/"results/topkpair660_1693_20261123"
START = OUT/"START.json"
FREEZE = OUT/"FREEZE.json"
runtime = previous.runtime
ENV = {k:v.replace("poolstream660_1690", "topkpair660_1693") for k,v in previous.ENV.items()}
os.environ.update(ENV)
runtime.WORK, runtime.OUT, runtime.START, runtime.ENV = WORK, OUT, START, ENV
begin, checkpoint, checked, pin, committed = (runtime.begin, runtime.checkpoint,
                                              runtime.checked, runtime.pin, runtime.committed)


@dataclass(frozen=True)
class WorkerRoot:
    def __fspath__(self):
        return str(ROOT)

    def __truediv__(self, path):
        assert path == "scripts/sl1685_worker.py"
        return ROOT/"scripts/tk1693_worker.py"


class PerChildUsage:
    """Adjust the inherited watcher threshold only on the measured RSS side."""

    limit = 5 * GIB

    def __gt__(self, free):
        return free < 6 * GIB

    def __le__(self, rss):
        return rss >= self.limit


_worker = runtime.Workers.run


class Workers(runtime.Workers):
    run = FunctionType(_worker.__code__, _worker.__globals__ |
                       {"ROOT": WorkerRoot(), "LIMIT": PerChildUsage()},
                       _worker.__name__, _worker.__defaults__, _worker.__closure__)
    run.__kwdefaults__ = _worker.__kwdefaults__
