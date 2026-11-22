"""Awake clock, workspace, and owned child supervision for the puzzle job."""
import ctypes
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
NAME = "fulltextlong_1578_20261122"
OUT = ROOT / "results" / NAME
BULK = OUT / "generated"
STAGED = BULK / "inputs"
WORK = ROOT / "generated/ft1578"
SOURCE = ROOT / "generated/dt1568"
GIB = 1 << 30
DISK_FLOOR = 6 * GIB
RSS_LIMIT = 5 * GIB
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def read(path):
    try:
        return json.loads(Path(path).read_text())
    except FileNotFoundError:
        return None


def write(path, row):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w") as stream:
        json.dump(row, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    tmp.replace(path)


def pin(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        size = os.fstat(stream.fileno()).st_size
    recorded = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    return dict(path=str(recorded), bytes=size, sha256=digest)


def verify(spec, path=None):
    actual = pin(ROOT / spec["path"] if path is None else path)
    if any(actual[k] != spec[k] for k in ("bytes", "sha256")):
        raise ValueError(f"Pin mismatch for {actual['path']}")
    return actual


def environment(directory):
    directory.mkdir(parents=True, exist_ok=True)
    os.chdir(ROOT)
    os.environ.update({k: str(directory) for k in ("TMPDIR", "TEMP", "TMP")})
    os.environ.update(PYTHONPYCACHEPREFIX=str(directory), XDG_CACHE_HOME=str(directory),
                      CLANG_MODULE_CACHE_PATH=str(directory), PYTHONDONTWRITEBYTECODE="1",
                      VECLIB_MAXIMUM_THREADS="1", UV_THREADPOOL_SIZE="1", PYTHONHASHSEED="0")
    for library in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{library}_NUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def free_disk():
    free = shutil.disk_usage(ROOT).free
    if free < DISK_FLOOR:
        raise OSError(f"Only {free} free bytes, below 6 GiB launch floor")
    return free


def task_info(pid):
    info = (ctypes.c_uint64 * 12)()
    if LIBPROC.proc_pidinfo(pid, 4, 0, ctypes.byref(info), ctypes.sizeof(info)) < 88:
        return 0, None, 0
    threads = ctypes.cast(info, ctypes.POINTER(ctypes.c_int32))[21]
    return info[1], (info[2] + info[3]) / 1e9, threads


class Child:
    """Track exactly one direct child. The controller samples and reaps it."""

    def __init__(self, entry, args, log, cap, lock_fd=None):
        self.free = free_disk()
        self.started = awake()
        self.launched_utc = utc()
        self.cap = cap
        self.command = [sys.executable, "-B", str(ROOT / "scripts" / entry),
                        *map(str, args(self.started) if callable(args) else args)]
        self.peak = self.rss = 0
        self.peak_threads = 0
        self.cpu = None
        self.result = None
        self.log = log
        with log.open("x") as stream:
            self.proc = subprocess.Popen(self.command, cwd=ROOT, stdout=stream,
                                         stderr=subprocess.STDOUT,
                                         pass_fds=() if lock_fd is None else (lock_fd,))

    @property
    def elapsed(self):
        return awake() - self.started

    def poll(self, stop=None):
        if self.result is not None:
            return self.result
        pid, status, usage = os.wait4(self.proc.pid, os.WNOHANG)
        if not pid:
            self.rss, self.cpu, threads = task_info(self.proc.pid)
            self.peak = max(self.peak, self.rss)
            self.peak_threads = max(self.peak_threads, threads)
            if self.peak >= RSS_LIMIT:
                stop = "memory"
            elif stop is None and self.elapsed >= self.cap:
                stop = "time"
            if stop is None:
                return None
            self.proc.kill()
            _, status, usage = os.wait4(self.proc.pid, 0)
        self.proc.returncode = os.waitstatus_to_exitcode(status)
        self.peak = max(self.peak, usage.ru_maxrss)
        if self.peak >= RSS_LIMIT:
            stop = "memory"
        self.result = dict(returncode=self.proc.returncode, watchdog=stop, reaped=True,
                           pid=self.proc.pid, launched_utc=self.launched_utc, finished_utc=utc(),
                           awake_seconds=round(self.elapsed, 6), cap_awake_seconds=self.cap,
                           cpu_seconds=usage.ru_utime + usage.ru_stime,
                           peak_rss_bytes=self.peak, peak_sampled_threads=self.peak_threads,
                           free_bytes_before=self.free)
        return self.result

    def wait(self):
        try:
            while self.poll() is None:
                time.sleep(.20)
            return self.result
        finally:
            if self.result is None:
                self.poll("interrupted")


def stage_begin(number, seconds):
    start = read(OUT / "START.json")
    began = awake()
    deadline = min(start["start_awake"] + start["hard_awake_seconds"], began + seconds)
    if began >= deadline:
        raise TimeoutError("The step's awake limit has expired")
    checkpoint(f"STAGE{number}_START", status="RUNNING", deadline_awake=deadline)
    free_disk()
    return deadline


def checkpoint(label, **row):
    start = read(OUT / "START.json")
    fields = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
                  free_disk_bytes=shutil.disk_usage(ROOT).free, **row)
    write(OUT / f"{label}.json", fields)
    print(label, row.get("status"), fields["awake_seconds"], flush=True)


def throw_interrupt(signum, _frame):
    raise InterruptedError(f"Received signal {signum}")


def interruptible():
    signal.signal(signal.SIGTERM, throw_interrupt)
