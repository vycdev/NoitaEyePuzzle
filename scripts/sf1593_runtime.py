"""Run, trace and reap one owned practice-search child at a time."""
import os
import resource
import shutil
import subprocess
from time import sleep

from cf1583_pins import pin
from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc
from sf1593_pins import WORK, checkpoint, deadline
from wd1579_run import resident


def environment(alloc=False):
    env = os.environ.copy()
    env.update({k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                                "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")})
    env.update({k: str(WORK / "tmp") for k in ("TMPDIR", "TMP", "TEMP")})
    env.update(XDG_CACHE_HOME=str(WORK / "cache"), PYTHONDONTWRITEBYTECODE="1",
               PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"),
               CLANG_MODULE_CACHE_PATH=str(WORK / "cache/clang"))
    env.pop("MallocSpaceEfficient", None)
    if alloc:
        env["MallocSpaceEfficient"] = "1"
    return env


def timed(label, mode, end, command, *, alloc=False, zero=None, suffix=""):
    began, wall = awake(), utc()
    zero = began if zero is None else zero
    cap = end-began
    disk = shutil.disk_usage(WORK).free
    assert disk >= 6 * GIB, f"{disk} bytes free at {label} launch"
    assert 0 < cap and end <= deadline(), (label, cap, end-deadline())
    name = label + suffix
    output = WORK / "outputs" / f"{label}.json"
    log = WORK / "tmp" / f"{name}.log"
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    args = command(output, zero, end)
    call = [str(PYTHON), "-B", str(ROOT / "scripts" / args[0]), *map(str, args[1:])]
    with log.open("w") as stream:
        proc = subprocess.Popen(call, stdout=stream, stderr=subprocess.STDOUT, env=environment(alloc))
    print(f"{name} launched at {wall}, cap {cap:.1f}s", flush=True)
    watchdog, sampled, next_sample = None, 0, 0.0
    samples = []
    try:
        while True:
            pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            rss = resident(proc.pid)
            sampled = max(sampled, rss)
            elapsed = awake()-began
            if elapsed >= next_sample:
                samples.append([round(elapsed, 3), rss])
                next_sample = elapsed + (2 if cap <= 310 else 5)
            if rss >= 4*GIB:
                watchdog = "memory"
            elif elapsed >= cap:
                watchdog = "time"
            if watchdog:
                samples.append([round(elapsed, 3), rss])
                proc.kill()
                _, state, usage = os.wait4(proc.pid, 0)
                break
            sleep(.25)
    except BaseException:
        watchdog = "interrupted"
        proc.kill()
        _, state, usage = os.wait4(proc.pid, 0)
        raise
    finally:
        proc.returncode = os.waitstatus_to_exitcode(state)
        raw = read(output) if output.exists() else {}
        peak = max(sampled, usage.ru_maxrss)
        if peak >= 4*GIB:
            watchdog = "memory"
        status = {"memory": "MEMORY_CAP", "time": "TIME_CAP", "interrupted": "INTERRUPTED"}.get(watchdog)
        status = status or ("ERROR" if proc.returncode else raw.get("status", "ERROR"))
        omit = {"certificate", "certificates", "coupling", "rows", "state"}
        metadata = {k: v for k, v in raw.items() if k not in omit}
        row = checkpoint(f"RUN_{name}", status=status, phase=mode, cap_seconds=cap, started_utc=wall,
                         elapsed_awake_seconds=awake()-began, cpu_seconds=usage.ru_utime+usage.ru_stime,
                         peak_rss_bytes=peak, exit_code=proc.returncode, launch_free_bytes=disk,
                         reaped=True, watchdog=watchdog, allocator=alloc, rss_samples=samples,
                         log=pin(log), solver=metadata, output=pin(output) if output.exists() else None)
    if status == "ERROR":
        raise RuntimeError(f"{name} failed\n{log.read_text()[-4500:]}")
    return row, raw
