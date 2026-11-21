"""Repository-local timing and reaping for ROWDOM43."""
import ctypes
from datetime import UTC, datetime
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

from sc1409_replay_io import pin, read, write

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/rd1572"
OUT = ROOT / "results/rowdom43_1572_20261121"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GIB = 1 << 30
RSS_CAP = 9 * GIB // 2
CAP = 1800
RESERVE = 120
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(UTC).isoformat()


def setup():
    os.chdir(ROOT)
    for name in ("inputs", "answers", "assets", "tmp", "cache", "runs"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    for name in ("TMPDIR", "TMP", "TEMP"):
        os.environ[name] = str(WORK / "tmp")
    for name in ("XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH", "PYTHONPYCACHEPREFIX"):
        os.environ[name] = str(WORK / "cache")
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    os.environ.update(PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1",
                      VECLIB_MAXIMUM_THREADS="1", UV_THREADPOOL_SIZE="1")
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def remaining():
    return read(OUT / "START.json")["monotonic"] + 12600 - awake()


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(12600 - remaining(), 3),
               remaining_seconds=round(remaining(), 3), free_bytes=shutil.disk_usage(WORK).free,
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if size >= 16 else 0


def interrupt(signum, _frame):
    raise InterruptedError(f"signal {signum}")


def children(jobs):
    """Accept up to two jobs; poll and reap only their own direct child PIDs."""
    assert 1 <= len(jobs) <= 2
    active, results = {}, {}
    signal.signal(signal.SIGTERM, interrupt)
    try:
        for name, budget, command in jobs:
            free = shutil.disk_usage(WORK).free
            if free < 6 * GIB:
                raise OSError(f"{name}: {free} free bytes, below launch floor")
            if remaining() < budget + RESERVE:
                raise TimeoutError(f"{name}: insufficient awake time for {budget}s")
            launched = awake()
            argv = [str(x) for x in (command(launched) if callable(command) else command)]
            log = WORK / "tmp" / f"{name}.log"
            now = utc()
            with log.open("w") as handle:
                process = subprocess.Popen(argv, stdout=handle, stderr=subprocess.STDOUT)
                active[name] = (process, launched, now, budget, 0, argv, free, log)
            print(f"LAUNCH {name} {budget}s", flush=True)
        while active:
            for name, job in list(active.items()):
                process, launched, now, budget, peak, argv, free, log = job
                pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                watchdog = None
                if not pid:
                    peak = max(peak, resident(process.pid))
                    if peak < RSS_CAP and awake() - launched < budget:
                        active[name] = (*job[:4], peak, *job[5:])
                        continue
                    watchdog = "memory" if peak >= RSS_CAP else "time"
                    process.kill()
                    _, status, usage = os.wait4(process.pid, 0)
                process.returncode = os.waitstatus_to_exitcode(status)
                del active[name]
                peak = max(peak, usage.ru_maxrss)
                result = dict(command=argv, launched_utc=now, finished_utc=utc(),
                              budget_seconds=budget, awake_seconds=awake() - launched,
                              cpu_seconds=usage.ru_utime + usage.ru_stime,
                              peak_rss_bytes=peak, free_bytes_before=free,
                              returncode=process.returncode,
                              watchdog="memory" if peak >= RSS_CAP else watchdog,
                              reaped=True, log=pin(log.relative_to(ROOT)))
                results[name] = result
                write(WORK / "runs" / f"{name}.timing.json", result)
                print(f"REAP {name} {process.returncode} {result['awake_seconds']:.2f}s", flush=True)
            if active:
                time.sleep(0.2)
    finally:
        for process, *_ in active.values():
            process.kill()
            process.wait()
    return results


def require(timing):
    if timing["returncode"] != 0 or timing["watchdog"]:
        raise RuntimeError(f"{timing}\n{Path(timing['log']['path']).read_text()[-3000:]}")


def child(name, budget, command):
    result = children([(name, budget, command)])[name]
    require(result)
    return result
