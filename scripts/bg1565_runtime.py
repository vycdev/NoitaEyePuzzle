"""Local timing, pins and child supervision for the blind-tied 360-letter puzzle gate."""
from datetime import datetime
import ctypes
import os
from pathlib import Path
import shutil
import signal
import subprocess

from lb1394_common import GIB, awake, utc, write
from sc1409_replay_io import pin, read, verify

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/bg1565"
SOLVER = WORK / "solver"
OUT = ROOT / "results/blindgate360_1565_20261121"
BULK = OUT / "generated"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
START = OUT / "START.json"
PREFIXES = (34, 36, 42, 35, 48, 43, 41, 41, 40)
PLANTS = ("en0", "en1", "fi0", "fi1")
READERS = [29 * x // 27 for x in range(27)]
SHUFFLES = tuple(f"{label}-shuffle" for label in PLANTS)
ARM = dict(name="E+P", seed=1409, root_seconds=7200, shuffle_seconds=4200,
           early_tail=False, max_texts=400, selector="C1", engine_stop_margin_seconds=.8)
RULE = dict(roots=4, required_hits=3, min_correct=1007, total=1027, messages=9,
            wrong_picks=0, shuffle_picks=0, shuffle_readable=0, readability_fourgram_floor=-2.46)


def setup():
    for directory in (WORK / "tmp", WORK / "cache"):
        directory.mkdir(parents=True, exist_ok=True)
    for name in ("TMPDIR", "TMP", "TEMP"):
        os.environ[name] = str(WORK / "tmp")
    for name in ("PYTHONPYCACHEPREFIX", "XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH"):
        os.environ[name] = str(WORK / "cache")
    for prefix in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{prefix}_NUM_THREADS"] = "1"
    os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
    os.environ.update(PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0", UV_THREADPOOL_SIZE="1")
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def free_disk():
    size = shutil.disk_usage(WORK).free
    if size < 6 * GIB:
        raise RuntimeError(f"Free disk below 6 GiB: {size} bytes")
    return size


def elapsed():
    start = read(START)
    before_anchor = (datetime.fromisoformat(start["clock_anchor_utc"])
                     - datetime.fromisoformat(start["start_utc"].replace("Z", "+00:00"))).total_seconds()
    return before_anchor + awake() - start["clock_anchor_awake"]


def remaining():
    return read(START)["hard_awake_seconds"] - elapsed()


def stage(name, **fields):
    left = remaining()
    if left <= 0:
        raise TimeoutError("Step awake-time limit")
    write(OUT / f"{name}.json", dict(utc=utc(), remaining_seconds=round(left, 3),
                                   awake_seconds=round(read(START)["hard_awake_seconds"] - left, 3),
                                   free_bytes=shutil.disk_usage(WORK).free, **fields))
    print(name, round(left, 3), fields.get("status", ""), flush=True)


def local_pin(path):
    return pin(Path(path).absolute().relative_to(ROOT))


def verify_local(record):
    path = ROOT / record["path"]
    verify(dict(record, path=str(path)))
    return path


def copy_pin(record, source, target):
    verify(dict(record, path=str(source)))
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    verify(dict(record, path=str(target)))
    return local_pin(target)


class Child:
    """Watch and reap only the single process returned by this launch."""
    def __init__(self, cap, command, log, cwd=ROOT, lock_fd=None):
        from cn1420_run import resident

        self.resident = resident
        self.free_bytes = free_disk()
        self.started = awake()
        self.launched_utc = utc()
        self.cap = cap
        self.rss = 0
        self.reason = None
        self.usage = None
        self.log = log
        self.argv = list(map(str, command(self.started)))
        with log.open("wb") as stream:
            self.proc = subprocess.Popen(self.argv, cwd=cwd, stdin=subprocess.DEVNULL,
                                         stdout=stream, stderr=subprocess.STDOUT,
                                         pass_fds=() if lock_fd is None else (lock_fd,))

    @property
    def elapsed(self):
        return awake() - self.started

    def reap(self, flags):
        pid, status, usage = os.wait4(self.proc.pid, flags)
        if pid:
            self.proc.returncode = os.waitstatus_to_exitcode(status)
            self.usage = usage
            self.rss = max(self.rss, usage.ru_maxrss)

    def stop(self, reason):
        if self.proc.returncode is None:
            self.reason = reason
            # Do not let Popen.kill poll and reap before wait4 records the RSS.
            try:
                os.kill(self.proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            self.reap(0)

    def poll(self, tail=None):
        if self.proc.returncode is not None:
            return True
        self.rss = max(self.rss, self.resident(self.proc.pid))
        self.reap(os.WNOHANG)
        if self.rss >= 4 * GIB:
            self.reason = "memory"
            self.stop("memory")
        elif self.elapsed >= self.cap:
            self.stop("time")
        elif tail is not None and self.elapsed >= tail:
            self.stop("certificate_tail")
        return self.proc.returncode is not None

    def receipt(self):
        assert self.usage is not None
        return dict(reaped=True, returncode=self.proc.returncode, watchdog=self.reason,
                    launched_utc=self.launched_utc, budget_seconds=self.cap,
                    awake_seconds=round(self.elapsed, 6), peak_rss_bytes=self.rss,
                    cpu_seconds=self.usage.ru_utime + self.usage.ru_stime,
                    free_bytes_before=self.free_bytes, log=local_pin(self.log))
