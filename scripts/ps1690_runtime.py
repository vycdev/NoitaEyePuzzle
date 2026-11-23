"""Own the step-1690 workspace and reuse the preceding child watchdog."""

from dataclasses import dataclass
import os
from types import FunctionType

import pr1688_runtime as preceding
import sl1685_runtime as runtime
from fm1577_common import ROOT

WORK = ROOT / "generated/poolstream660_1690"
OUT = ROOT / "results/poolstream660_1690_20261123"
FREEZE = OUT / "FREEZE.json"
START = OUT / "START.json"
OLD_WORK = preceding.WORK
OLD_OUT = preceding.OUT
POOL_SECONDS = 900
ENV = {k: v.replace("poolrepair660_1688", "poolstream660_1690") for k, v in preceding.ENV.items()}
os.environ.update(ENV)
runtime.WORK, runtime.OUT, runtime.START, runtime.ENV = WORK, OUT, START, ENV
runtime.CAPS["pool"] = POOL_SECONDS
begin, checkpoint, checked, pin, committed = (
    runtime.begin, runtime.checkpoint, runtime.checked, runtime.pin, runtime.committed)


@dataclass(frozen=True)
class WorkerRoot:
    def __fspath__(self):
        return str(ROOT)

    def __truediv__(self, path):
        assert path == "scripts/sl1685_worker.py"
        return ROOT / "scripts/ps1690_worker.py"


_worker = runtime.Workers.run


class Workers(runtime.Workers):
    run = FunctionType(_worker.__code__, _worker.__globals__ | {"ROOT": WorkerRoot()},
                       _worker.__name__, _worker.__defaults__, _worker.__closure__)
    run.__kwdefaults__ = _worker.__kwdefaults__
