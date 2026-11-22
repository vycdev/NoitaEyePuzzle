"""Single-child resource guard and compact stage timing for step 1630."""

from datetime import UTC, datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
import time

from jr1630_model import packed

OUT = Path("results/jointreturns83_1630_20261122")
WORK = Path("generated/jr1630")
HARD_LIMIT, RESERVE = 7200, 180
MIN_DISK, MAX_RSS = 6 << 30, 4 << 30


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def path(name):
    return OUT / (name + ".json")


def read(name):
    return json.loads(path(name).read_bytes())


def pin(file):
    raw = file.read_bytes()
    return dict(path=str(file), bytes=len(raw), sha256=sha256(raw).hexdigest())


def write(name, data):
    raw = packed(data)
    assert len(raw) < 1 << 20
    with path(name).open("xb") as stream:
        stream.write(raw)


def stamp():
    return dict(utc=datetime.now(UTC).isoformat(),
                awake_seconds=round(awake() - read("START")["awake_origin_seconds"], 6),
                disk_free_bytes=shutil.disk_usage(WORK).free)


def set_limit():
    try:
        resource.setrlimit(resource.RLIMIT_AS, (MAX_RSS, MAX_RSS))
        return "address-space limit with RSS watchdog"
    except (ValueError, OSError):
        return "Darwin rejected address-space limit; RSS watchdog and worker peak guard"


def worker_check(deadline):
    if awake() >= deadline:
        raise TimeoutError("awake cap")
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >= MAX_RSS:
        raise MemoryError("4 GiB peak RSS cap")


def launch(stage, cap):
    import psutil

    before = stamp()
    if before["disk_free_bytes"] < MIN_DISK or before["awake_seconds"] + cap + RESERVE >= HARD_LIMIT:
        result = dict(before=before, after=stamp(), cap=cap, stage=stage, state="RESOURCE_STOP")
        write(stage + "_CHECKPOINT", result)
        return result
    work = str(WORK.resolve())
    env = dict(os.environ, TMPDIR=work, TEMP=work, TMP=work, XDG_CACHE_HOME=work,
               PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
               VECLIB_MAXIMUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    env.pop("PYTHONOPTIMIZE", None)
    log = WORK / (stage + ".log")
    with log.open("xb") as stream:
        started = awake()
        deadline = started + cap
        # The worker stops slightly before the outer kill, leaving time to checkpoint.
        inner = deadline - min(0.5, cap / 10)
        child = subprocess.Popen([sys.executable, "-B", "scripts/jr1630_run.py", "worker", stage, str(inner)],
                                 stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, env=env)
        process = psutil.Process(child.pid)
        stop = None
        sampled_bytes, sampled_threads = 0, 1

        def watch(_sig, _frame):
            nonlocal sampled_bytes, sampled_threads, stop
            try:
                sampled_bytes = max(sampled_bytes, process.memory_info().rss)
                sampled_threads = max(sampled_threads, process.num_threads())
                if sampled_bytes >= MAX_RSS:
                    stop = "RSS_CAP"
                elif sampled_threads > 1:
                    stop = "THREAD_CAP"
                elif awake() >= deadline:
                    stop = "AWAKE_CAP"
                if stop:
                    child.kill()
                else:
                    signal.setitimer(signal.ITIMER_REAL, min(0.25, max(0.000001, deadline - awake())))
            except (psutil.NoSuchProcess, ProcessLookupError):
                pass

        previous = signal.signal(signal.SIGALRM, watch)
        signal.setitimer(signal.ITIMER_REAL, min(0.25, cap))
        try:
            _, status, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(status)
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, previous)
            if child.returncode is None:
                child.kill()
                _, status, usage = os.wait4(child.pid, 0)
                child.returncode = os.waitstatus_to_exitcode(status)
    elapsed = awake() - started
    peak = max(sampled_bytes, usage.ru_maxrss)
    state = stop or ("PASS" if child.returncode == 0 and elapsed <= cap and peak < MAX_RSS else "FAILED_OR_CAPPED")
    result = dict(before=before, after=stamp(), cap=cap, stage=stage, state=state,
                  child_awake_seconds=round(elapsed, 6), child_cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
                  peak_rss_bytes=peak, sampled_peak_threads=sampled_threads, exit_code=child.returncode, child_reaped=True,
                  log_tail=log.read_text(errors="replace")[-2500:] if state != "PASS" else "",
                  result=pin(path(stage)) if path(stage).exists() else None)
    write(stage + "_CHECKPOINT", result)
    print(stage, state, f"{elapsed:.3f}s", flush=True)
    return result
