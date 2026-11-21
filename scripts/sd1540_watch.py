"""Mac awake clock and watchdog for the SEEDPORT29 practice puzzle portfolio."""
from datetime import datetime, timezone
from pathlib import Path
import ctypes
import os
import shutil
import signal
import subprocess
import sys
import time

from sc1409_replay_io import pin, read, write

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/sd1540"
OUT = ROOT / "results/seedport29_1540_20261121"
SOLVER = WORK / "solver"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GIB = 1 << 30
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
SEEDS = tuple(range(15401, 15407))
TEXTS = 400


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


def configure():
    os.chdir(ROOT)
    for name in ("outputs", "archive", "answers", "assets", "tmp", "cache",
                 "solver/scripts", "solver/inputs"):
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
               remaining_seconds=round(12600 - elapsed, 3),
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row["awake_seconds"], fields.get("status", ""), flush=True)
    return row


def check_stage(name, limit):
    now = awake()
    deadline = min(start_clock() + 12600 - 240, now + limit)
    if name == "STAGE0":
        deadline = min(deadline, start_clock() + limit)
    checkpoint(name + "_START", status="RUNNING", deadline_awake=deadline,
               budget_seconds=limit, seconds_available=deadline - now)
    if now >= deadline:
        raise TimeoutError(f"{name} awake budget exhausted")
    return deadline


def task_info(pid):
    # Darwin PROC_PIDTASKINFO: six uint64_t fields followed by twelve int32_t fields.
    buf = ctypes.create_string_buffer(96)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buf, len(buf))
    if size != len(buf):
        return 0, 0
    return int.from_bytes(buf.raw[8:16], "little"), int.from_bytes(buf.raw[84:88], "little")


def supervise(jobs, max_threads, deadline, stage, probe_search_cap=None):
    """Poll only owned processes; wait4 reaps every child even on errors."""
    assert 1 <= len(jobs) <= max_threads <= 2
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
            print(name, "launched", cap, flush=True)
        while active:
            for name, (process, rec, _) in active.items():
                rss, threads = task_info(process.pid)
                rec["peak_rss_bytes"] = max(rec["peak_rss_bytes"], rss)
                rec["max_threads"] = max(rec["max_threads"], threads)
                rec["samples"] += bool(threads)
            total_threads = sum(task_info(process.pid)[1] for process, _, _ in active.values())
            for name, (process, rec, log) in list(active.items()):
                if probe_search_cap and "search_awake" not in rec:
                    marker = WORK / "outputs" / f"{name}.ready.json"
                    if marker.exists():
                        rec["search_awake"] = read(marker)["search_awake"]
                if not reap(process, rec):
                    if rec["peak_rss_bytes"] >= 4 * GIB:
                        rec["watchdog"] = "memory"
                    elif total_threads > max_threads or rec["max_threads"] > max_threads:
                        rec["watchdog"] = "threads"
                    elif probe_search_cap and "search_awake" in rec and awake() >= rec["search_awake"] + probe_search_cap:
                        rec["watchdog"] = "probe_search_time"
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


def seed_job(label, seed, cap, *, trace=False, timed_search_probe=False):
    suffix = "-searchprobe" if timed_search_probe else "-seedcheck" if trace else ""
    name = f"{label}-s{seed}{suffix}"
    spec = read(WORK / "manifest.json")[label]
    from sc1409_replay_io import verify
    packet = verify(spec["packet"])["path"]
    root = verify(spec["root"])["path"]
    output = WORK / "outputs" / f"{name}.json"
    assert not output.exists(), output

    def command(start):
        return [PYTHON, "-B", ROOT / "scripts/sd1540_worker.py", "seed", packet, root,
                output, start + cap - .8, start, seed, 2 if timed_search_probe else int(trace)]

    return name, cap, command, SOLVER
