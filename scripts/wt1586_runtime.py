"""Awake clock and one-child watchdog for the W4 size ladder."""
import ctypes
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
from time import sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write
from gp1581_runtime import pin

WORK = ROOT / "generated/wt1586"
OUT = ROOT / "results/w4tail33_1586_20261122"
HARD_LIMIT = 10_800
RSS_LIMIT = 6 * GIB
MIN_DISK = 6 * GIB
MIN_AVAILABLE = 7 * GIB
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
LIBPROC.proc_pidinfo.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.c_uint64,
                                 ctypes.c_void_p, ctypes.c_int)


def interrupted(signum, frame):
    raise KeyboardInterrupt(f"Received signal {signum}")


def setup():
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, interrupted)
    for name in ("tmp", "cache", "runs"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[key] = "1"
    for key in ("TMPDIR", "TMP", "TEMP"):
        os.environ[key] = str(WORK / "tmp")
    for key in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
        os.environ[key] = str(WORK / "cache")


def resources():
    vm = subprocess.check_output(["vm_stat"], text=True, timeout=10)
    size = int(re.search(r"page size of (\d+) bytes", vm)[1])
    pages = {kind: int(re.search(rf"^Pages {kind}:\s+(\d+)", vm, re.M)[1])
             for kind in ("free", "inactive")}
    return dict(disk_free_bytes=shutil.disk_usage(WORK).free, vm_page_bytes=size,
                vm_pages=pages, free_plus_inactive_bytes=size * sum(pages.values()))


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    n = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if n >= 16 else 0


def checkpoint(name, start, **fields):
    elapsed = awake() - start
    data = dict(utc=utc(), elapsed_awake_seconds=elapsed,
                remaining_awake_seconds=HARD_LIMIT - elapsed, **fields)
    write(OUT / f"{name}.json", data)
    print(name, round(elapsed, 2), fields.get("status", ""), flush=True)


def run_child(args, output, cap, deadline, wait_cap=120):
    """Run one known child. Reap that PID and retain both sampled and kernel RSS."""
    output = Path(output)
    log = output.with_suffix(".log")
    if output.exists() or log.exists():
        raise FileExistsError(output)
    waiting = awake()
    wait_until = min(deadline - cap, waiting + wait_cap)
    stats = resources()
    while stats["free_plus_inactive_bytes"] < MIN_AVAILABLE and stats["disk_free_bytes"] >= MIN_DISK:
        if awake() >= wait_until:
            break
        sleep(min(10, wait_until - awake()))
        stats = resources()
    if stats["disk_free_bytes"] < MIN_DISK or stats["free_plus_inactive_bytes"] < MIN_AVAILABLE:
        return dict(status="RESOURCE_BLOCK", launched=False, launch_resources=stats,
                    waited_seconds=awake() - waiting, cap_seconds=cap)
    if cap <= 0 or awake() >= deadline:
        return dict(status="TIME_BLOCK", launched=False, launch_resources=stats, cap_seconds=cap)
    launched_utc, started = utc(), awake()
    cap = min(cap, deadline - started)
    values = {"{start}": started, "{cap}": cap}
    argv = [str(PYTHON), "-B", *(str(values.get(str(arg), arg)) for arg in args)]
    watchdog, sampled = None, 0
    print("Launching", output.stem, round(cap, 2), "s", flush=True)
    with log.open("xb") as stream:
        child = subprocess.Popen(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                stopped, status, usage = os.wait4(child.pid, os.WNOHANG)
                if stopped:
                    break
                sampled = max(sampled, resident(child.pid))
                if sampled >= RSS_LIMIT or awake() - started >= cap:
                    watchdog = "MEMORY_CAP" if sampled >= RSS_LIMIT else "TIME_CAP"
                    child.kill()
                    _, status, usage = os.wait4(child.pid, 0)
                    break
                sleep(.2)
            child.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if child.returncode is None:
                child.kill()
                child.wait()
    peak = max(sampled, usage.ru_maxrss)
    raw = read(output) if output.exists() else {}
    outcome = raw.get("status", "ERROR")
    if peak >= RSS_LIMIT:
        outcome = "MEMORY_CAP"
    elif watchdog:
        outcome = watchdog
    elif child.returncode != 0:
        outcome = "ERROR"
    elif outcome == "CAPPED":
        outcome = "TIME_CAP"
    return dict(status=outcome, launched=True, cap_seconds=cap, launch_utc=launched_utc,
                launch_awake=started,
                finish_utc=utc(), launch_resources=stats, elapsed_awake_seconds=awake() - started,
                waited_seconds=started - waiting, cpu_seconds=usage.ru_utime + usage.ru_stime,
                peak_rss_bytes=peak, sampled_rss_bytes=sampled, kernel_rss_bytes=usage.ru_maxrss,
                exit_code=child.returncode, reaped=True, watchdog=watchdog,
                raw_status=raw.get("status"), initial_cnf=raw.get("initial_cnf"),
                build_and_root_seconds=raw.get("build_and_root_seconds"),
                first_certificate_seconds=raw.get("first_model_seconds"),
                output=pin(output) if output.exists() else None, log=pin(log))
