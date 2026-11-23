"""Run-local adapters around the 1685 awake-time and child watchdog."""

import os

from fm1577_common import ROOT
import sl1685_runtime as runtime

WORK = ROOT / "generated/poolrepair660_1688"
OUT = ROOT / "results/poolrepair660_1688_20261123"
OLD = ROOT / "generated/smoothladder29_1685"
PRIOR = ROOT / "results/smoothladder29_1685_20261123"
FREEZE = OUT / "FREEZE.json"
START = OUT / "START.json"
LIMIT = runtime.LIMIT
ENV = {k: v.replace("smoothladder29_1685", "poolrepair660_1688") for k, v in runtime.ENV.items()}
os.environ.update(ENV)

runtime.WORK, runtime.OUT, runtime.START, runtime.ENV = WORK, OUT, START, ENV
begin, checkpoint, checked, pin, committed = (
    runtime.begin, runtime.checkpoint, runtime.checked, runtime.pin, runtime.committed)


class CommandRoot:
    """Substitute just the search child entry point in the existing watchdog."""

    def __init__(self, path):
        self.path = path

    def __fspath__(self):
        return str(self.path)

    def __truediv__(self, relative):
        if relative == "scripts/sl1685_worker.py":
            relative = "scripts/pr1688_worker.py"
        return self.path / relative


# ROOT stays a normal path in the receipt helpers. Only Workers.run sees this adapter.
from types import FunctionType

_worker = runtime.Workers.run
WorkerGlobals = _worker.__globals__ | {"ROOT": CommandRoot(ROOT)}


class Workers(runtime.Workers):
    run = FunctionType(_worker.__code__, WorkerGlobals, _worker.__name__,
                       _worker.__defaults__, _worker.__closure__)
    run.__kwdefaults__ = _worker.__kwdefaults__
