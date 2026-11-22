"""Single-child measured-awake harness and exact-path commitments."""
from datetime import datetime
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import subprocess
from time import sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write
from hr1604_runtime import pin
from wd1579_run import resident

WORK = ROOT / "generated/ep1610"
OUT = ROOT / "results/enprefix29_1610_20261122"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
LIMIT, RESERVE = 12600, 180


def resources():
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError("Free disk below 6 GiB")
    vm = subprocess.check_output(["vm_stat"], text=True, timeout=10)
    page_size = int(re.search(r"page size of (\d+)", vm)[1])
    pages = {kind: int(re.search(rf"^Pages {kind}:\s+(\d+)", vm, re.M)[1])
             for kind in ("free", "inactive")}
    return dict(disk_free_bytes=free, vm_page_bytes=page_size, pages=pages,
                free_plus_inactive_bytes=page_size * sum(pages.values()))


def start():
    if not (OUT / "START.json").exists():
        stamp = awake()
        origin = "2026-11-22T13:28:52+00:00"
        sampled = utc()
        alignment = (datetime.fromisoformat(sampled) - datetime.fromisoformat(origin)).total_seconds()
        write(OUT / "START.json", dict(start_utc=origin, awake_origin=stamp-alignment,
                                      sampled_utc=sampled, clock="CLOCK_UPTIME_RAW",
                                      limit_awake_seconds=LIMIT,
                                      initial=dict(disk_free_bytes=133200000*1024,
                                                   pages=dict(free=274863, inactive=679066),
                                                   vm_page_bytes=16384,
                                                   free_plus_inactive_bytes=(274863+679066)*16384),
                                      resources_at_alignment=resources()))


def remaining():
    return LIMIT - (awake() - read(OUT / "START.json")["awake_origin"])


def checkpoint(name, **fields):
    left = remaining()
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=round(LIMIT-left, 3),
                                    remaining_awake_seconds=round(left, 3), **fields))
    print(name, fields.get("status", ""), round(LIMIT-left, 2), flush=True)


def before(stage):
    if remaining() <= RESERVE:
        raise TimeoutError(f"Closeout reserve before {stage}")
    checkpoint(f"{stage}_START", status="RUNNING", resources=resources())


def environment():
    env = os.environ.copy()
    env.update({name: str(WORK / "tmp") for name in ("TMPDIR", "TEMP", "TMP")})
    env.update({f"{name}_NUM_THREADS": "1" for name in
                ("OMP", "OPENBLAS", "MKL", "BLIS", "NUMEXPR", "RAYON")})
    env.update(PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1", VECLIB_MAXIMUM_THREADS="1",
               MallocSpaceEfficient="1", XDG_CACHE_HOME=str(WORK / "cache"),
               PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"))
    return env


def timed(tag, cap, script, *args, native=None):
    record = OUT / f"RUN_{tag}.json"
    output = WORK / "runs" / f"{tag}.json"
    if record.exists():
        receipt = read(record)
        if receipt["output"] is not None:
            assert receipt["output"] == pin(output)
        return receipt, read(output) if output.exists() else {}
    if cap + RESERVE > remaining():
        return dict(tag=tag, status="DEADLINE_NOT_LAUNCHED", cap_seconds=cap, output=None), {}
    launch = resources()
    log = WORK / "logs" / f"{tag}.log"
    assert not output.exists() and not log.exists(), tag
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    began, launched = awake(), utc()
    stop = began + cap
    command = native or [str(PYTHON), "-B", str(ROOT / "scripts" / script),
                         str(output), str(stop), *map(str, args)]
    with log.open("x") as stream:
        proc = subprocess.Popen(command, env=environment(), stdout=stream, stderr=subprocess.STDOUT)
    peak, reason, next_disk = 0, None, began + 5
    try:
        while True:
            pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            peak = max(peak, resident(proc.pid))
            now = awake()
            if now >= next_disk:
                next_disk = now + 5
                if shutil.disk_usage(WORK).free < 6 * GIB:
                    reason = "DISK_FLOOR"
            if peak >= 4 * GIB:
                reason = "MEMORY_CAP"
            elif now >= stop:
                reason = "TIME_CAP"
            if reason:
                proc.kill()
                _, state, usage = os.wait4(proc.pid, 0)
                break
            sleep(.25)
    except BaseException:
        proc.kill()
        _, state, usage = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(state)
        raise
    proc.returncode = os.waitstatus_to_exitcode(state)
    peak = max(peak, usage.ru_maxrss)
    raw = read(output) if output.exists() else {}
    status = ("MEMORY_CAP" if peak >= 4 * GIB else reason
              or ("ERROR" if proc.returncode else raw.get("status", "PASS" if native else "ERROR")))
    receipt = dict(tag=tag, status=status, cap_seconds=cap, awake_seconds=round(awake()-began, 3),
                   cpu_seconds=round(usage.ru_utime+usage.ru_stime, 3), peak_rss_bytes=peak,
                   started_utc=launched, ended_utc=utc(), reaped=True, exit=proc.returncode,
                   free_plus_inactive_bytes=launch["free_plus_inactive_bytes"],
                   free_disk_bytes=launch["disk_free_bytes"], output=pin(output) if output.exists() else None,
                   sat=raw.get("sat"), build_seconds=raw.get("build_seconds"),
                   initial_cnf=raw.get("initial_cnf"))
    write(record, receipt)
    print(tag, status, receipt["awake_seconds"], receipt["cpu_seconds"], flush=True)
    if status in {"ERROR", "DISK_FLOOR"}:
        raise RuntimeError(f"{tag}: {status}\n{log.read_text()[-2500:]}")
    return receipt, raw


def interrupt(_signum, _frame):
    raise InterruptedError("Controller terminated")


signal.signal(signal.SIGTERM, interrupt)
