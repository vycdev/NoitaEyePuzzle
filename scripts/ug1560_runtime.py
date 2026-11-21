"""Measure owned single-threaded workers and checkpoint the untied gate."""
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import ctypes
import os
import select
import shutil
import subprocess
import sys
import time

WORK = Path("generated/ug1560")
OUT = Path("results/untiedgate330_1560_20261121")
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
WORKER = Path("scripts/ug1560_worker.py")
LANES = {i: Path(f"/Users/vycdev/code/NoitaEyePuzzle-lane{i}") for i in (2, 3)}
CAP, HARD, PREFLIGHT, RESERVE = 1200, 12600, 1800, 240
GIB = 1 << 30


def configure():
    for k in ("TMPDIR", "TEMP", "TMP"):
        os.environ[k] = str((WORK / "tmp").resolve())
    for k in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
        os.environ[k] = str((WORK / "cache").resolve())
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
              "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS", "RAYON_NUM_THREADS", "UV_THREADPOOL_SIZE"):
        os.environ[k] = "1"
    os.environ.update(PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0")
    sys.dont_write_bytecode = True
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


configure()
from cn1420_run import resident
from sc1409_replay_io import pin, read, verify, write


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


def start():
    return read(OUT / "START.json")["awake_clock"]


def checkpoint(tag, **fields):
    elapsed = awake() - start()
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_seconds=round(HARD-elapsed, 3), free_bytes=shutil.disk_usage(WORK).free,
               **fields)
    write(OUT / f"{tag}.json", row)
    print(tag, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


@dataclass(frozen=True)
class Job:
    label: str
    cap: int
    argv: tuple
    snapshot: Path | None = None

    def command(self, launched):
        args = [str(arg) for arg in self.argv]
        if self.snapshot:
            args[-3:-1] = [str(launched + self.cap - .8), str(launched)]
        return args


def worker(label, cap, *args, snapshot=None):
    return Job(label, cap, (PYTHON, "-B", WORKER, *args), snapshot)


class Child:
    def __init__(self, job, deadline):
        free = shutil.disk_usage(WORK).free
        self.launched = awake()
        date = utc()
        if free < 6 * GIB or self.launched + job.cap > deadline:
            raise RuntimeError(f"{job.label}: free bytes {free}, time remaining {deadline-self.launched:.1f}s")
        self.job = job
        self.log = WORK / "outputs" / f"{job.label}.log"
        args = job.command(self.launched)
        self.initial = dict(launched_utc=date, budget_seconds=job.cap, free_bytes_before=free, command=args)
        self.wall_start = time.monotonic()
        self.peak = 0
        with self.log.open("w") as stream:
            self.proc = subprocess.Popen(args, stdout=stream, stderr=subprocess.STDOUT)

    def poll(self):
        self.peak = max(self.peak, resident(self.proc.pid))
        waited, status, usage = os.wait4(self.proc.pid, os.WNOHANG)
        watched = None
        if not waited and (self.peak >= 4 * GIB or awake() - self.launched >= self.job.cap):
            watched = "memory" if self.peak >= 4 * GIB else "time"
            self.proc.kill()
            waited, status, usage = os.wait4(self.proc.pid, 0)
        if not waited:
            return None
        self.proc.returncode = os.waitstatus_to_exitcode(status)
        peak = max(self.peak, usage.ru_maxrss)
        conflicts = None
        if self.job.snapshot and self.job.snapshot.is_file():
            conflicts = read(self.job.snapshot)["sat"]["conflicts"]
        row = dict(self.initial, wall_seconds=round(time.monotonic()-self.wall_start, 6),
                   awake_seconds=round(awake()-self.launched, 6), cpu_seconds=usage.ru_utime+usage.ru_stime,
                   solver_conflicts=conflicts, reaped=True, watchdog="memory" if peak >= 4 * GIB else watched,
                   peak_rss_bytes=peak, returncode=self.proc.returncode, log=pin(self.log))
        write(WORK / "outputs" / f"{self.job.label}.timing.json", row)
        return row

    def close(self):
        if self.proc.returncode is None:
            self.proc.kill()
            self.proc.wait()


def batch(jobs, deadline=None):
    assert 1 <= len(jobs) <= 2
    deadline = start() + HARD - RESERVE if deadline is None else deadline
    active, rows = {}, {}
    with closing(select.kqueue()) as queue:
        try:
            for job in jobs:
                child = Child(job, deadline)
                active[job.label] = child
                queue.control([select.kevent(child.proc.pid, filter=select.KQ_FILTER_PROC,
                                             flags=select.KQ_EV_ADD | select.KQ_EV_ONESHOT,
                                             fflags=select.KQ_NOTE_EXIT)], 0)
            while active:
                for label, child in list(active.items()):
                    row = child.poll()
                    if row is not None:
                        rows[label] = row
                        del active[label]
                if active:
                    queue.control(None, 2, .25)
        finally:
            for child in active.values():
                child.close()
    return rows


def checked(jobs, deadline=None):
    rows = batch(jobs, deadline)
    for label, row in rows.items():
        if row["returncode"] != 0 or row["watchdog"]:
            log = Path(row["log"]["path"]).read_text()[-2400:]
            raise RuntimeError(f"{label}: {row['watchdog'] or row['returncode']}\n{log}")
    return rows
