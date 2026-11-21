"""Workspace and single-child limits for COMPACT83 on macOS."""
import ctypes
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

from cn1420_run import resident
from lb1394_common import awake, utc
from sc1409_replay_io import pin, read, write

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/ck1571"
OUT = ROOT / "results/compact83_1571_20261121"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GIB = 1 << 30
CEILING = 6 * GIB
CAP = 1800
CLOSEOUT = 180


def setup():
    os.chdir(ROOT)
    os.environ.update({name: str(WORK / "tmp") for name in ("TMPDIR", "TMP", "TEMP")})
    os.environ.update(PYTHONPYCACHEPREFIX=str(WORK / "cache"), XDG_CACHE_HOME=str(WORK / "cache"),
                      PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0",
                      VECLIB_MAXIMUM_THREADS="1", UV_THREADPOOL_SIZE="1")
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def budget():
    return read(OUT / "START.json")


def remaining():
    start = budget()
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def stamp(name, **data):
    path = OUT / f"{name}.json"
    assert not path.exists(), path
    row = dict(utc=utc(), awake_seconds=round(awake() - budget()["start_awake"], 3),
               remaining_seconds=round(remaining(), 3), free_bytes=shutil.disk_usage(WORK).free,
               **data)
    write(path, row)
    print(name, data.get("status", ""), row["awake_seconds"], flush=True)
    return row


def child(label, cap, command):
    free = shutil.disk_usage(WORK).free
    if free < CEILING:
        raise OSError(f"{label}: {free} bytes available, below the 6 GiB disk floor")
    if remaining() < cap + CLOSEOUT:
        raise TimeoutError(f"{label}: {remaining():.1f}s left for {cap}s plus closeout")
    log = WORK / "tmp" / f"{label}.log"
    started, launch_utc = awake(), utc()
    argv = list(map(str, command(started) if callable(command) else command))
    peak, why, status = 0, None, None
    with log.open("w") as stream:
        process = subprocess.Popen(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                pid, status_code, usage = os.wait4(process.pid, os.WNOHANG)
                if pid:
                    status = status_code
                    break
                peak = max(peak, resident(process.pid))
                if peak >= CEILING or awake() - started >= cap:
                    why = "memory" if peak >= CEILING else "time"
                    process.kill()
                    _, status, usage = os.wait4(process.pid, 0)
                    break
                time.sleep(.2)
        finally:
            if status is None:
                process.kill()
                process.wait()
            else:
                process.returncode = os.waitstatus_to_exitcode(status)
    peak = max(peak, usage.ru_maxrss)
    result = dict(command=argv, budget_seconds=cap, launched_utc=launch_utc, finished_utc=utc(),
                  awake_seconds=round(awake() - started, 6), cpu_seconds=usage.ru_utime + usage.ru_stime,
                  peak_rss_bytes=peak, returncode=process.returncode,
                  watchdog="memory" if peak >= CEILING else why, reaped=True,
                  free_bytes_before=free, log=pin(log.relative_to(ROOT)))
    write(WORK / "outputs" / f"{label}.timing.json", result)
    return result


def interrupt(signum, frame):
    raise InterruptedError(f"Received signal {signum}")


signal.signal(signal.SIGTERM, interrupt)
