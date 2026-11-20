"""Time and supervise the Scale31 puzzle workers on the Mac."""
from dataclasses import dataclass
from collections.abc import Callable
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

WORK = Path("generated/sc1527")
OUT = Path("results/scale31_1527_20261120")
PYTHON = "/Users/vycdev/eyeloop/venv/bin/python"
GIB = 1 << 30
START = OUT / "START.json"


def setup(work=WORK):
    for folder in (work, work / "outputs", WORK / "tmp", WORK / "cache"):
        folder.mkdir(parents=True, exist_ok=True)
    for var in ("TMP", "TEMP", "TMPDIR"):
        os.environ[var] = str((WORK / "tmp").resolve())
    for var in ("PYTHONPYCACHEPREFIX", "XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH"):
        os.environ[var] = str((WORK / "cache").resolve())
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[var] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def origin():
    return read(START)["awake_origin"]


def checkpoint(name, **values):
    elapsed = awake() - origin()
    data = dict(utc=utc(), awake_seconds=elapsed, remaining_seconds=14400 - elapsed,
                free_bytes=shutil.disk_usage(WORK).free, **values)
    write(OUT / f"{name}.json", data)
    print(f"{data['utc']} {name} {data.get('status', '')} at {elapsed:.1f} seconds", flush=True)
    return data


@dataclass(frozen=True)
class Job:
    name: str
    cap: float
    command: Callable


class Child:
    """Own exactly one child PID, including its resource accounting and reaping."""

    def __init__(self, job, work, deadline):
        self.job, self.work = job, work
        self.began = awake()
        self.free = shutil.disk_usage(work).free
        self.launched = utc()
        self.command = list(map(str, job.command(self.began)))
        self.peak = 0
        self.log = work / "outputs" / f"{job.name}.log"
        self.path = work / "outputs" / f"{job.name}.timing.json"
        self.complete = None
        write(self.path, dict(status="CHECKED", launched_utc=self.launched,
                              free_bytes_before=self.free, budget_seconds=job.cap))
        if self.free < 6 * GIB or self.began + job.cap > deadline:
            write(self.path, dict(read(self.path), status="NOT_LAUNCHED"))
            raise RuntimeError(f"{job.name}: insufficient free disk or time")
        with self.log.open("w") as log:
            self.proc = subprocess.Popen(self.command, stdout=log, stderr=subprocess.STDOUT)

    def poll(self, stop=None):
        if self.complete is not None:
            return self.complete
        self.peak = max(self.peak, resident(self.proc.pid))
        waited, code, metrics = os.wait4(self.proc.pid, os.WNOHANG)
        watchdog = stop
        if not waited and (stop or self.peak >= 4 * GIB or awake() - self.began >= self.job.cap):
            watchdog = stop or ("memory" if self.peak >= 4 * GIB else "time")
            try:
                os.kill(self.proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            waited, code, metrics = os.wait4(self.proc.pid, 0)
        if not waited:
            return None
        self.proc.returncode = os.waitstatus_to_exitcode(code)
        self.peak = max(self.peak, metrics.ru_maxrss)
        if self.peak >= 4 * GIB:
            watchdog = "memory"
        self.complete = dict(status="REAPED", command=self.command,
                             launched_utc=self.launched, finished_utc=utc(),
                             free_bytes_before=self.free, budget_seconds=self.job.cap,
                             awake_seconds=awake() - self.began, watchdog=watchdog,
                             peak_rss_bytes=self.peak, returncode=self.proc.returncode, reaped=True,
                             cpu_seconds=metrics.ru_utime + metrics.ru_stime, log=pin(self.log))
        write(self.path, self.complete)
        return self.complete


def batch(jobs, deadline, workers=2, on_finish=None):
    pending = iter(jobs)
    active, finished = {}, {}
    try:
        while True:
            while len(active) < workers:
                job = next(pending, None)
                if job is None:
                    break
                active[job.name] = Child(job, WORK, deadline)
                print("Worker started", job.name, flush=True)
            if not active:
                break
            for name, child in list(active.items()):
                timing = child.poll()
                if timing:
                    finished[name] = timing
                    del active[name]
                    if on_finish:
                        on_finish(name, timing)
                    print("Worker reaped", name, timing["watchdog"], flush=True)
            if active:
                time.sleep(.25)
    finally:
        for child in active.values():
            child.poll("interrupted")
    return finished
