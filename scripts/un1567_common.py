"""Local timing, paths and supervision for the untied Noita puzzle gate."""
import ctypes
import os
from pathlib import Path
import shutil

from bg1565_runtime import Child, PYTHON, ROOT, awake, local_pin, utc, verify_local, write
from sc1409_replay_io import read

NAME = "untiedgate360_1567_20261121"
OUT = ROOT / "results" / NAME
BULK = OUT / "generated"
WORK = ROOT / "generated/un1567"
PLAN = OUT / "PLAN.md"
START = OUT / "START.json"
PRACTICE = WORK / "PRACTICE.json"
GIB = 1 << 30


def setup():
    for folder in ("tmp", "cache"):
        (WORK / folder).mkdir(parents=True, exist_ok=True)
    for key in ("TMPDIR", "TMP", "TEMP"):
        os.environ[key] = str(WORK / "tmp")
    for key in ("PYTHONPYCACHEPREFIX", "XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH"):
        os.environ[key] = str(WORK / "cache")
    for prefix in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{prefix}_NUM_THREADS"] = "1"
    os.environ.update(VECLIB_MAXIMUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1",
                      PYTHONHASHSEED="0", UV_THREADPOOL_SIZE="1")
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def free_disk():
    free = shutil.disk_usage(ROOT).free
    if free < 6 * GIB:
        raise RuntimeError(f"Free disk below 6 GiB: {free} bytes")
    return free


def remaining():
    start = read(START)
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(read(START)["hard_awake_seconds"] - left, 3),
               remaining_seconds=round(left, 3), free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def begin(name, reserve=60):
    checkpoint(f"{name}_START", status="RUNNING")
    if remaining() < reserve:
        raise TimeoutError(f"{name} needs {reserve} awake seconds")
    free_disk()
