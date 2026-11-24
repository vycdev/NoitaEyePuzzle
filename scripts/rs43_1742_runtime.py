"""Isolate ROWSYNTH files and supervise one guarded puzzle worker."""
from datetime import datetime
from pathlib import Path
from time import sleep

import c43_1735_runtime as m43
import ld1719_runtime as ladder
from ft1578_runtime import Child, ROOT, awake, free_disk, pin, read, utc, verify, write

WORK = ROOT / "generated/rowsynth43_1742"
OUT = ROOT / "results/rowsynth43_1742_20261124"
TMP = WORK / "tmp"
RUNS = WORK / "runs"
GUARD = TMP / "memory.dylib"
ROWS = TMP / "rows.dylib"
SYNTH = TMP / "synth.dylib"
START = OUT / "START.json"
PAST = ROOT / "results/menu43_600_1735_20261124"
OLD_WORK = ROOT / "generated/menu43_600_1735"
M43 = PAST / "MENU_RULE_M43.json"


def setup():
    for module in (m43, ladder):
        module.WORK, module.OUT, module.TMP, module.RUNS, module.START = WORK, OUT, TMP, RUNS, START
    ladder.PACKETS, ladder.EVALUATOR = WORK / "packets", WORK / "evaluator"
    m43.GUARD, m43.ROWS, m43.launch = GUARD, ROWS, launch
    ladder.setup()
    if not START.exists():
        now = awake()
        first_utc = "2026-11-24T20:23:07+00:00"
        elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(first_utc)).total_seconds()
        write(START, dict(start_utc=first_utc, start_awake=now-elapsed, hard_awake_seconds=14400,
                          clock="CLOCK_UPTIME_RAW", reconstructed_from_first_utc_check=True))
    return m43.bind()


def launch(entry, args, label, cap, end):
    if end - awake() < cap + 0.7:
        raise TimeoutError(f"{label} needs {cap:.1f} awake seconds, {end-awake():.1f} remain")
    log = TMP / f"{label}-{int(awake()*1000)}.log"
    mapped = "ld1719_worker.py" if entry in ("sp1710_worker.py", "hf1715_worker.py") else entry
    child = Child("rs43_1742_exec.py",
                  lambda t: (mapped, *(args(t) if callable(args) else args)), log, cap)
    try:
        while child.poll("threads" if child.peak_threads > 1 else None) is None:
            sleep(.25)
    finally:
        if child.result is None:
            child.poll("interrupted")
        timing = child.result | dict(label=label, entry=mapped, log=pin(log))
        if timing["returncode"] in (85, 86) and timing["watchdog"] is None:
            timing["watchdog"] = "memory" if timing["returncode"] == 86 else "guard"
        write(log.with_suffix(".timing.json"), timing)
        print(label, timing["returncode"], timing["watchdog"], timing["awake_seconds"], flush=True)
    return timing


def at(spec):
    return ROOT / verify(spec)["path"]


def recorded_path(path):
    return Path(path).relative_to(ROOT)


def checkpoint(name, **fields):
    return m43.checkpoint(name, **fields)


def begin(number, deadline=None):
    return ladder.stage(number, deadline)
