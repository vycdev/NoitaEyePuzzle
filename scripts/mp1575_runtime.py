"""Awake deadlines and direct-child watchdog for MOVEPIN83."""

import ctypes
from datetime import UTC, datetime
from functools import cache
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

from sc1409_replay_io import pin, read, write

ROOT = Path(__file__).resolve().parents[1]
WORK = Path("generated/mp1575")
OUT = Path("results/movepin83_1575_20261121")
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GIB = 1 << 30
RSS_CAP = 5 * GIB
RESERVE = 120
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(UTC).isoformat()


def interrupt(signum, _frame):
    raise InterruptedError(f"Received signal {signum}")


def setup():
    os.chdir(ROOT)
    signal.signal(signal.SIGTERM, interrupt)
    for name in ("inputs", "answers", "assets", "tmp", "cache", "runs", "arms", "frozen"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    for name in ("TMPDIR", "TMP", "TEMP"):
        os.environ[name] = str((WORK / "tmp").resolve())
    for name in ("XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH", "PYTHONPYCACHEPREFIX"):
        os.environ[name] = str((WORK / "cache").resolve())
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    os.environ.update(PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1",
                      VECLIB_MAXIMUM_THREADS="1", UV_THREADPOOL_SIZE="1")
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


@cache
def clock():
    return read(OUT / "START.json")


def remaining():
    start = clock()
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(awake() - clock()["start_awake"], 3),
               remaining_seconds=round(remaining(), 3),
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if size >= 16 else 0


def child(label, budget, command):
    """Poll only the launched process, then reap it and collect its resource use."""
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError(f"{label}: {free} bytes free, below the launch floor")
    if remaining() < budget + RESERVE:
        raise TimeoutError(f"{label}: insufficient awake time for {budget}s")
    launched, began = awake(), utc()
    argv = list(map(str, command(launched) if callable(command) else command))
    log = WORK / "tmp" / f"{label}.log"
    status, peak, watchdog = None, 0, None
    print(f"LAUNCH {label} {budget}s", flush=True)
    with log.open("w") as stream:
        proc = subprocess.Popen(argv, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                pid, outcome, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    status = outcome
                    break
                peak = max(peak, resident(proc.pid))
                if peak >= RSS_CAP or awake() - launched >= budget:
                    watchdog = "memory" if peak >= RSS_CAP else "time"
                    proc.kill()
                    _, status, usage = os.wait4(proc.pid, 0)
                    break
                time.sleep(0.2)
        finally:
            if status is None:
                proc.kill()
                proc.wait()
            else:
                proc.returncode = os.waitstatus_to_exitcode(status)
    peak = max(peak, usage.ru_maxrss)
    result = dict(command=argv, launched_utc=began, finished_utc=utc(), budget_seconds=budget,
                  awake_seconds=round(awake() - launched, 6), cpu_seconds=usage.ru_utime + usage.ru_stime,
                  peak_rss_bytes=peak, free_bytes_before=free, returncode=proc.returncode,
                  watchdog="memory" if peak >= RSS_CAP else watchdog, reaped=True, log=pin(log))
    write(WORK / "runs" / f"{label}.timing.json", result)
    print(f"REAP {label} {result['awake_seconds']:.2f}s {result['watchdog'] or proc.returncode}", flush=True)
    return result


def require_success(result):
    if result["returncode"] != 0 or result["watchdog"]:
        raise RuntimeError(f"{result}\n{Path(result['log']['path']).read_text()[-3000:]}")
