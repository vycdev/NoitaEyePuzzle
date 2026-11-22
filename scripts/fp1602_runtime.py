"""Clock and single-child resource watchdog for the open W4 panel."""
import os
import re
import shutil
import signal
import subprocess
from time import sleep

from cf1583_pins import pin
from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write
from wd1579_run import resident

WORK = ROOT / "generated/fp1602"
OUT = ROOT / "results/fiprefix29_1602_20261122"
CLOSEOUT = 240


def available():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_seconds=awake()-start["start_awake"],
               remaining_seconds=available(), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), round(row["awake_seconds"], 2), flush=True)
    return row


def resources():
    vm = subprocess.check_output(["/usr/bin/vm_stat"], text=True)
    page, free, inactive = [int(re.search(pattern, vm)[1]) for pattern in (
        r"page size of (\d+)", r"Pages free:\s+(\d+)", r"Pages inactive:\s+(\d+)")]
    return dict(free_memory_bytes=page*free, inactive_memory_bytes=page*inactive,
                free_disk_bytes=shutil.disk_usage(WORK).free)


def environment(alloc):
    env = os.environ.copy()
    env.update({key: "1" for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                                    "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")})
    env.update({key: str(WORK / "tmp") for key in ("TMPDIR", "TMP", "TEMP")})
    env.update(XDG_CACHE_HOME=str(WORK / "cache"), PYTHONDONTWRITEBYTECODE="1",
               PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"),
               CLANG_MODULE_CACHE_PATH=str(WORK / "cache/clang"))
    env.pop("MallocSpaceEfficient", None)
    if alloc:
        env["MallocSpaceEfficient"] = "1"
    return env


def kill_owned(pid):
    try:
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def timed(label, cap, command, *, alloc=False, output=None, trial_end=None, stage_end=None):
    """Wait for headroom before launching and reap precisely the launched PID."""
    if output is None:
        output = WORK / "outputs" / f"{label}.json"
    while True:
        end = min(awake()+cap, trial_end or float("inf"))
        if available() <= CLOSEOUT + (end-awake()) or (stage_end and end > stage_end):
            return checkpoint(f"RUN_{label}", status="TIME_LIMIT_NO_LAUNCH", cap_seconds=cap), {}
        headroom = resources()
        if headroom["free_disk_bytes"] < 6*GIB:
            return checkpoint(f"RUN_{label}", status="DISK_NO_LAUNCH", resources=headroom), {}
        if headroom["free_memory_bytes"] + headroom["inactive_memory_bytes"] >= 8*GIB:
            break
        if trial_end and awake()+10 >= trial_end:
            return checkpoint(f"RUN_{label}", status="MEMORY_NO_LAUNCH", resources=headroom), {}
        sleep(10)
    began, started_utc = awake(), utc()
    log = WORK / "tmp" / f"{label}.log"
    args = command(output, end)
    with log.open("w") as stream:
        proc = subprocess.Popen([str(PYTHON), "-B", str(ROOT / "scripts" / args[0]), *map(str, args[1:])],
                                stdout=stream, stderr=subprocess.STDOUT, env=environment(alloc))
    peak, state, usage, watchdog = 0, None, None, None
    try:
        while True:
            pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            peak = max(peak, resident(proc.pid))
            if peak >= 4*GIB or awake() >= end:
                watchdog = "MEMORY_CAP" if peak >= 4*GIB else "TIME_CAP"
                kill_owned(proc.pid)
                _, state, usage = os.wait4(proc.pid, 0)
                break
            sleep(.25)
    finally:
        if state is None:
            kill_owned(proc.pid)
            _, state, usage = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(state)

    raw = read(output) if output.exists() else {}
    peak = max(peak, usage.ru_maxrss)
    status = ("MEMORY_CAP" if peak >= 4*GIB else watchdog
              or ("ERROR" if proc.returncode else raw.get("status", "ERROR")))
    row = checkpoint(f"RUN_{label}", status=status, cap_seconds=cap, started_utc=started_utc,
                     elapsed_awake_seconds=awake()-began, cpu_seconds=usage.ru_utime+usage.ru_stime,
                     peak_rss_bytes=peak, exit_code=proc.returncode, reaped=True, allocator=alloc,
                     resources=headroom, watchdog=watchdog, output=pin(output) if output.exists() else None)
    if status == "ERROR":
        raise RuntimeError(f"{label}: {log.read_text()[-4000:]}")
    return row, raw


def terminate(_signum, _frame):
    raise KeyboardInterrupt


signal.signal(signal.SIGTERM, terminate)
