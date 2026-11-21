"""Awake clock and single-child watchdog for the synthetic deck ladder."""
import ctypes
from functools import cache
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
WORK = ROOT / "generated/dt1568"
OUT = (Path(os.environ["DT1568_RECEIPTS"]).resolve() if "DT1568_RECEIPTS" in os.environ
       else ROOT / "results/decktext83_1568_20261121")
assert "DT1568_RECEIPTS" not in os.environ or OUT.is_relative_to(WORK)
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GIB = 1 << 30
CAP = 1800
CEILING = 3.5 * GIB
CLOSEOUT = 90
SIZES = (29, 37, 43, 57, 83)
STAGE0_BUDGET = 1500
STAGE1_BUDGET = 1200


def setup():
    os.chdir(ROOT)
    OUT.mkdir(parents=True, exist_ok=True)
    for folder in ("archive", "assets", "answers", "cache", "inputs", "outputs", "tmp"):
        (WORK / folder).mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    for key in ("TMPDIR", "TMP", "TEMP"):
        os.environ[key] = str(WORK / "tmp")
    for key in ("PYTHONPYCACHEPREFIX", "XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH"):
        os.environ[key] = str(WORK / "cache")
    for prefix in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{prefix}_NUM_THREADS"] = "1"
    os.environ.update(VECLIB_MAXIMUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1",
                      PYTHONHASHSEED="0", UV_THREADPOOL_SIZE="1")
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def initialize():
    path = OUT / "START.json"
    assert not path.exists(), f"Preserve the existing start receipt at {path}"
    write(path, dict(utc=utc(), start_awake=awake(), hard_awake_seconds=10800,
                     free_bytes=shutil.disk_usage(WORK).free, workers=1, threads_per_child=1,
                     rss_watchdog_bytes=4 * GIB, disk_floor_bytes=6 * GIB))


@cache
def start():
    return read(OUT / "START.json")["start_awake"]


def remaining():
    return start() + 10800 - awake()


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(awake() - start(), 3),
               remaining_seconds=round(remaining(), 3), free_bytes=shutil.disk_usage(WORK).free,
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def child(label, cap, command, *, cwd=ROOT, stage_deadline=None):
    launched = awake()
    end = start() + 10800 - CLOSEOUT
    if stage_deadline is not None:
        end = min(end, stage_deadline)
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError(f"{label}: {free} free bytes, below the 6 GiB launch floor")
    if launched + cap > end:
        raise TimeoutError(f"{label}: {end-launched:.1f}s available for a {cap}s child")
    log = WORK / "tmp" / f"{label}.log"
    argv = [str(arg) for arg in (command(launched) if callable(command) else command)]
    began = utc()
    status, watchdog, peak = None, None, 0
    with log.open("w") as stream:
        proc = subprocess.Popen(argv, cwd=cwd, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    break
                status = None
                peak = max(peak, resident(proc.pid))
                if peak >= 4 * GIB or awake() >= launched + cap:
                    watchdog = "memory" if peak >= 4 * GIB else "time"
                    proc.kill()
                    _, status, usage = os.wait4(proc.pid, 0)
                    break
                time.sleep(.2)
        finally:
            if status is None:
                proc.kill()
                proc.wait()
            else:
                proc.returncode = os.waitstatus_to_exitcode(status)
    peak = max(peak, usage.ru_maxrss)
    if peak >= 4 * GIB:
        watchdog = "memory"
    result = dict(command=argv, budget_seconds=cap, launched_utc=began, finished_utc=utc(),
                  awake_seconds=round(awake() - launched, 6),
                  cpu_seconds=usage.ru_utime + usage.ru_stime, peak_rss_bytes=peak,
                  returncode=proc.returncode, watchdog=watchdog, free_bytes_before=free,
                  reaped=True, log=pin(log.relative_to(ROOT)))
    write(WORK / "outputs" / f"{label}.timing.json", result)
    return result


def require_success(result):
    if result["returncode"] != 0 or result["watchdog"]:
        tail = Path(result["log"]["path"]).read_text()[-2500:]
        raise RuntimeError(f"Child failed: {result}\n{tail}")


def install_signal_handler():
    def interrupt(signum, frame):
        raise InterruptedError(f"Interrupted by signal {signum}")
    signal.signal(signal.SIGTERM, interrupt)
