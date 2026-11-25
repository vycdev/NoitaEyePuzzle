"""Timing, pins and one-worker supervision for the selector pilot."""
import ctypes
import os
import signal
import subprocess
import sys
import time

from ft1578_runtime import (
    GIB, ROOT, awake, environment, free_disk, interruptible, pin, read, task_info, utc, verify, write,
)
from se1731_panel import confirm_pushed, git, publish
from sh1727_panel import footprint

OUT = ROOT / "results/corefree83_1762_20261125"
WORK = ROOT / "generated/corefree83_1762"
PRIOR = ROOT / "results/blame83_1757_20261125"
ASSETS = ROOT / "generated/blame83_1757/assets"
SCRIPT = ROOT / "scripts"
RESERVE = 240
MEMORY = 5 * GIB
REGRESSIONS = ("open-en720", "fi0")
SHUFFLES = ("en-shuffle", "fi-shuffle", "open-shuffle720")
DEVELOP = ("en1", *SHUFFLES, "en0")


def setup():
    environment(WORK / "tmp")
    (WORK / "runs").mkdir(exist_ok=True)
    interruptible()


def cutoff():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def left():
    return cutoff() - awake()


def checkpoint(name, **fields):
    record = dict(utc=utc(), remaining_awake_seconds=round(left(), 3),
                  elapsed_awake_seconds=round(12600 - left(), 3), **fields)
    write(OUT / f"{name}.json", record)
    print(name, record.get("status"), record["remaining_awake_seconds"], flush=True)
    return record


def begin(number, **fields):
    if left() <= RESERVE:
        raise TimeoutError("Only awake closeout time remains")
    return checkpoint(f"STAGE{number}_START", status="RUNNING", free_bytes=free_disk(), **fields)


def path(spec):
    return ROOT / verify(spec)["path"]


def archived(tag):
    return read(PRIOR / "STAGE0.json")["cases"][tag]


def run_child(label, args, cap, *, limit=MEMORY, end=None):
    end = min(cutoff() - RESERVE, end) if end is not None else cutoff() - RESERVE
    if end <= awake():
        raise TimeoutError("No awake time remains for a solver child")
    disk = free_disk()
    log = WORK / "runs" / f"{label}.log"
    command = [str(ASSETS / "sh1723_footprint"), str(limit), str(cap), sys.executable,
               "-B", str(SCRIPT / "c83_1762_worker.py"), str(limit), *map(str, args)]
    began = awake()
    usage_buf = (ctypes.c_uint64 * 64)()
    peak = threads = 0
    stopped = False
    with log.open("w") as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    child.returncode = os.waitstatus_to_exitcode(status)
                    break
                peak = max(peak, footprint(child.pid, usage_buf))
                threads = max(threads, task_info(child.pid)[2])
                if awake() >= end:
                    stopped = True
                    break
                time.sleep(.5)
        finally:
            if child.returncode is None:
                child.kill()
                _, status, usage = os.wait4(child.pid, 0)
                child.returncode = os.waitstatus_to_exitcode(status)
    code = child.returncode
    confirmed = f"FOOTPRINT_ACTIVE {limit}" in log.read_text().splitlines()
    if stopped:
        status = "AWAKE_LIMIT"
    elif not confirmed:
        status = "ERROR"
    elif code == 0:
        status = "FINISHED"
    elif code in {-signal.SIGPROF, -signal.SIGXCPU}:
        status = "CPU_CAP"
    elif code == -signal.SIGKILL:
        status = "FOOTPRINT_CAP"
    else:
        status = "ERROR"
    if status == "ERROR":
        print(log.read_text(), flush=True)
    return dict(status=status, returncode=code, log=pin(log), reaped=True,
                launched_free_bytes=disk, cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
                awake_seconds=round(awake() - began, 6), cap_cpu_seconds=cap,
                footprint_confirmed=confirmed, footprint_limit_bytes=limit,
                peak_sampled_footprint_bytes=peak, peak_sampled_threads=threads)
