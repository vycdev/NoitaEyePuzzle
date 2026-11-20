"""Step 1518 paths and the existing two-worker Mac watchdog."""
from pathlib import Path
import os
import shutil
import time

import ro25b_runtime as runtime
from ro25b_runtime import GIB, Job, PYTHON, ROOT, awake, checked, pair_jobs, pin, read, supervise, write

WORK = ROOT / "generated/lr1518"
OUT = ROOT / "results/localrepair25b_1518_20261120"
TABLES = ROOT / "generated/ro25_1504/assets"
HARD = 12600


def setup():
    runtime.WORK = WORK
    runtime.OUT = OUT
    runtime.HARD = HARD
    runtime.RESERVE = 180
    os.environ["RO25B_HANDOFF_CLOCK"] = str(OUT / "START.json")
    runtime.setup()


def remaining():
    return read(OUT / "START.json")["deadline_awake"] - awake()


def checkpoint(name, **fields):
    left = remaining()
    row = dict(utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), awake_seconds=HARD-left,
               remaining_seconds=left, free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), f"{row['awake_seconds']:.2f}s", flush=True)
    return row
