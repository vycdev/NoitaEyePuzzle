"""Mac awake clock and watchdog for the FASTEP29 practice puzzle runs."""
from datetime import datetime, timezone
from pathlib import Path
import ctypes
import os
import shutil
import signal
import subprocess
import time

from sc1409_replay_io import pin, read, write

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/fp1545"
OUT = ROOT / "results/fastep29_1545_20261121"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GIB = 1 << 30
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


def configure():
    os.chdir(ROOT)
    for name in ("outputs", "assets", "tmp", "cache"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    local_environment()
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS", "RAYON_NUM_THREADS"):
        os.environ[name] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ["PYTHONPATH"] = str(ROOT / "scripts")
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)

    def interrupt(signum, _):
        raise KeyboardInterrupt(f"Received signal {signum}")

    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, interrupt)


def local_environment():
    for name in ("TMPDIR", "TMP", "TEMP"):
        os.environ[name] = str(WORK / "tmp")
    for name in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
        os.environ[name] = str(WORK / "cache")


def start_clock():
    return read(OUT / "START.json")["awake_clock"]


def checkpoint(name, **fields):
    elapsed = awake() - start_clock()
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_seconds=round(read(OUT / "START.json")["cap_seconds"] - elapsed, 3),
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row["awake_seconds"], fields.get("status", ""), flush=True)
    return row


def task_info(pid):
    # Darwin PROC_PIDTASKINFO: six uint64_t fields followed by twelve int32_t fields.
    buf = ctypes.create_string_buffer(96)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buf, len(buf))
    if size != len(buf):
        return 0, 0
    return int.from_bytes(buf.raw[8:16], "little"), int.from_bytes(buf.raw[84:88], "little")


def supervise(jobs, deadline, stage, observe=None):
    """Poll only owned processes; wait4 reaps every child even on errors."""
    assert 1 <= len(jobs) <= 2
    active, results = {}, {}

    def reap(process, record, blocking=False):
        pid, status, usage = os.wait4(process.pid, 0 if blocking else os.WNOHANG)
        if not pid:
            return False
        process.returncode = os.waitstatus_to_exitcode(status)
        record.update(returncode=process.returncode, reaped=True,
                      awake_seconds=round(awake() - record["launch_awake"], 6),
                      cpu_seconds=usage.ru_utime + usage.ru_stime)
        record["peak_rss_bytes"] = max(record["peak_rss_bytes"], usage.ru_maxrss)
        if record["peak_rss_bytes"] >= 4 * GIB:
            record["watchdog"] = "memory"
        elif record["max_threads"] > 1:
            record["watchdog"] = "threads"
        return True

    try:
        for name, cap, command, cwd in jobs:
            assert cap > 0, (name, cap)
            free = shutil.disk_usage(WORK).free
            if free < 6 * GIB:
                raise RuntimeError(f"{name}: disk floor reached ({free} free bytes)")
            begun = awake()
            if begun + cap > deadline:
                raise TimeoutError(f"{name}: insufficient {stage} awake budget for {cap}s")
            argv = list(map(str, command(begun)))
            log = WORK / "outputs" / f"{name}.log"
            rec = dict(command=argv, cap_seconds=cap, launched_utc=utc(), launch_awake=begun,
                       free_bytes_before=free, peak_rss_bytes=0, max_threads=0, samples=0,
                       watchdog=None, stage=stage)
            with log.open("w") as stream:
                process = subprocess.Popen(argv, cwd=cwd, stdout=stream, stderr=subprocess.STDOUT)
            active[name] = (process, rec, log)
            write(WORK / "outputs" / f"{name}.launch.json", rec)
            if stage != "BUILD":
                print(name, "launched", cap, flush=True)
        while active:
            for name, (process, rec, _) in active.items():
                rss, threads = task_info(process.pid)
                rec["peak_rss_bytes"] = max(rec["peak_rss_bytes"], rss)
                rec["max_threads"] = max(rec["max_threads"], threads)
                rec["samples"] += bool(threads)
            for name, (process, rec, log) in list(active.items()):
                finished = reap(process, rec)
                cutoff = observe(awake() - rec["launch_awake"], finished) if observe else None
                if not finished:
                    if rec["peak_rss_bytes"] >= 4 * GIB:
                        rec["watchdog"] = "memory"
                    elif rec["max_threads"] > 1:
                        rec["watchdog"] = "threads"
                    elif cutoff:
                        rec["watchdog"] = cutoff
                    elif awake() >= min(deadline, rec["launch_awake"] + rec["cap_seconds"]):
                        rec["watchdog"] = "time"
                    else:
                        continue
                    try:
                        os.kill(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    reap(process, rec, blocking=True)
                rec["log"] = pin(log)
                write(WORK / "outputs" / f"{name}.timing.json", rec)
                results[name] = rec
                del active[name]
                if stage != "BUILD" or rec["returncode"]:
                    print(name, "reaped", rec["returncode"], rec["watchdog"], flush=True)
            if active:
                time.sleep(.2)
    finally:
        for name, (process, rec, log) in active.items():
            if process.returncode is None:
                rec["watchdog"] = "controller_exit"
                try:
                    os.kill(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                reap(process, rec, blocking=True)
            rec["log"] = pin(log)
            write(WORK / "outputs" / f"{name}.timing.json", rec)
    return results
