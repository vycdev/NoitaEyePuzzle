"""Use the Mac awake clock and supervise one repository-local child at a time."""

import ctypes
from functools import cache
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/dc1573"
OUT = ROOT / "results/decomp83_1573_20261121"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GIB = 1 << 30
HARD = 12600
CLOSEOUT = 150

GROUPS = {
    "opening24": (0, 1, 2),
    "opening20": (6, 7, 8),
    "remaining": (3, 4, 5),
}

def setup():
    os.chdir(ROOT)
    for key in ("TMPDIR", "TMP", "TEMP"):
        os.environ[key] = str(WORK / "tmp")
    for key in ("PYTHONPYCACHEPREFIX", "XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH"):
        os.environ[key] = str(WORK / "cache")
    for prefix in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{prefix}_NUM_THREADS"] = "1"
    os.environ.update(VECLIB_MAXIMUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1",
                      PYTHONHASHSEED="0", UV_THREADPOOL_SIZE="1")
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)

from cn1420_run import resident
from lb1394_common import awake, utc
from sc1409_replay_io import pin, read, write

@cache
def start():
    return read(OUT / "START.json")["start_awake"]

def remaining():
    return start() + HARD - awake()

def relpin(path):
    path = Path(path)
    return pin(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)

def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(awake() - start(), 3),
               remaining_seconds=round(remaining(), 3), free_bytes=shutil.disk_usage(WORK).free,
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row

def begin(stage):
    row = checkpoint(f"STAGE{stage}_START", status="RUNNING")
    assert row["free_bytes"] >= 6 * GIB
    if row["remaining_seconds"] <= CLOSEOUT:
        raise TimeoutError(f"Stage {stage} reached the closeout reserve")

def child(label, cap, command, *, deadline=None, tolerate_cap=False, proof_phase=None):
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError(f"{label}: {free} free bytes, below the 6 GiB launch floor")
    launched = awake()
    end = min(start() + HARD - CLOSEOUT, deadline or float("inf"), launched + cap)
    if end - launched < cap - 0.1 and not tolerate_cap:
        raise TimeoutError(f"{label}: {end - launched:.1f}s remain for a {cap}s child")
    if end - launched < 1:
        raise TimeoutError(f"{label}: no research time remains for launch")
    argv = [str(arg) for arg in (command(launched, end) if callable(command) else command)]
    log = WORK / "tmp" / f"{label}.log"
    began, status, watchdog, peak = utc(), None, None, 0
    active_end = min(end, launched + proof_phase[0]) if proof_phase else end
    marker = proof_phase[1] if proof_phase else None
    with log.open("w") as stream:
        proc = subprocess.Popen(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                pid, observed, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    status = observed
                    break
                peak = max(peak, resident(proc.pid))
                if marker is not None and marker.exists():
                    active_end = min(end, read(marker)["backbone_stop"])
                    marker = None
                if peak >= 4 * GIB or awake() >= active_end:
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
    row = dict(command=argv, budget_seconds=cap, effective_budget_seconds=end - launched,
               watchdog_deadline_seconds=active_end - launched,
               launched_utc=began, finished_utc=utc(), awake_seconds=round(awake() - launched, 6),
               cpu_seconds=usage.ru_utime + usage.ru_stime, peak_rss_bytes=peak,
               returncode=proc.returncode, watchdog=watchdog, free_bytes_before=free,
               reaped=True, log=relpin(log))
    write(WORK / "outputs" / f"{label}.timing.json", row)
    return row

def require_success(row):
    if row["returncode"] != 0 or row["watchdog"]:
        tail = (ROOT / row["log"]["path"]).read_text()[-3000:]
        raise RuntimeError(f"Child failed: {row}\n{tail}")

def install_signal_handler():
    def interrupt(signum, _frame):
        raise InterruptedError(f"Interrupted by signal {signum}")
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGINT, interrupt)
