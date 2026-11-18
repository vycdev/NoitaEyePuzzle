"""Run owned single-worker puzzle children with a measured-awake watchdog."""
import ctypes
import datetime as dt
import os
import shutil
import signal
import subprocess
import time
from dataclasses import dataclass

from lb1394_common import GIB, ROOT, awake, load, utc, write

WORK = ROOT / "generated/pt1436"
OUT = ROOT / "results/pass716to38_1436_20261118"
HARD = 14400
CLOSEOUT = 300


def start():
    path = OUT / "START.json"
    if not path.exists():
        initial = dt.datetime.fromisoformat("2026-11-18T21:11:10+00:00")
        elapsed_wall = (dt.datetime.now(dt.timezone.utc) - initial).total_seconds()
        write(path, dict(utc=initial.isoformat(), start_awake=awake()-elapsed_wall,
                         first_free_bytes=122800000*1024, workers=2, hard_seconds=HARD,
                         rss_limit_bytes=4*GIB, disk_floor_bytes=6*GIB))


def elapsed():
    return awake() - load(OUT / "START.json")["start_awake"]


def checkpoint(tag, **detail):
    write(OUT / f"{tag}.json", dict(utc=utc(), awake_seconds=elapsed(),
                                   free_bytes=shutil.disk_usage(ROOT).free, **detail))


def setup():
    start()
    os.environ.update(TMPDIR=str(WORK / "tmp"), TMP=str(WORK / "tmp"), TEMP=str(WORK / "tmp"),
                      XDG_CACHE_HOME=str(WORK / "cache"), PYTHONDONTWRITEBYTECODE="1",
                      CLANG_MODULE_CACHE_PATH=str(WORK / "cache/clang"))
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                     "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[variable] = "1"
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, interrupt)


def interrupt(signum, frame):
    raise KeyboardInterrupt(f"controller received signal {signum}")


class Task(ctypes.Structure):
    _fields_ = [("virtual", ctypes.c_uint64), ("resident", ctypes.c_uint64),
                ("remaining", ctypes.c_uint64 * 10)]


inspect = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True).proc_pidinfo
inspect.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int)
inspect.restype = ctypes.c_int


@dataclass
class Child:
    process: subprocess.Popen
    started: float
    cap: float
    free: int
    peak: int = 0


def children(calls):
    """Schedule in order, record each launch, and always reap every owned child."""
    remaining = iter(calls)
    active, done = {}, {}

    def reap(tag, reason):
        child = active.pop(tag)
        if reason and child.process.poll() is None:
            child.process.kill()
        code = child.process.wait()
        done[tag] = dict(returncode=code, watchdog=reason, seconds=awake()-child.started,
                         cap=child.cap, sampled_peak_rss=child.peak, launch_free_bytes=child.free,
                         pid=child.process.pid)
        write(WORK / "runs" / f"{tag}.child.json", done[tag])
        print(f"reap {tag} {code} {reason} {done[tag]['seconds']:.2f}s", flush=True)

    try:
        while True:
            while len(active) < 2 and (call := next(remaining, None)) is not None:
                tag, args, cap = call
                disk = shutil.disk_usage(ROOT).free
                blocker = ("6 GiB disk floor" if disk < 6*GIB else
                           "remaining awake budget" if elapsed() + cap > HARD - CLOSEOUT else None)
                if blocker:
                    done[tag] = dict(blocked=blocker, requested_seconds=cap,
                                     launch_free_bytes=disk, awake_seconds=elapsed())
                    write(WORK / "runs" / f"{tag}.child.json", done[tag])
                    continue
                started = awake()
                argv = list(map(str, args))
                write(WORK / "runs" / f"{tag}.launch.json",
                      dict(utc=utc(), awake_seconds=elapsed(), free_bytes=disk, argv=argv, cap=cap))
                with (WORK / "runs" / f"{tag}.log").open("w") as log:
                    proc = subprocess.Popen(argv, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
                active[tag] = Child(proc, started, cap, disk)
                print(f"launch {tag} {proc.pid} cap {cap}", flush=True)
            if not active:
                return done
            time.sleep(.5)
            for tag, child in list(active.items()):
                if child.process.poll() is not None:
                    reap(tag, None)
                    continue
                usage = Task()
                measured = inspect(child.process.pid, 4, 0, ctypes.byref(usage), ctypes.sizeof(usage))
                child.peak = max(child.peak, usage.resident)
                if measured <= 0 and child.process.poll() is not None:
                    reap(tag, None)
                elif measured <= 0:
                    reap(tag, "live RSS unavailable")
                elif child.peak >= 4*GIB:
                    reap(tag, "4 GiB RSS")
                elif awake() - child.started >= child.cap or elapsed() >= HARD - CLOSEOUT:
                    reap(tag, "awake cap")
    finally:
        for tag in list(active):
            reap(tag, "controller cleanup")
