"""Stage receipts and awake-time limits for the Noita return holdout."""

import os
import subprocess
from time import process_time

from ft1578_runtime import ROOT, awake, environment, free_disk, read, utc, write


OUT = ROOT / "results/returnhold_1951_20261127"
WORK = OUT / "generated"
HISTORY = ROOT / "results/returnties_1948_20261127"


def receipt(name):
    return OUT / f"rh1951_{name}.json"


def elapsed():
    return awake() - read(receipt("START"))["start_awake"]


def remaining():
    seconds = read(receipt("START"))["hard_awake_seconds"] - elapsed()
    if seconds <= 0:
        raise TimeoutError("Step 1951 reached its awake-time limit")
    return seconds


def checkpoint(name, status, **fields):
    row = dict(utc=utc(), awake_seconds=round(elapsed(), 3), status=status,
               process_cpu_seconds=round(process_time(), 3), **fields)
    write(receipt(name), row)
    print(name, status, row["awake_seconds"], flush=True)
    return row


def begin(name):
    remaining()
    return checkpoint(name + "_START", "RUNNING", free_bytes=free_disk())


def setup():
    environment(WORK)
    os.environ.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="pack.threads",
                      GIT_CONFIG_VALUE_0="1")


def git(*args):
    free_disk()
    return subprocess.check_output(["git", *map(str, args)], cwd=ROOT,
                                   timeout=min(remaining(), 120))
