"""Awake clock and compact receipts for the practice-deck audit."""

from datetime import datetime, timezone
from functools import cache
from hashlib import sha256
import json
import os
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/panelfit_1835_20261126"
WORK = ROOT / "generated/panelfit_1835"

# Set before any numerical imports.
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"


def read(path):
    return json.loads((ROOT / path).read_text())


def receipt(name):
    return read(OUT / f"{name}.json")


def pin(path):
    path = ROOT / path
    payload = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(payload),
                sha256=sha256(payload).hexdigest())


@cache
def start():
    return receipt("START")


def elapsed():
    return clock_gettime(CLOCK_UPTIME_RAW) - start()["start_awake"]


def check(stage):
    age = elapsed()
    if age >= receipt(f"STAGE{stage}_START")["deadline_awake_seconds"]:
        raise TimeoutError(f"Stage {stage} reached its awake deadline at {age:.3f}s")
    return age


def write(name, **fields):
    child = getrusage(RUSAGE_CHILDREN)
    row = dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
               awake_seconds=round(elapsed(), 3),
               cpu_seconds=round(process_time() + child.ru_utime + child.ru_stime, 6), **fields)
    with (OUT / f"{name}.json").open("x", encoding="utf-8") as stream:
        json.dump(row, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def begin(stage):
    offset = 0 if stage == 0 else elapsed()
    deadline = min(offset + start()["stage_caps_seconds"][stage],
                   start()["hard_awake_seconds"] - 120)
    free = disk_usage(ROOT).free
    if elapsed() >= deadline or free < 2 * (1 << 30):
        raise RuntimeError(f"Stage {stage} lacks awake time or disk space")
    write(f"STAGE{stage}_START", status="RUNNING", deadline_awake_seconds=deadline, free_bytes=free)
    return lambda: check(stage)


def git(*args):
    return subprocess.check_output(
        ["git", "-c", "pack.threads=1", "-c", "fetch.parallel=1", *args],
        cwd=ROOT, text=True, timeout=45).strip()
