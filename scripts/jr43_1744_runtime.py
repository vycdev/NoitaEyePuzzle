"""Own JOINTROW's clock, files and single guarded puzzle worker."""
from datetime import datetime
from time import sleep

import rs43_1742_runtime as previous
from rs43_1742_runtime import (
    Child, M43, OLD_WORK, PAST, ROOT, awake, begin, checkpoint, ladder, m43,
    pin, read, utc, verify, write, free_disk,
)

WORK = ROOT / "generated/jointrow43_1744"
OUT = ROOT / "results/jointrow43_1744_20261124"
START = OUT / "START.json"
TMP, RUNS = WORK / "tmp", WORK / "runs"
GUARD, ROWS, SYNTH, JOINT = (TMP / f"{name}.dylib" for name in ("memory", "rows", "synth", "joint"))


def at(spec):
    return ROOT / verify(spec)["path"]


def setup():
    for module in (m43, ladder):
        module.WORK, module.OUT, module.TMP, module.RUNS, module.START = WORK, OUT, TMP, RUNS, START
    ladder.PACKETS, ladder.EVALUATOR, ladder.ASSETS = (WORK / p for p in ("packets", "evaluator", "assets"))
    m43.GUARD, m43.ROWS, m43.launch = GUARD, ROWS, launch
    ladder.setup()
    if not START.exists():
        first = "2026-11-24T20:48:40+00:00"
        elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(first)).total_seconds()
        write(START, dict(start_utc=first, start_awake=awake()-elapsed,
                          hard_awake_seconds=14400, clock="CLOCK_UPTIME_RAW",
                          reconstructed_from_first_utc_check=True))
    return m43.bind()


def launch(entry, args, label, cap, end):
    if end-awake() < cap+0.7:
        raise TimeoutError(f"{label} needs {cap:.1f} awake seconds, {end-awake():.1f} remain")
    log = TMP / f"{label}-{int(awake()*1000)}.log"
    mapped = "ld1719_worker.py" if entry in ("sp1710_worker.py", "hf1715_worker.py") else entry
    child = Child("jr43_1744_exec.py", lambda t: (mapped, *(args(t) if callable(args) else args)),
                  log, cap)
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
