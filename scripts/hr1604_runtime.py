"""Local paths, clocks and single-child accounting for HIDDENREAD29."""

from datetime import datetime
from hashlib import sha256
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import subprocess
from time import sleep

from fm1577_common import GIB, LENGTHS, PYTHON, ROOT, awake, read, utc, write
from wd1579_run import resident

WORK = ROOT / "generated/hr1604"
OUT = ROOT / "results/hiddenread29_1604_20261122"
OLD = ROOT / "generated/wr1580"
REF = ROOT / "results/w4readers29_1580_20261122"
FULL = ROOT / "results/w4freeread29_1587_20261122"
COORD = ROOT / "results/w4layout29_1585_20261122"
ASSETS = WORK / "assets"
PLANTS = ("fi0", "fi1", "en0", "en1")
CUTS = {960: (92, 95, 110, 94, 127, 115, 110, 111, 106),
        899: (86, 89, 103, 88, 119, 108, 103, 104, 99)}
SHUFFLE_SEED = 1604500
LIMIT, RESERVE = 12_600, 240
REFUTE_CAP, FIRST_CAP, SECOND_CAP, ENDING_CAP = 50, 240, 900, 900
UNSAT = {"UNSAT", "UNSAT_ROOT"}


def setup():
    for leaf in ("assets", "cache", "logs", "packets", "runs", "tmp"):
        (WORK / leaf).mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)


def resources():
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError("Free disk below 6 GiB")
    vm = subprocess.check_output(["vm_stat"], text=True)
    page_size = int(re.search(r"page size of (\d+)", vm)[1])
    pages = {kind: int(re.search(rf"^Pages {kind}:\s+(\d+)", vm, re.M)[1])
             for kind in ("free", "inactive")}
    return dict(disk_free_bytes=free, vm_page_bytes=page_size, pages=pages,
                free_plus_inactive_bytes=page_size * sum(pages.values()))


def start():
    stamp = awake()
    start_utc = "2026-11-22T10:06:21+00:00"
    recorded = read(OUT / "START.json") if (OUT / "START.json").exists() else None
    if recorded is not None:
        return
    sampled_utc = utc()
    alignment = (datetime.fromisoformat(sampled_utc) - datetime.fromisoformat(start_utc)).total_seconds()
    write(OUT / "START.json", dict(start_utc=start_utc, awake_origin=stamp-alignment,
                                   sampled_utc=sampled_utc, clock="CLOCK_UPTIME_RAW",
                                   limit_awake_seconds=LIMIT,
                                   initial=dict(disk_free_bytes=134800000*1024,
                                                pages=dict(free=65399, inactive=855628),
                                                vm_page_bytes=16384,
                                                free_plus_inactive_bytes=(65399+855628)*16384),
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
        raise TimeoutError(f"Closeout reserve reached before {stage}")
    checkpoint(f"{stage}_START", status="RUNNING", resources=resources())


def pin(path):
    path = Path(path)
    label = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    with path.open("rb") as stream:
        digest = sha256()
        while block := stream.read(1024 * 1024):
            digest.update(block)
        size = stream.tell()
    return dict(path=label, bytes=size, sha256=digest.hexdigest())


def checked(path, spec):
    current = pin(path)
    assert all(current[key] == spec[key] for key in ("bytes", "sha256")), path
    return current


def environment():
    env = os.environ.copy()
    env.update({name: str(WORK / "tmp") for name in ("TMPDIR", "TEMP", "TMP")})
    env.update({f"{name}_NUM_THREADS": "1" for name in
                ("OMP", "OPENBLAS", "MKL", "VECLIB_MAXIMUM", "BLIS", "NUMEXPR", "RAYON")})
    env.update(PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1", VECLIB_MAXIMUM_THREADS="1",
               MallocSpaceEfficient="1", XDG_CACHE_HOME=str(WORK / "cache"),
               PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"))
    return env


def timed(tag, cap, command, *args):
    if cap + RESERVE > remaining():
        return dict(status="DEADLINE_NOT_LAUNCHED", tag=tag, cap_seconds=cap), {}
    launch = resources()
    output = WORK / "runs" / f"{tag}.json"
    log = WORK / "logs" / f"{tag}.log"
    assert not output.exists() and not log.exists(), tag
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    began, launched = awake(), utc()
    stop = began + cap
    with log.open("x") as stream:
        proc = subprocess.Popen([str(PYTHON), "-B", str(ROOT / f"scripts/hr1604_{command}.py"),
                                 str(output), str(stop), *map(str, args)],
                                env=environment(), stdout=stream, stderr=subprocess.STDOUT)
    peak, reason, next_disk_sample = 0, None, began + 5
    try:
        while True:
            pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            peak = max(peak, resident(proc.pid))
            now = awake()
            if now >= next_disk_sample:
                next_disk_sample = now + 5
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
              or ("ERROR" if proc.returncode else raw.get("status", "ERROR")))
    receipt = dict(tag=tag, status=status, cap_seconds=cap, awake_seconds=round(awake()-began, 3),
                   cpu_seconds=round(usage.ru_utime+usage.ru_stime, 3), peak_rss_bytes=peak,
                   started_utc=launched, ended_utc=utc(), reaped=True, exit=proc.returncode,
                   free_plus_inactive_bytes=launch["free_plus_inactive_bytes"],
                   free_disk_bytes=launch["disk_free_bytes"], output=pin(output) if output.exists() else None)
    write(WORK / "runs" / f"{tag}.timing.json", receipt)
    if status == "DISK_FLOOR":
        raise OSError(f"{tag}: free disk fell below 6 GiB")
    if status == "ERROR":
        raise RuntimeError(f"{tag} failed\n{log.read_text()[-2500:]}")
    return receipt, raw


def interrupt(_signum, _frame):
    raise InterruptedError("Controller terminated")


signal.signal(signal.SIGTERM, interrupt)
