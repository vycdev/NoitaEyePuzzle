"""Run at most two owned, timed synthetic puzzle workers under a memory watchdog."""
from collections.abc import Callable
import ctypes
from dataclasses import dataclass
from functools import cache
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import time

from cn1420_run import resident
from lb1394_common import awake, utc
from sc1409_replay_io import pin, read, write

WORK = Path("generated/kn25_1493")
OUT = Path("results/known25_1493_20261120")
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
GIB = 1 << 30
RESERVE = 180


@cache
def started():
    # START uses the same macOS awake clock as the watchdog.
    return read(OUT / "START.json")["awake_clock"]


def remaining():
    return started() + 14400 - awake()


def checkpoint(name, **fields):
    receipt = dict(utc=utc(), awake_seconds=awake() - started(), remaining_seconds=remaining(),
                   free_bytes=shutil.disk_usage(WORK).free, **fields)
    temporary = WORK / "tmp" / f"{name}.json"
    write(temporary, receipt)
    temporary.replace(OUT / f"{name}.json")
    print(name, fields.get("status", ""), f'{receipt["awake_seconds"]:.1f}s', flush=True)
    return receipt


def setup():
    # Keep all temporary and cache writes scoped to this step.
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for directory in ("outputs", "inputs", "answers", "tmp", "cache"):
        (WORK / directory).mkdir(exist_ok=True)
    for variable in ("TMPDIR", "TEMP", "TMP"):
        os.environ[variable] = str((WORK / "tmp").resolve())
    os.environ["PYTHONPYCACHEPREFIX"] = str((WORK / "cache").resolve())
    os.environ["XDG_CACHE_HOME"] = str((WORK / "cache").resolve())
    os.environ["CLANG_MODULE_CACHE_PATH"] = str((WORK / "cache" / "clang").resolve())
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                     "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
                     "RAYON_NUM_THREADS", "UV_THREADPOOL_SIZE"):
        os.environ[variable] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)

    def interrupt(signum, frame):
        raise KeyboardInterrupt(f"Watchdog received signal {signum}")

    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, interrupt)


@dataclass
class Job:
    name: str
    cap: float
    command: Callable
    observe_lazy: bool = False
    deadline: float | None = None
    cwd: Path | None = None


def terminate(process):
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


class Child:
    def __init__(self, job):
        self.job = job
        self.began = awake()
        self.free = shutil.disk_usage(WORK).free
        self.launched = utc()
        if (self.free < 6 * GIB or remaining() < job.cap + RESERVE
                or (job.deadline is not None and self.began + job.cap > job.deadline)):
            write(WORK / "outputs" / f"{job.name}.timing.json",
                  dict(status="NOT_LAUNCHED", free_bytes_before=self.free,
                       remaining_seconds=remaining(), utc=self.launched, budget_seconds=job.cap))
            raise RuntimeError(f"{job.name}: minimum disk or awake time unavailable")
        self.command = list(map(str, job.command(self.began)))
        self.log = WORK / "outputs" / f"{job.name}.log"
        self.peak = 0
        self.samples = []
        self.next_sample = 0
        self.first_model_upper = None
        self.snapshot_inode = None
        self.snapshot = WORK / "outputs" / f"{job.name}.json"
        with self.log.open("w") as stream:
            self.proc = subprocess.Popen(self.command, stdout=stream, stderr=subprocess.STDOUT,
                                         process_group=0, cwd=job.cwd)

    def observe(self):
        # The archived lazy engine has no first-model timestamp. Read its
        # atomic snapshots without changing the search or opening any witness.
        if not self.job.observe_lazy or self.first_model_upper is not None:
            return
        try:
            inode = self.snapshot.stat().st_ino
        except FileNotFoundError:
            return
        if inode == self.snapshot_inode:
            return
        self.snapshot_inode = inode
        with self.snapshot.open("rb") as stream:
            header = stream.read(1 << 18)
        match = re.search(rb'"complete_sat_models": (\d+)', header)
        if match and int(match[1]):
            elapsed = re.search(rb'"elapsed": ([0-9.e+-]+)', header)
            startup = re.search(rb'"solver_startup_seconds": ([0-9.e+-]+)', header)
            self.first_model_upper = float(elapsed[1]) + float(startup[1])

    def poll(self):
        rss = resident(self.proc.pid)
        self.peak = max(self.peak, rss)
        waited, status, metrics = os.wait4(self.proc.pid, os.WNOHANG)
        elapsed = awake() - self.began
        watchdog = None
        if not waited and (self.peak >= 4 * GIB or elapsed >= self.job.cap):
            watchdog = "memory" if self.peak >= 4 * GIB else "time"
            terminate(self.proc)
            waited, status, metrics = os.wait4(self.proc.pid, 0)
        if waited:
            self.proc.returncode = os.waitstatus_to_exitcode(status)
            self.peak = max(self.peak, metrics.ru_maxrss)
            if self.peak >= 4 * GIB:
                watchdog = "memory"
        if elapsed >= self.next_sample or waited:
            self.observe()
            if rss:
                self.samples.append([round(elapsed, 3), rss, self.peak])
            self.next_sample = elapsed + 1
        if not waited:
            return None
        result = dict(command=self.command, launched_utc=self.launched, free_bytes_before=self.free,
                      budget_seconds=self.job.cap, awake_seconds=elapsed,
                      watchdog=watchdog, peak_rss_bytes=self.peak, returncode=self.proc.returncode,
                      reaped=True, first_lazy_model_upper_seconds=self.first_model_upper,
                      cpu_seconds=metrics.ru_utime + metrics.ru_stime, rss_trace=pin(self.trace()), log=pin(self.log))
        write(WORK / "outputs" / f"{self.job.name}.timing.json", result)
        if self.proc.returncode != 0 and watchdog is None:
            raise RuntimeError(f"{self.job.name} exited {self.proc.returncode}, see {self.log}")
        return result

    def trace(self):
        path = WORK / "outputs" / f"{self.job.name}.rss.json"
        write(path, self.samples)
        return path

    def stop(self):
        if self.proc.returncode is None:
            terminate(self.proc)
            self.proc.wait()


def supervise(**lanes):
    """Each lane yields its next solver command once its previous child is reaped."""
    if not 1 <= len(lanes) <= 2:
        raise ValueError("Expected one or two single-worker lanes")
    active, results = {}, {}

    def advance(tag, result):
        try:
            job = lanes[tag].send(result)
        except StopIteration as done:
            results[tag] = done.value
        else:
            active[tag] = Child(job)

    try:
        for tag in lanes:
            advance(tag, None)
        while active:
            for tag, child in list(active.items()):
                result = child.poll()
                if result is not None:
                    del active[tag]
                    advance(tag, result)
            if active:
                time.sleep(.15)
    finally:
        for child in active.values():
            child.stop()
    return results
