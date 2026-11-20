"""Run at most two owned, timed synthetic puzzle workers under a memory watchdog."""
from collections.abc import Callable
import ctypes
from dataclasses import dataclass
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

WORK = Path("results/readersoff30_1492_20261120/generated")
OUT = Path("results/readersoff30_1492_20261120")
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
GIB = 1 << 30
RESERVE = 180


@cache
def started():
    # START uses the same macOS awake clock as the watchdog.
    return read(WORK / "start.json")["awake_ns"] / 1e9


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


def initialize_clock():
    """Initialize the awake clock for a reproduction with no existing timer."""
    path = WORK / "start.json"
    if path.is_file():
        return
    row = dict(utc=utc(), awake_ns=time.clock_gettime_ns(time.CLOCK_UPTIME_RAW),
               free_bytes_floor_at_start=shutil.disk_usage(WORK).free, awake_cap_seconds=14400, worker_slots=2,
               clock="CLOCK_UPTIME_RAW")
    write(path, row)
    if not (OUT / "START.json").is_file():
        write(OUT / "START.json", row)


@dataclass
class Job:
    name: str
    cap: float
    command: Callable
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
        if self.free < 6 * GIB or remaining() < job.cap + RESERVE:
            write(WORK / "outputs" / f"{job.name}.timing.json",
                  dict(status="NOT_LAUNCHED", free_bytes_before=self.free,
                       remaining_seconds=remaining(), utc=self.launched, budget_seconds=job.cap))
            raise RuntimeError(f"{job.name}: minimum disk or awake time unavailable")
        self.command = list(map(str, job.command(self.began)))
        self.log = WORK / "outputs" / f"{job.name}.log"
        self.peak = 0
        self.samples = []
        self.next_sample = 0
        with self.log.open("w") as stream:
            self.proc = subprocess.Popen(self.command, stdout=stream, stderr=subprocess.STDOUT,
                                         process_group=0, cwd=job.cwd, stdin=subprocess.DEVNULL)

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
            if rss:
                self.samples.append([round(elapsed, 3), rss, self.peak])
            self.next_sample = elapsed + 1
        if not waited:
            return None
        return self.record(elapsed, metrics, watchdog)

    def record(self, elapsed, metrics, watchdog):
        result = dict(command=self.command, launched_utc=self.launched, free_bytes_before=self.free,
                      budget_seconds=self.job.cap, awake_seconds=elapsed,
                      watchdog=watchdog, peak_rss_bytes=self.peak, returncode=self.proc.returncode,
                      reaped=True, cpu_seconds=metrics.ru_utime + metrics.ru_stime, rss_trace=pin(self.trace()), log=pin(self.log))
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
            _, status, metrics = os.wait4(self.proc.pid, 0)
            self.proc.returncode = os.waitstatus_to_exitcode(status)
            self.peak = max(self.peak, metrics.ru_maxrss)
            self.record(awake() - self.began, metrics, "supervisor_cleanup")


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
