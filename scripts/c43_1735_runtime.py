"""Task-local clock and one guarded worker for the 43-card practice comparison."""
from datetime import datetime
import os
from pathlib import Path
import subprocess
import sys
from time import sleep

import ld1719_runtime as ladder
from ft1578_runtime import Child, ROOT, awake, free_disk, pin, read, utc, verify, write

WORK = ROOT / "generated/menu43_600_1735"
OUT = ROOT / "results/menu43_600_1735_20261124"
TMP = WORK / "tmp"
RUNS = WORK / "runs"
GUARD = TMP / "memory.dylib"
ROWS = TMP / "rows.dylib"
START = OUT / "START.json"
HISTORY = ROOT / "results/bracket43_1726_20261124"
PROTOCOL = HISTORY / "FREEZE.json"
END_RESERVE = 240
CODE = tuple(ROOT / "scripts" / f"c43_1735_{part}.py" for part in (
    "runtime", "exec", "inputs", "precheck", "menu", "run",
))


def setup():
    ladder.OUT, ladder.WORK, ladder.TMP, ladder.RUNS = OUT, WORK, TMP, RUNS
    ladder.START = START
    ladder.PACKETS, ladder.EVALUATOR = WORK / "packets", WORK / "evaluator"
    ladder.setup()


def start():
    setup()
    if not START.exists():
        start_utc = "2026-11-24T16:22:50+00:00"
        elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(start_utc)).total_seconds()
        write(START, dict(start_utc=start_utc, start_awake=awake() - elapsed,
                          hard_awake_seconds=14400, clock="CLOCK_UPTIME_RAW",
                          utc_to_awake="Mapped from the first UTC shell check on the always-awake host"))


def checkpoint(name, **fields):
    now = awake()
    data = dict(utc=utc(), awake_seconds=round(now - read(START)["start_awake"], 3),
                remaining_awake_seconds=round(ladder.hard_end() - now, 3), **fields)
    write(OUT / f"{name}.json", data)
    print(name, data.get("status"), data["awake_seconds"], flush=True)
    return data


def begin(stage, cap=None):
    end = ladder.hard_end() - END_RESERVE
    if cap is not None:
        end = min(end, read(START)["start_awake"] + cap)
    assert awake() < end
    checkpoint(f"STAGE{stage}_START", status="RUNNING", deadline_awake=end, free_bytes=free_disk())
    return end


def output(label):
    return RUNS / f"{label}.json"


def at(spec):
    return ROOT / verify(spec)["path"]


def launch(entry, args, label, cap, end):
    if end - awake() < cap + 0.7:
        raise TimeoutError(f"{label} requires {cap:.1f} awake seconds, {end-awake():.1f} remain")
    log = TMP / f"{label}-{int(awake()*1000)}.log"
    mapped = "ld1719_worker.py" if entry in ("sp1710_worker.py", "hf1715_worker.py") else entry
    child = Child("c43_1735_exec.py",
                  lambda t: (mapped, *(args(t) if callable(args) else args)), log, cap)
    try:
        while child.poll("threads" if child.peak_threads > 1 else None) is None:
            sleep(.25)
    finally:
        if child.result is None:
            child.poll("interrupted")
        result = child.result | dict(label=label, entry=mapped, log=pin(log))
        if result["returncode"] in (85, 86) and result["watchdog"] is None:
            result["watchdog"] = "memory" if result["returncode"] == 86 else "guard"
        write(log.with_suffix(".timing.json"), result)
        print(label, result["returncode"], result["watchdog"], result["awake_seconds"], flush=True)
    return result


def check(timing):
    if not ladder.good(timing):
        raise RuntimeError(f"Worker failed: {timing}")


def bind():
    import ld1719_packets as packets
    import ld1719_pipeline as pipeline

    packets.TMP, packets.PACKETS, packets.EVALUATOR = TMP, ladder.PACKETS, ladder.EVALUATOR
    packets.launch = pipeline.launch = launch
    pipeline.output = output
    caps = pipeline.bind()
    old = read(PROTOCOL)["budgets"]
    # The parent also records scope information in the 720-letter protocol.
    assert all(old[key] == value for key, value in caps.items()), (caps, old)
    assert caps["workers"] == 1 and caps["child_rss_bytes"] == 5 << 30
    return caps


def compile_library(command, options, source, target, end):
    assert awake() < end and free_disk()
    obj = target.with_suffix(".o")
    subprocess.run([command, *options, "-c", ROOT / "scripts" / source, "-o", obj],
                   check=True, timeout=45)
    subprocess.run([command, "-dynamiclib", obj, "-o", target], check=True, timeout=45)


def compile_guard(end):
    compile_library("/usr/bin/clang", ("-O2",), "lp1722_memory.c", GUARD, end)


def compile_rows(end):
    compile_library("/usr/bin/clang++", ("-O3", "-std=c++17"), "c57_1732_rows.cpp", ROWS, end)
