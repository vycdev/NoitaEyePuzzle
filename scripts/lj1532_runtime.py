"""Task-local paths, checkpoints and single-threaded solver environment."""
import ctypes
import os
from pathlib import Path
import shutil
import signal

from lb1394_common import awake, utc, write
from sc1409_replay_io import read
from sc1527_runtime import GIB, PYTHON

WORK = Path("generated/lj1532")
OUT = Path("results/long31_1532_20261120")
BULK = OUT / "generated"
START = OUT / "START.json"
HARD_SECONDS = 9000


def setup(work=WORK):
    for folder in ("outputs", "tmp", "cache"):
        (work / folder).mkdir(parents=True, exist_ok=True)
    for name in ("TMPDIR", "TMP", "TEMP"):
        os.environ[name] = str((work / "tmp").resolve())
    for name in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
        os.environ[name] = str((work / "cache").resolve())
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def checkpoint(name, **fields):
    elapsed = awake() - read(START)["awake_origin"]
    record = dict(utc=utc(), awake_seconds=elapsed, remaining_seconds=HARD_SECONDS - elapsed,
                  free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", record)
    print(f"{record['utc']} {name} at {elapsed:.1f} awake seconds", flush=True)
    return record


def handle_signals(defer=True):
    received = None

    def interrupt(signum, frame):
        nonlocal received
        received = signum
        if not defer:
            check_stop()

    def check_stop():
        if received is not None:
            raise KeyboardInterrupt(f"Stopped by signal {received}")

    for signum in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(signum, interrupt)
    return check_stop
