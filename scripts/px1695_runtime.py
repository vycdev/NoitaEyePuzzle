"""Awake checkpoints and one owned worker for step 1695."""
from itertools import chain
import os
from pathlib import Path
import shutil
from time import sleep

from ft1578_runtime import Child, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from ss1686_run import committed, seal

WORK = ROOT / "generated/prefixrepair43_1695"
OUT = ROOT / "results/prefixrepair43_1695_20261123"
PRIOR = ROOT / "results/smoothseed43_1691_20261123"
TMP = WORK / "tmp"
ASSETS = WORK / "assets"
INPUTS = WORK / "solver/inputs"
RUNS = WORK / "solver/runs"
EVALUATOR = WORK / "evaluator"
NATIVE = ASSETS / "native_round"
TIMER = ASSETS / "deadline.dylib"
REPAIR = ASSETS / "prefixrepair"
STOCK = ROOT / "results/split43_1665_20261123/FREEZE.json"
HARD_SECONDS = 12600
CLOSEOUT = 180


def setup():
    for path in (TMP, ASSETS, INPUTS, RUNS, EVALUATOR, WORK / "sources", OUT):
        path.mkdir(parents=True, exist_ok=True)
    EVALUATOR.chmod(0o700)
    environment(TMP)
    interruptible()
    start = OUT / "START.json"
    if not start.exists():
        write(start, dict(start_utc="2026-11-23T13:57:39.122587+00:00",
                          start_awake=965172.287450208, hard_awake_seconds=HARD_SECONDS,
                          initial_free_bytes=free_disk(), child_limit_gib=5, worker_threads=1))


def hard_end():
    return read(OUT / "START.json")["start_awake"] + HARD_SECONDS


def checkpoint(name, **fields):
    remaining = hard_end() - awake()
    row = dict(utc=utc(), awake_seconds=round(HARD_SECONDS - remaining, 3),
               remaining_awake_seconds=round(remaining, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def boundary(stage):
    end = hard_end() - CLOSEOUT
    checkpoint(stage + "_START", status="RUNNING", free_bytes=free_disk(), deadline_awake=end)
    if awake() >= end:
        raise TimeoutError(f"{stage} has no awake time before closeout")
    return end


def inputs(tag):
    return INPUTS / f"{tag}.packet.json", INPUTS / f"{tag}.root.json"


def copy(spec, target):
    source = ROOT / verify(spec)["path"]
    shutil.copy2(source, target)
    return verify(spec, target)


def child(entry, args, label, cap, directory=TMP):
    if cap < 2:
        raise TimeoutError(f"No awake time for {label}")
    log = directory / f"{label}-{int(awake()*1000)}.log"
    worker = Child(entry, args, log, cap)
    try:
        while worker.poll("threads" if worker.peak_threads > 1 else None) is None:
            sleep(.30)
    finally:
        if worker.result is None:
            worker.poll("interrupted")
        timing = worker.result | dict(label=label, log=pin(log))
        write(log.with_suffix(".timing.json"), timing)
        print(label, timing["returncode"], round(timing["awake_seconds"], 2), timing["watchdog"], flush=True)
    return timing


def external(command, label, cap, directory=TMP):
    return child("px1695_runtime.py", ("exec", *command), label, cap, directory)


def success(timing):
    if timing["returncode"] or timing["watchdog"]:
        raise RuntimeError(f"Child failed. See {timing['log']['path']}")


def timings():
    return [read(path) for path in sorted(chain(TMP.glob("*.timing.json"), RUNS.glob("*/*.timing.json")))]


if __name__ == "__main__":
    import sys

    mode, executable, *args = sys.argv[1:]
    assert mode == "exec"
    executable = shutil.which(executable)
    assert executable
    os.execv(executable, [executable, *args])
