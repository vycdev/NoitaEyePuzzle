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

WORK = Path("generated/pf1489")
OUT = Path("results/poolfix716_1489_20261120")
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
GIB = 1 << 30
RESERVE = 180


@cache
def started():
    # On macOS the first time.monotonic() sample uses the uptime clock.
    return read(WORK / "start.json")["awake_start"]


def remaining():
    return started() + 10800 - awake()


def checkpoint(name, **fields):
    receipt = dict(utc=utc(), awake_seconds=awake() - started(), remaining_seconds=remaining(),
                   free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", receipt)
    print(name, fields.get("status", ""), f'{receipt["awake_seconds"]:.1f}s', flush=True)
    return receipt


def setup():
    from time import clock_gettime_ns, CLOCK_UPTIME_RAW

    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    start = WORK / "start.json"
    if not start.exists():
        write(start, dict(utc=utc(), awake_clock="CLOCK_UPTIME_RAW",
                          awake_start=clock_gettime_ns(CLOCK_UPTIME_RAW) / 1e9,
                          free_bytes=shutil.disk_usage(WORK).free, cap_seconds=10800))
    if not (OUT / "START.json").exists():
        write(OUT / "START.json", read(start))
    for directory in ("outputs", "tmp", "cache"):
        (WORK / directory).mkdir(exist_ok=True)
    for variable in ("TMPDIR", "TEMP", "TMP"):
        os.environ[variable] = str((WORK / "tmp").resolve())
    os.environ["XDG_CACHE_HOME"] = str((WORK / "cache").resolve())
    os.environ["CLANG_MODULE_CACHE_PATH"] = str((WORK / "cache/clang").resolve())
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                     "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[variable] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)

    def interrupt(signum, frame):
        raise KeyboardInterrupt(f"Watchdog received signal {signum}")

    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, interrupt)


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
        write(WORK / "outputs" / f"{job.name}.launch.json",
              dict(utc=self.launched, free_bytes_before=self.free, budget_seconds=job.cap,
                   watchdog_bytes=4 * GIB, command=self.command,
                   working_directory=str(job.cwd) if job.cwd else str(Path.cwd())))
        self.log = WORK / "outputs" / f"{job.name}.log"
        self.peak = 0
        self.samples = []
        self.next_sample = 0
        with self.log.open("w") as stream:
            self.proc = subprocess.Popen(self.command, stdout=stream, stderr=subprocess.STDOUT,
                                         process_group=0, cwd=job.cwd)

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
        result = dict(command=self.command, launched_utc=self.launched, free_bytes_before=self.free,
                      budget_seconds=self.job.cap, awake_seconds=elapsed,
                      watchdog=watchdog, peak_rss_bytes=self.peak, returncode=self.proc.returncode,
                      reaped=True, working_directory=str(self.job.cwd) if self.job.cwd else str(Path.cwd()),
                      rss_trace=pin(self.trace()), log=pin(self.log))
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
            path = WORK / "outputs" / f"{self.job.name}.timing.json"
            write(path, dict(status="INTERRUPTED_BY_CONTROLLER", command=self.command,
                             launched_utc=self.launched, free_bytes_before=self.free,
                             budget_seconds=self.job.cap, awake_seconds=awake() - self.began,
                             watchdog=None, peak_rss_bytes=self.peak, returncode=self.proc.returncode,
                             reaped=True, working_directory=str(self.job.cwd) if self.job.cwd else str(Path.cwd()),
                      rss_trace=pin(self.trace()), log=pin(self.log)))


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


def solo(job):
    def lane():
        return (yield job)

    return supervise(single=lane())["single"]
