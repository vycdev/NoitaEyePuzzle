"""Awake deadline and direct-child RSS/CPU metering for the practice runs."""
import ctypes
from datetime import UTC, datetime
from functools import cache
import os
from pathlib import Path
import shutil
import signal
import struct
import subprocess
import time

from sc1409_replay_io import pin, read, write

ROOT = Path(__file__).resolve().parents[1]
WORK = Path("generated/fs1576")
OUT = Path("results/freqsplit43_1576_20261121")
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GIB = 1 << 30
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
MACH_TIMEBASE = (ctypes.c_uint32 * 2)()
assert ctypes.CDLL(None).mach_timebase_info(ctypes.byref(MACH_TIMEBASE)) == 0


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(UTC).isoformat()


@cache
def clock():
    return read(OUT / "START.json")


def remaining():
    return clock()["start_awake"] + clock()["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(awake() - clock()["start_awake"], 3),
               remaining_seconds=round(remaining(), 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def interrupt(signum, _frame):
    raise InterruptedError(f"Signal {signum}")


def setup():
    os.chdir(ROOT)
    signal.signal(signal.SIGTERM, interrupt)
    for name in ("inputs", "answers", "assets", "tmp", "cache", "runs", "frozen"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    for name in ("TMPDIR", "TMP", "TEMP"):
        os.environ[name] = str((WORK / "tmp").resolve())
    for name in ("XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH", "PYTHONPYCACHEPREFIX"):
        os.environ[name] = str((WORK / "cache").resolve())
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    os.environ.update(PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1",
                      VECLIB_MAXIMUM_THREADS="1", UV_THREADPOOL_SIZE="1")
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def task_usage(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    if size < 32:
        return 0, 0
    _, rss, user, system = struct.unpack_from("=QQQQ", buffer)
    # On Apple Silicon the task counters are in Mach ticks.
    return rss, (user + system) * MACH_TIMEBASE[0] / (MACH_TIMEBASE[1] * 1e9)


def children(specs, wall_seconds):
    """Launch one or two direct children and reap both, even on an exception."""
    assert 1 <= len(specs) <= 2
    assert remaining() > wall_seconds + 45
    deadline = awake() + wall_seconds
    active, receipts = {}, {}
    try:
        for label, gib, cpu, command in specs:
            free = shutil.disk_usage(WORK).free
            if free < 6 * GIB:
                raise OSError(f"{label}: {free} bytes free, below the 6 GiB launch floor")
            path = WORK / "tmp" / f"{label}.log"
            start, wall_start = awake(), utc()
            argv = list(map(str, command(deadline)))
            with path.open("w") as stream:
                proc = subprocess.Popen(argv, stdout=stream, stderr=subprocess.STDOUT)
            active[label] = [proc, gib, cpu, argv, path, start, wall_start, free, 0, 0]
            print(f"LAUNCH {label} at {wall_start}, {cpu}s CPU, {gib} GiB", flush=True)
        while active:
            for label, state in list(active.items()):
                proc, gib, cpu, argv, path, start, wall_start, free, peak, last_cpu = state
                pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
                killed = None
                if not pid:
                    rss, sampled_cpu = task_usage(proc.pid)
                    peak, last_cpu = max(peak, rss), max(last_cpu, sampled_cpu)
                    state[-2:] = [peak, last_cpu]
                    if peak >= gib * GIB:
                        killed = "memory"
                    elif last_cpu >= cpu + 2:
                        killed = "cpu"
                    elif awake() >= deadline:
                        killed = "awake"
                    if killed is None:
                        continue
                    proc.kill()
                    _, status, usage = os.wait4(proc.pid, 0)
                proc.returncode = os.waitstatus_to_exitcode(status)
                del active[label]
                peak = max(peak, usage.ru_maxrss)
                receipt = dict(command=argv, launched_utc=wall_start, finished_utc=utc(),
                               cpu_budget=cpu, rss_limit_gib=gib, cpu_seconds=usage.ru_utime + usage.ru_stime,
                               awake_seconds=awake()-start, last_sampled_cpu=last_cpu, peak_rss_bytes=peak,
                               free_bytes_before=free, returncode=proc.returncode, reaped=True,
                               watchdog="memory" if peak >= gib * GIB else killed, log=pin(path))
                receipts[label] = receipt
                write(WORK / "runs" / f"{label}.timing.json", receipt)
                print(f"REAP {label} {receipt['cpu_seconds']:.2f} CPU s {receipt['watchdog'] or proc.returncode}",
                      flush=True)
            if active:
                time.sleep(.15)
    finally:
        for proc, *_ in active.values():
            proc.kill()
            proc.wait()
    return receipts
