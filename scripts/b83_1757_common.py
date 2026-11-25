"""Inputs, elapsed time and one-worker execution for the 720-letter study."""

import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from se1731_panel import confirm_pushed, git, publish

OUT = ROOT / "results/blame83_1757_20261125"
WORK = ROOT / "generated/blame83_1757"
INPUT = WORK / "inputs"
ASSETS = WORK / "assets"
LIBRARY = ASSETS / "b83_1757_score.dylib"
SCRIPT = ROOT / "scripts"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
BRACKET = ROOT / "results/bracket83_1749_20261125"
MENU = ROOT / "results/menu83_1756_20261125"
MISSES = ("en1", "fi1", "en0")
SHUFFLES = ("en-shuffle", "fi-shuffle", "open-shuffle720")
REGRESSIONS = ("fi0", "open-en720")
RESERVE = 150
READ_CPU = 1500


def setup():
    environment(WORK / "tmp")
    for path in (INPUT, ASSETS, WORK / "runs"):
        path.mkdir(exist_ok=True)


def left():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    remaining = left()
    record = dict(utc=utc(), awake_seconds=round(read(OUT / "START.json")["hard_awake_seconds"] - remaining, 3),
                  remaining_awake_seconds=round(remaining, 3), **fields)
    write(OUT / f"{name}.json", record)
    print(name, record.get("status"), record["remaining_awake_seconds"], flush=True)
    return record


def begin(stage, **fields):
    if left() <= RESERVE:
        raise TimeoutError("The 3.5-hour awake limit leaves only closeout time")
    checkpoint(f"STAGE{stage}_START", status="RUNNING", free_bytes=free_disk(), **fields)


def validate_dependency(spec):
    path = Path(spec["path"])
    assert not path.is_absolute() and ".." not in path.parts
    assert path.parts[0] in {"data", "results", "scripts", "generated"}
    here = ROOT / path
    if not here.is_file():
        here = LANE1 / path
    verify(spec, here)
    return here


def copied(spec, dest):
    relative = Path(spec["path"])
    assert not relative.is_absolute() and ".." not in relative.parts
    assert all("open-" not in part or "630" not in part.split(".", 1)[0] for part in relative.parts)
    source = LANE1 / relative
    verify(spec, source)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, dest)
    verify(spec, dest)
    return pin(dest)


def archive_receipt(path):
    commit = confirm_pushed(path)
    spec = pin(path)
    verify(spec, LANE1 / path.relative_to(ROOT))
    return read(path), spec, commit


def run_worker(label, args, cap=READ_CPU, memory=5 * GIB, *, deadline=None):
    from sh1727_panel import footprint
    import ctypes

    free_disk()
    end = awake() + left() - RESERVE
    if deadline is not None:
        end = min(end, deadline)
    if awake() >= end:
        raise TimeoutError("No awake time remains for a worker")
    log = WORK / "runs" / f"{label}.log"
    command = [str(ASSETS / "sh1723_footprint"), str(memory), str(cap), sys.executable,
               "-B", str(SCRIPT / "b83_1757_worker.py"), str(memory), *map(str, args)]
    started = awake()
    sample = (ctypes.c_uint64 * 64)()
    peak, count, stopped = 0, 0, False
    with log.open("w") as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    child.returncode = os.waitstatus_to_exitcode(status)
                    break
                measured = footprint(child.pid, sample)
                peak = max(peak, measured)
                count += bool(measured)
                if awake() >= end:
                    stopped = True
                    break
                time.sleep(.5)
        finally:
            if child.returncode is None:
                child.kill()
                _, status, usage = os.wait4(child.pid, 0)
                child.returncode = os.waitstatus_to_exitcode(status)
    code = child.returncode
    confirmed = f"FOOTPRINT_ACTIVE {memory}" in log.read_text().splitlines()
    if stopped:
        verdict = "AWAKE_LIMIT"
    elif not confirmed:
        verdict = "ERROR"
    elif code == 0:
        verdict = "FINISHED"
    elif code in (-signal.SIGXCPU, -signal.SIGPROF):
        verdict = "CPU_CAP"
    elif code == -signal.SIGKILL:
        verdict = "FOOTPRINT_CAP"
    else:
        verdict = "ERROR"
    return dict(status=verdict, returncode=code, log=pin(log), cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
                awake_seconds=round(awake() - started, 6), cap_cpu_seconds=cap, reaped=True,
                footprint_confirmed=confirmed, footprint_limit_bytes=memory,
                peak_sampled_footprint_bytes=peak, footprint_samples=count)


def path(spec):
    local = ROOT / spec["path"]
    verify(spec, local)
    return local


def packet_case(tag):
    index = read(WORK / "intake.json")
    return index["cases"][tag]


def grade(case, key_path):
    from nj1606_common import replay
    from se1736_grade import assess

    packet = read(path(case["packet"]))
    key = read(key_path)
    physical = replay(packet, key, "L1249")
    if "truth" not in case:
        return dict(legal_key=True, physical=physical)
    truth = read(path(case["truth"]))
    result = assess(packet, truth, key)
    assert result["messages"] == physical["messages"] == 9
    return dict(legal_key=True, physical=physical, **result)
