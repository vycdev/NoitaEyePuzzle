"""Awake-time, free-memory and owned-child accounting for step 1585."""
import ctypes
import os
import shutil
import signal
import subprocess
from time import sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write
from wr1580_runtime import resident

WORK = ROOT / "generated/wl1585"
OUT = ROOT / "results/w4layout29_1585_20261122"
OLD = ROOT / "generated/wr1580"
ARCHIVE = ROOT / "results/w4readers29_1580_20261122"
RESERVE = 180
LIMIT = 12_600


def setup():
    for folder in ("tmp", "cache", "runs", "packets", "answers", "pins"):
        (WORK / folder).mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    local_ignore = WORK / ".gitignore"
    if not local_ignore.exists():
        local_ignore.write_text("*\n")
    os.environ.update({key: str(WORK / "tmp") for key in ("TMP", "TEMP", "TMPDIR")})
    os.environ.update(PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0",
                      XDG_CACHE_HOME=str(WORK / "cache"), VECLIB_MAXIMUM_THREADS="1")
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def initialize(start_utc, start_awake, free_bytes):
    write(OUT / "START.json", dict(utc=start_utc, start_awake=start_awake,
                                  start_disk_df="105 GiB", calibrated_disk_free_bytes=free_bytes,
                                  clock="CLOCK_UPTIME_RAW", limit_seconds=LIMIT,
                                  calibration="Backdated to initial UTC and df snapshot on the always-awake Mac."))


def remaining():
    return read(OUT / "START.json")["start_awake"] + LIMIT - awake()


def stamp(label, **data):
    left = remaining()
    write(OUT / f"{label}.json", dict(utc=utc(), elapsed_awake_seconds=LIMIT-left,
                                    remaining_awake_seconds=left,
                                    free_disk_bytes=shutil.disk_usage(WORK).free, **data))
    print(label, data.get("status", ""), f"{LIMIT-left:.2f}s", flush=True)
    return left


def begin(label, **data):
    if stamp(f"{label}_START", status="RUNNING", **data) < RESERVE:
        raise TimeoutError(f"{label}: awake deadline reserve")
    check_disk()


def check_disk():
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError("Free disk fell below six GiB")
    return free


def available():
    lines = subprocess.check_output(["/usr/bin/vm_stat"], text=True).splitlines()
    page_size = int(lines[0].split("page size of ")[1].split()[0])
    pages = {name: int(value.strip().rstrip(".")) for name, value in
             (line.split(":", 1) for line in lines[1:]) if name in ("Pages free", "Pages inactive")}
    return page_size * (pages["Pages free"] + pages["Pages inactive"])


def handle_stop(*_):
    raise InterruptedError("Controller stopped")


def launch(tasks):
    """Launch at most two one-thread children, serialize when memory is tight."""
    assert 1 <= len(tasks) <= 2
    signal.signal(signal.SIGTERM, handle_stop)
    results, active = {}, {}
    pending = list(tasks)
    defer_checks = 0
    next_memory_check = 0
    try:
        while pending or active:
            if pending and (not active or awake() >= next_memory_check):
                task = pending[0]
                memory = available()
                if not active or memory >= 10 * GIB:
                    pending.pop(0)
                    name, cap, script, args, output = task
                    disk = check_disk()
                    if output.exists():
                        raise FileExistsError(output)
                    if cap > remaining() - RESERVE:
                        raise TimeoutError(f"{name}: full {cap}s budget would cross closeout reserve")
                    log = WORK / "tmp" / f"{name}.log"
                    start, launched = awake(), utc()
                    with log.open("w") as stream:
                        proc = subprocess.Popen([PYTHON, "-B", ROOT / "scripts" / script,
                                                 *args, output, str(start), str(cap)],
                                                stdout=stream, stderr=subprocess.STDOUT)
                    active[proc.pid] = (proc, task, start, launched, disk, memory, 0, defer_checks)
                    defer_checks = 0
                    print(f"Started {name} up to {cap}s, free+inactive {memory / GIB:.2f} GiB", flush=True)
                else:
                    next_memory_check = awake() + 5
                    if defer_checks == 0:
                        print(f"Deferring second child, free+inactive {memory / GIB:.2f} GiB", flush=True)
                        defer_checks = 1
            for pid, info in list(active.items()):
                proc, task, start, launched, disk, memory, peak, deferred = info
                name, cap, _, _, output = task
                exited, status, usage = os.wait4(pid, os.WNOHANG)
                watchdog = None
                if not exited:
                    peak = max(peak, resident(pid))
                    if peak >= 4 * GIB:
                        watchdog = "MEMORY_CAP"
                    elif awake() - start >= cap:
                        watchdog = "TIME_CAP"
                    else:
                        active[pid] = (*info[:6], peak, deferred)
                        continue
                    proc.kill()
                    _, status, usage = os.wait4(pid, 0)
                proc.returncode = os.waitstatus_to_exitcode(status)
                del active[pid]
                peak = max(peak, usage.ru_maxrss)
                row = dict(reaped=True, budget_seconds=cap,
                           launched_utc=launched, finished_utc=utc(), awake_seconds=awake()-start,
                           cpu_seconds=usage.ru_utime+usage.ru_stime, peak_rss_bytes=peak,
                           exit_code=proc.returncode, free_disk_bytes=disk,
                           free_plus_inactive_bytes=memory, second_child_deferred=bool(deferred))
                payload = read(output) if output.exists() else {}
                status = ("MEMORY_CAP" if peak >= 4 * GIB else watchdog or
                          ("ERROR" if proc.returncode else
                           "TIME_CAP" if payload.get("status") == "CAPPED" else
                           payload.get("status", "ERROR")))
                row.update(status=status, watchdog=watchdog)
                results[name] = row
                write(WORK / "runs" / f"{name}.timing.json", row)
                print(f"Finished {name} {status} in {row['awake_seconds']:.2f}s", flush=True)
            if active:
                sleep(.25 if not pending or len(active) == 2 else .5)
    finally:
        for proc, *_ in active.values():
            proc.kill()
            proc.wait()
    return [results[task[0]] for task in tasks]
