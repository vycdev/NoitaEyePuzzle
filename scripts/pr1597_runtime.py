"""Awake-time checkpoints and a single owned-worker watchdog."""
import ctypes
from hashlib import sha256
import os
import shutil
import signal
import subprocess
from time import sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write
from rf1594_runtime import available
from wr1580_runtime import resident

WORK = ROOT / "generated/pr1597"
OUT = ROOT / "results/prefixread29_1597_20261122"
WORKER = ROOT / "scripts/pr1597_worker.py"
MEMORY = 4 * GIB
DISK = 6 * GIB
RESERVE = 120


def interrupted(*_):
    raise InterruptedError("Prefix reader controller interrupted")


def setup():
    for path in (OUT, WORK / "tmp", WORK / "cache", WORK / "runs"):
        path.mkdir(parents=True, exist_ok=True)
    os.environ.update({key: str(WORK / "tmp") for key in ("TMPDIR", "TMP", "TEMP")})
    os.environ.update(PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0",
                      XDG_CACHE_HOME=str(WORK / "cache"), VECLIB_MAXIMUM_THREADS="1")
    for library in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{library}_NUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    signal.signal(signal.SIGTERM, interrupted)


def pin(path):
    data = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(data), sha256=sha256(data).hexdigest())


def elapsed():
    return awake() - read(OUT / "START.json")["awake_origin"]


def left():
    return read(OUT / "START.json")["hard_limit_seconds"] - elapsed()


def checkpoint(name, **fields):
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=elapsed(),
                                     remaining_seconds=left(), **fields))
    print(name, fields.get("status", ""), f"{elapsed():.2f} awake seconds since start", flush=True)


def run(tag, mode, cap, packet=None, extra=None):
    disk = shutil.disk_usage(WORK).free
    if disk < DISK:
        return dict(status="DISK_NOT_LAUNCHED", free_disk_bytes=disk)
    if left() < cap + RESERVE:
        return dict(status="DEADLINE_NOT_LAUNCHED", remaining_seconds=left())
    memory = available()
    output = WORK / "runs" / f"{tag}.json"
    if output.exists():
        raise FileExistsError(output)
    environment = os.environ | {"MallocSpaceEfficient": "1"}
    with (WORK / "tmp" / f"{tag}.log").open("w") as log:
        started, launched = awake(), utc()
        child = subprocess.Popen([PYTHON, "-B", WORKER, mode, packet or "-", output,
                                  str(started), str(cap), extra or "-"], env=environment,
                                 stdout=log, stderr=subprocess.STDOUT)
    print(f"{tag} launched with {cap}s", flush=True)
    sampled_peak = 0
    watchdog = None
    ready = (0, 0, None)
    try:
        while True:
            ready = os.wait4(child.pid, os.WNOHANG)
            if ready[0]:
                break
            sampled_peak = max(sampled_peak, resident(child.pid))
            if sampled_peak >= MEMORY:
                watchdog = "MEMORY_CAP"
                break
            remaining = started + cap - awake()
            if remaining <= 0:
                watchdog = "TIME_CAP"
                break
            sleep(min(.25, remaining))
    finally:
        if child.returncode is None:
            if not ready[0]:
                child.kill()
                ready = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(ready[1])
    _, _, usage = ready
    peak = max(sampled_peak, usage.ru_maxrss)
    result = read(output) if output.exists() else {}
    status = watchdog or result.get("status", "ERROR")
    if peak >= MEMORY:
        status = "MEMORY_CAP"
    elif child.returncode and watchdog is None:
        status = "ERROR"
    receipt = dict(tag=tag, status=status, budget_seconds=cap, child_awake_seconds=awake()-started,
                   child_cpu_seconds=usage.ru_utime+usage.ru_stime, peak_rss_bytes=peak,
                   launch_utc=launched, exit_code=child.returncode, reaped=True,
                   free_disk_bytes=disk, free_plus_inactive_bytes=memory, packet=pin(packet) if packet else None,
                   worker=result)
    if status == "ERROR":
        receipt["error_tail"] = (WORK / "tmp" / f"{tag}.log").read_text()[-2000:]
    print(f"{tag} {status}, {receipt['child_awake_seconds']:.2f}s awake, "
          f"{receipt['child_cpu_seconds']:.2f}s CPU, {peak/GIB:.3f} GiB", flush=True)
    return receipt
