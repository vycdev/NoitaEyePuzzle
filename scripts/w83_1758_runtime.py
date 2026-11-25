"""Awake checkpoints and pre-exec limits for the width practice panel."""
from contextlib import contextmanager
import ctypes
import os
import resource
import signal
import subprocess
import sys
import time

from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, pin, read, task_info, utc, write

WORK = ROOT / "generated/width83_1758"
OUT = ROOT / "results/width83_1758_20261125"
ASSETS = WORK / "assets"
LIMIT = 5 * GIB
RESERVE = 240


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def setup():
    for path in (ASSETS, *(WORK / x for x in ("inputs", "evaluator", "solve", "tmp", "sources", "logs"))):
        path.mkdir(parents=True, exist_ok=True)
    (WORK / "evaluator").chmod(0o700)
    environment(WORK / "tmp")
    sys.dont_write_bytecode = True


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               remaining_awake_seconds=round(remaining(), 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(name):
    if remaining() <= RESERVE:
        raise TimeoutError("The awake closeout reserve has been reached")
    return checkpoint(name + "_START", status="RUNNING", free_bytes=free_disk())


def check_limit(limit):
    library = ctypes.CDLL(str(ASSETS / "footprint.dylib"))
    cap = library.sh1723_footprint_limit
    cap.restype = ctypes.c_uint64
    assert cap() == limit
    assert signal.getitimer(signal.ITIMER_PROF)[0] > 0
    assert resource.getrlimit(resource.RLIMIT_CORE) == (0, 0)
    print(f"FOOTPRINT_ACTIVE {limit}", flush=True)


class Worker:
    def __init__(self, tag, args, cap, *, awake_cap=None, limit=LIMIT):
        self.disk = free_disk()
        if remaining() <= RESERVE:
            raise TimeoutError("The awake closeout reserve has been reached")
        self.began = awake()
        self.utc = utc()
        self.cap, self.awake_cap, self.limit = cap, awake_cap, limit
        self.peak, self.threads = 0, 0
        self.log = WORK / "logs" / f"{tag}.log"
        command = [ASSETS / "footprint", limit, cap, sys.executable, "-B",
                   ROOT / "scripts/w83_1758_worker.py", limit, *args]
        with self.log.open("x") as log:
            self.proc = subprocess.Popen(list(map(str, command)), stdout=log, stderr=subprocess.STDOUT)
        self.result = None

    def poll(self, *, stop=None):
        if self.result is not None:
            return self.result
        pid, status, usage = os.wait4(self.proc.pid, os.WNOHANG)
        if not pid:
            rss, _, threads = task_info(self.proc.pid)
            self.peak, self.threads = max(self.peak, rss), max(self.threads, threads)
            if remaining() <= RESERVE:
                stop = stop or "STAGE_TIME_LIMIT"
            if self.awake_cap is not None and awake() - self.began >= self.awake_cap:
                stop = stop or "AWAKE_CAP"
            if stop is None:
                return None
            self.proc.kill()
            _, status, usage = os.wait4(self.proc.pid, 0)
        code = self.proc.returncode = os.waitstatus_to_exitcode(status)
        log = self.log.read_text()
        confirmed = f"FOOTPRINT_ACTIVE {self.limit}\n" in log
        peak = max(self.peak, usage.ru_maxrss)
        if stop is None:
            if not confirmed:
                stop = "ERROR"
            elif code in {-signal.SIGPROF, -signal.SIGXCPU}:
                stop = "CPU_CAP"
            elif code == -signal.SIGKILL and (100 * peak >= 90 * self.limit or self.limit < LIMIT):
                stop = "FOOTPRINT_CAP"
            else:
                stop = "FINISHED" if code == 0 else "ERROR"
        self.result = dict(status=stop, returncode=code, cpu_seconds=usage.ru_utime + usage.ru_stime,
                           awake_seconds=awake() - self.began, start_utc=self.utc, end_utc=utc(),
                           cpu_cap=self.cap, awake_cap=self.awake_cap, peak_rss_bytes=peak,
                           peak_sampled_threads=self.threads, footprint_bytes=self.limit,
                           footprint_confirmed=confirmed, free_bytes_before=self.disk, log=pin(self.log))
        return self.result

    def wait(self):
        try:
            while self.poll() is None:
                time.sleep(.2)
            return self.result
        finally:
            if self.result is None:
                self.poll(stop="INTERRUPTED")


@contextmanager
def owned_workers():
    workers = {}
    try:
        yield workers
    finally:
        for worker in workers.values():
            worker.poll(stop="INTERRUPTED")
