"""Run one owned, bounded solver child at a time on macOS."""
import ctypes
from datetime import datetime, timezone
from functools import cache
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

from sc1409_replay_io import pin, read, write

WORK = Path("generated/st1500")
OUT = Path("results/seedtail_1500_20261120")
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GIB = 1 << 30
CAP = 300
TEXT_LIMIT = 400
MINIMUM = 1007
RESERVE = 180
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
LABELS = ("M1", "M2", "M3", "M4", "C1", "C2")
THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
               "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
               "RAYON_NUM_THREADS", "UV_THREADPOOL_SIZE")


def setup():
    for name in ("tmp", "cache", "outputs", "inputs", "evaluator"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ("TMPDIR", "TMP", "TEMP"):
        os.environ[name] = str((WORK / "tmp").resolve())
    for name in ("PYTHONPYCACHEPREFIX", "XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH"):
        os.environ[name] = str((WORK / "cache").resolve())
    for name in THREAD_VARS:
        os.environ[name] = "1"
    os.environ["PYTHONHASHSEED"] = "0"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)

    def interrupt(signum, frame):
        raise KeyboardInterrupt(f"Owned worker interrupted with signal {signum}")

    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, interrupt)


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


@cache
def start():
    return read(OUT / "START.json")


def clock():
    elapsed = awake() - start()["awake_start_seconds"]
    return dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(elapsed, 3),
                remaining_seconds=round(start()["awake_cap_seconds"] - elapsed, 3),
                free_bytes=shutil.disk_usage(WORK).free)


def checkpoint(name, **fields):
    row = clock() | fields
    write(OUT / f"{name}.json", row)
    print(f"{name} {fields.get('status', '')} at {row['awake_seconds']:.1f} awake seconds",
          flush=True)
    return row


def verify(item, base=Path(".")):
    path = base / item["path"]
    actual = pin(path)
    assert all(actual[key] == item[key] for key in ("bytes", "sha256")), path
    return path


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if size >= 16 else 0


def child(name, budget, command):
    """Measure, watch and reap exactly the PID started for this call."""
    state = clock()
    if state["free_bytes"] < 6 * GIB or state["remaining_seconds"] < budget + RESERVE:
        raise RuntimeError(f"{name} launch blocked by disk/time: {state}")
    begin = awake()
    argv = list(map(str, command(begin)))
    log = WORK / "outputs" / f"{name}.log"
    with log.open("w") as stream:
        process = subprocess.Popen(argv, stdout=stream, stderr=subprocess.STDOUT)
    peak = 0
    watchdog = None
    try:
        while True:
            peak = max(peak, resident(process.pid))
            pid, status, usage = os.wait4(process.pid, os.WNOHANG)
            if pid:
                process.returncode = os.waitstatus_to_exitcode(status)
                break
            if peak >= 4 * GIB or awake() - begin >= budget:
                watchdog = "memory" if peak >= 4 * GIB else "time"
                process.kill()
                _, status, usage = os.wait4(process.pid, 0)
                process.returncode = os.waitstatus_to_exitcode(status)
                break
            time.sleep(.2)
    finally:
        if process.returncode is None:
            process.kill()
            process.wait()
    peak = max(peak, usage.ru_maxrss)
    if peak >= 4 * GIB:
        watchdog = "memory"
    result = dict(command=argv, launched_utc=state["utc"], free_bytes_before=state["free_bytes"],
                  budget_seconds=budget, awake_seconds=round(awake() - begin, 3),
                  peak_rss_bytes=peak, cpu_seconds=usage.ru_utime + usage.ru_stime,
                  watchdog=watchdog, returncode=process.returncode, reaped=True, log=pin(log))
    write(WORK / "outputs" / f"{name}.timing.json", result)
    return result


def publish(message, paths):
    """Commit only the supplied paths, then synchronize with the side lanes."""
    paths = list(map(str, paths))
    subprocess.run(["git", "add", "--", *paths], check=True)
    subprocess.run([PYTHON, "-B", "scripts/check_artifact_budget.py"], check=True)
    subprocess.run(["git", "commit", "-m", message, "--", *paths], check=True)
    for _ in range(8):
        push = subprocess.run(["git", "push", "origin", "main"], text=True,
                              capture_output=True, timeout=90)
        print(push.stdout + push.stderr, end="", flush=True)
        if push.returncode == 0:
            return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        if not any(word in push.stderr for word in ("rejected", "fetch first", "non-fast-forward")):
            raise RuntimeError("git push failed with the error shown above")
        subprocess.run(["git", "pull", "--rebase", "origin", "main"], check=True, timeout=90)
    raise RuntimeError("git push raced with other lanes eight times")
