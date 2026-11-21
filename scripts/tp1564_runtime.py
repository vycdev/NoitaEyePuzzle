"""Run the 1560 watchdog and worker conventions in this step's own workspace."""
from pathlib import Path
import resource

import ug1560_runtime as runtime

WORK = Path("generated/tp1564")
OUT = Path("results/tiepair330_1564_20261121")
ARCHIVE = Path("results/untiedgate330_1560_20261121")
OLD_WORK = Path("generated/ug1560")
runtime.WORK, runtime.OUT = WORK, OUT
runtime.WORKER = Path("scripts/tp1564_worker.py")
runtime.HARD, runtime.RESERVE = 14400, 300
runtime.configure()

import ug1560_worker as packet_worker

packet_worker.WORK = WORK.resolve()

from ug1560_runtime import (CAP, HARD, PREFLIGHT, PYTHON, RESERVE, Job, awake, batch,
                            checked, checkpoint, pin, read, start, utc, verify, worker, write)


def cpu_seconds():
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return usage.ru_utime + usage.ru_stime
