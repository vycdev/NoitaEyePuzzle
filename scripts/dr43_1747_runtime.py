"""Time, isolate and reap the single DEFERROW practice worker."""
from datetime import datetime
from time import sleep

from ft1578_runtime import Child, ROOT, awake, free_disk, pin, read, utc, verify, write
import c43_1735_runtime as m43
import ld1719_runtime as ladder

WORK = ROOT / "generated/deferrow43_1747"
OUT = ROOT / "results/deferrow43_1747_20261124"
START = OUT / "START.json"
TMP, RUNS = WORK / "tmp", WORK / "runs"
GUARD, ROWS, NATIVE = (TMP / f"{name}.dylib" for name in ("memory", "rows", "deferrow"))
JOINT = ROOT / "results/jointrow43_1744_20261124"
M43 = ROOT / "results/menu43_600_1735_20261124/MENU_RULE_M43.json"


def setup():
    for module in (m43, ladder):
        module.WORK, module.OUT, module.TMP, module.RUNS, module.START = WORK, OUT, TMP, RUNS, START
    ladder.PACKETS, ladder.EVALUATOR, ladder.ASSETS = (WORK / name for name in (
        "packets", "evaluator", "assets"))
    m43.GUARD, m43.ROWS, m43.launch = GUARD, ROWS, launch
    ladder.setup()
    if not START.exists():
        first = "2026-11-24T21:24:04+00:00"
        elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(first)).total_seconds()
        write(START, dict(start_utc=first, start_awake=awake()-elapsed,
                          hard_awake_seconds=12600, clock="CLOCK_UPTIME_RAW",
                          basis="First UTC shell check, mapped to the always-awake Mac clock"))


def at(spec):
    return ROOT / verify(spec)["path"]


def launch(entry, args, label, cap, end):
    if end - awake() < cap + 0.7:
        raise TimeoutError(f"{label}: {cap:.1f} seconds required before the stage deadline")
    log = TMP / f"{label}-{int(awake()*1000)}.log"
    mapped = "ld1719_worker.py" if entry in ("sp1710_worker.py", "hf1715_worker.py") else entry
    child = Child("dr43_1747_exec.py", lambda t: (mapped, *(args(t) if callable(args) else args)),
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
