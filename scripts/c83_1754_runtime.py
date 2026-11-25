"""Run one footprint-limited puzzle worker at a time and record its resource use."""

import ctypes
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
from time import sleep

from ft1578_runtime import GIB, LIBPROC, awake, free_disk, pin, read, task_info, utc, write

WORK = Path("generated/copy83_1754")
OUT = Path("results/copy83_1754_20261125")
BIN = WORK / "bin"
MEMORY = 5 * GIB


def sync_write(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    write(path, row)


def deadline():
    end = read(OUT / "START.json")["awake_deadline"] - 180
    if awake() >= end:
        raise TimeoutError("3.5-hour awake cap minus closeout reserve")
    free_disk()
    return end


def checkpoint(name, **fields):
    elapsed = awake() - read(OUT / "START.json")["awake_start"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3), disk_free_bytes=shutil.disk_usage(".").free, **fields)
    sync_write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def check_footprint(requested):
    library = ctypes.CDLL(str((BIN / "footprint.dylib").resolve()))
    cap = library.sh1723_footprint_limit
    cap.restype = ctypes.c_uint64
    limit = cap()
    assert limit == requested, (limit, requested)
    assert signal.getitimer(signal.ITIMER_PROF)[0] > 0
    assert resource.getrlimit(resource.RLIMIT_CORE) == (0, 0)
    print(f"FOOTPRINT_ACTIVE {limit}", flush=True)


def footprint(pid):
    usage = (ctypes.c_uint64 * 64)()
    return usage[30] if LIBPROC.proc_pid_rusage(pid, 4, usage) == 0 else 0


def run_worker(name, args, cpu, end, *, memory=MEMORY):
    free_disk()
    log = WORK / "logs" / f"{name}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    command = [str(BIN / "footprint"), str(memory), str(cpu), sys.executable, "-B",
               "scripts/c83_1754_run.py", "worker", str(memory), *map(str, args)]
    started = awake()
    peak_rss = peak_footprint = peak_threads = last_cpu = 0
    stop = None
    with log.open("x") as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT)
        reaped = False
        try:
            while True:
                peak_footprint = max(peak_footprint, footprint(child.pid))
                rss, used, threads = task_info(child.pid)
                peak_rss = max(peak_rss, rss)
                peak_threads = max(peak_threads, threads)
                last_cpu = used if used is not None else last_cpu
                pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    reaped = True
                    break
                if awake() >= end:
                    stop = "AWAKE_CAP"
                elif shutil.disk_usage(".").free < 6 * GIB:
                    stop = "DISK_FLOOR"
                if stop:
                    child.kill()
                    _, status, usage = os.wait4(child.pid, 0)
                    reaped = True
                    break
                sleep(0.5)
        finally:
            if not reaped:
                child.kill()
                _, status, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(status)
    confirmed = f"FOOTPRINT_ACTIVE {memory}" in log.read_text()
    if stop:
        verdict = stop
    elif child.returncode == 0 and confirmed:
        verdict = "FINISHED"
    elif child.returncode in {-signal.SIGPROF, -signal.SIGXCPU} and confirmed:
        verdict = "CPU_CAP"
    elif child.returncode == -signal.SIGKILL and confirmed and peak_footprint >= memory * 0.90:
        verdict = "FOOTPRINT_CAP"
    else:
        verdict = "ERROR"
    return dict(status=verdict, returncode=child.returncode, cpu_seconds=round(usage.ru_utime+usage.ru_stime, 6),
                last_sampled_cpu_seconds=last_cpu, awake_seconds=round(awake() - started, 6),
                cpu_limit_seconds=cpu, peak_rss_bytes=max(peak_rss, usage.ru_maxrss),
                peak_sampled_footprint_bytes=peak_footprint, peak_sampled_threads=peak_threads,
                footprint_limit_bytes=memory, footprint_confirmed=confirmed, reaped=True, log=pin(log))
