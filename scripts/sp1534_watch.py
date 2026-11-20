"""Bound, sample, and reap this step's own single-threaded puzzle workers."""
import ctypes
from dataclasses import dataclass
from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

from sc1409_replay_io import pin, read, write
from sp1534_formula import GIB, OUT, WORK, awake

PYTHON = "/Users/vycdev/eyeloop/venv/bin/python"
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
RESERVE = 300


def utc():
    return datetime.now(timezone.utc).isoformat()


def checkpoint(name, **data):
    anchor = read(OUT / "START.json")
    elapsed = awake() - anchor["awake_clock"]
    result = dict(utc=utc(), awake_seconds=elapsed,
                  remaining_seconds=anchor["total_cap_seconds"] - elapsed,
                  free_bytes=shutil.disk_usage(WORK).free, **data)
    write(OUT / f"{name}.json", result)
    print(name, data.get("status", ""), round(elapsed, 2), flush=True)
    return result


def remaining():
    anchor = read(OUT / "START.json")
    return anchor["awake_clock"] + anchor["total_cap_seconds"] - awake()


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if size >= 16 else 0


def environment():
    env = dict(os.environ)
    for variable in ("TMPDIR", "TEMP", "TMP"):
        env[variable] = str((WORK / "tmp").resolve())
    env["XDG_CACHE_HOME"] = str((WORK / "cache").resolve())
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                     "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        env[variable] = "1"
    return env


@dataclass(frozen=True)
class Job:
    name: str
    cap: int
    script: str
    args: tuple
    solve: bool = False


class Child:
    def __init__(self, job, deadline):
        self.job = job
        self.began, self.wall, self.utc = awake(), time.time(), utc()
        self.free = shutil.disk_usage(WORK).free
        assert self.free >= 6 * GIB, f"{job.name}: free disk below 6 GiB"
        assert self.began + job.cap <= deadline, f"{job.name}: insufficient stage time"
        self.peak = 0
        self.watchdog = None
        self.log = WORK / "tmp" / f"{job.name}.log"
        argv = [PYTHON, "-B", f"scripts/{job.script}", *job.args]
        if job.solve:
            argv.extend((job.name, str(self.began), str(self.began + job.cap)))
        with self.log.open("x") as output:
            self.proc = subprocess.Popen(argv, env=environment(), stdin=subprocess.DEVNULL,
                                         stdout=output, stderr=subprocess.STDOUT)

    def check(self):
        self.peak = max(self.peak, resident(self.proc.pid))
        if self.proc.poll() is None:
            if self.peak >= 4 * GIB:
                self.watchdog = "memory"
            elif awake() >= self.began + self.job.cap or time.time() >= self.wall + self.job.cap:
                self.watchdog = "time"
            else:
                return None
            self.proc.kill()
        code = self.proc.wait()
        return dict(budget_seconds=self.job.cap, spawned_utc=self.utc, free_bytes=self.free,
                    awake_seconds=awake() - self.began, wall_seconds=time.time() - self.wall,
                    peak_sampled_rss_bytes=self.peak, watchdog=self.watchdog,
                    returncode=code, reaped=True, log=pin(self.log))


def run_jobs(jobs, callback, *, deadline=None):
    if deadline is None:
        deadline = awake() + remaining() - RESERVE
    pending = iter(jobs)
    active = []
    no_more = False
    result = {}

    def interrupt(signum, _):
        raise KeyboardInterrupt(f"Controller signal {signum}")

    previous = {sig: signal.signal(sig, interrupt)
                for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)}
    try:
        while active or not no_more:
            while len(active) < 2 and not no_more:
                job = next(pending, None)
                if job is None:
                    no_more = True
                elif (WORK / f"{job.name}.timing.json").exists():
                    old = read(WORK / f"{job.name}.timing.json")
                    result[job.name] = callback(job, old)
                else:
                    active.append(Child(job, deadline))
            for child in active[:]:
                timing = child.check()
                if timing is None:
                    continue
                active.remove(child)
                job = child.job
                write(WORK / f"{job.name}.timing.json", timing)
                print(job.name, timing["returncode"], timing["watchdog"],
                      round(timing["awake_seconds"], 2), flush=True)
                result[job.name] = callback(job, timing)
            if active and len(active) >= (1 if no_more else 2):
                time.sleep(0.5)
    finally:
        for child in active:
            if child.proc.poll() is None:
                child.proc.kill()
            child.proc.wait()
        for sig, handler in previous.items():
            signal.signal(sig, handler)
    return result
