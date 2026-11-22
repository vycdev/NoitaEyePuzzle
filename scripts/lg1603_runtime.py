"""Measured-awake, single-worker harness for the synthetic ending comparison."""

from datetime import datetime, timezone
import os
from pathlib import Path
import resource
import subprocess
from time import sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write
from gp1581_runtime import pin, same_bytes
import gp1581_runtime
from wd1579_run import resident

WORK = ROOT / "generated/lg1603"
OUT = ROOT / "results/legalfirst29_1603_20261122"
OLD = ROOT / "results/w4gate960b_1601_20261122"
OLD_WORK = ROOT / "generated/sg1601"
ASSETS = ROOT / "generated/sf1593/assets"
ROOTS = ("EN0", "FI1", "FI0", "EN1")
CELLS = tuple(f"W4-29-{root}-floor{suffix}" for root in ROOTS for suffix in ("", "-shuffle"))
WALL_START = datetime.fromisoformat("2026-11-22T09:21:20+00:00")
LIMIT = 12600
RESERVE = 240


def resources():
    gp1581_runtime.WORK = WORK
    info = gp1581_runtime.resources()
    if info["disk_free_bytes"] < 6 * GIB:
        raise OSError("Below 6 GiB free disk")
    return info


def start():
    if not (OUT / "START.json").exists():
        stamp = awake()
        elapsed = (datetime.now(timezone.utc) - WALL_START).total_seconds()
        write(OUT / "START.json", dict(utc=WALL_START.isoformat(), sampled_utc=utc(),
                                       start_awake=stamp-elapsed, hard_awake_seconds=LIMIT,
                                       initial_resources=dict(disk_free_bytes=135200000*1024,
                                           vm_page_bytes=16384, vm_pages=dict(free=90816, inactive=826215),
                                           free_plus_inactive_bytes=(90816+826215)*16384),
                                       resources_at_awake_anchor=resources()))


def end():
    return read(OUT / "START.json")["start_awake"] + LIMIT


def checkpoint(name, **kwargs):
    now = awake()
    row = dict(utc=utc(), elapsed_awake_s=round(now-end()+LIMIT, 3),
               remaining_awake_s=round(end()-now, 3), **kwargs)
    write(OUT / f"{name}.json", row)
    print(name, row["elapsed_awake_s"], row.get("status", ""), flush=True)
    return row


def before(stage):
    assert awake() < end() - RESERVE, "Research time exhausted"
    checkpoint(f"STAGE{stage}_START", status="RUNNING", resources=resources())


def paths(cell):
    assert cell in CELLS
    lang = cell.split("-")[2][:2].lower()
    tag = f"practice-{lang}-{cell}-960"
    return lang, tag, OLD_WORK / f"inputs/{tag}.json", OLD_WORK / f"outputs/{tag}-prefix.json"


def verify_commit(path, expected_commit="HEAD"):
    relative = Path(path).relative_to(ROOT)
    frozen = subprocess.check_output(["git", "show", f"{expected_commit}:{relative}"], cwd=ROOT)
    assert path.read_bytes() == frozen, path
    return pin(path)


def environment():
    env = os.environ.copy()
    env.update({key: "1" for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                                      "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")})
    env.update({key: str(WORK / "tmp") for key in ("TMPDIR", "TMP", "TEMP")})
    env.update(PYTHONDONTWRITEBYTECODE="1", XDG_CACHE_HOME=str(WORK / "cache"),
               PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"), MallocSpaceEfficient="1")
    return env


def configure_worker():
    import ctypes

    os.environ.update(environment())
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def timed(label, cap, script, *args, no_witness_limit=None):
    launch = resources()
    stamp = awake()
    stop = min(end()-RESERVE, stamp+cap)
    assert stop > stamp
    output = WORK / f"outputs/{label}.json"
    log = WORK / f"logs/{label}.log"
    assert not output.exists() and not log.exists(), label
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    started_utc = utc()
    with log.open("x") as stream:
        proc = subprocess.Popen([str(PYTHON), "-B", str(ROOT / "scripts" / script),
                                 str(output), str(stop), *map(str, args)], stdout=stream,
                                stderr=subprocess.STDOUT, env=environment())
    peak, watchdog = 0, None
    try:
        while True:
            pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            peak = max(peak, resident(proc.pid))
            now = awake()
            watchdog = "MEMORY_CAP" if peak >= 4*GIB else "TIME_CAP" if now >= stop else None
            if no_witness_limit is not None and now >= stamp + no_witness_limit:
                seen = output.exists() and read(output).get("endings_found", 0)
                if not seen and watchdog is None:
                    watchdog = "TIME_CAP"
                no_witness_limit = None
            if watchdog:
                proc.kill()
                _, state, usage = os.wait4(proc.pid, 0)
                break
            sleep(.25)
    except BaseException:
        proc.kill()
        _, state, usage = os.wait4(proc.pid, 0)
        raise
    finally:
        proc.returncode = os.waitstatus_to_exitcode(state)
        peak = max(peak, usage.ru_maxrss)
        raw = read(output) if output.exists() else {}
        status = ("MEMORY_CAP" if peak >= 4*GIB else watchdog
                  or ("ERROR" if proc.returncode else raw.get("status", "ERROR")))
        result = checkpoint(f"RUN_{label}", status=status, started_utc=started_utc,
                            cap_seconds=cap, seconds=round(awake()-stamp, 3),
                            cpu_seconds=round(usage.ru_utime+usage.ru_stime, 3),
                            peak_rss_bytes=peak, resources=launch, reaped=True,
                            exit=proc.returncode, output=pin(output) if output.exists() else None)
    if status == "ERROR":
        raise RuntimeError(f"{label} failed\n{log.read_text()[-3500:]}")
    return result, raw


def old_pins():
    return {str(path.relative_to(ROOT)): verify_commit(path, "913517f16") for path in
            (OLD / "SEAL.json", OLD / "STAGE3.json", OLD / "PLAN.md",
             ROOT / "results/steerfour29_1593_20261122/PLAN.md")}


def assert_pin(path, expected):
    assert same_bytes(pin(path), expected), path
