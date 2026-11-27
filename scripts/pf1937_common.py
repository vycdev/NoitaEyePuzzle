"""Local paths and checkpoints for the step 1937 synthetic W4 run."""

from datetime import datetime, timezone
from pathlib import Path
from subprocess import check_output

from ft1578_runtime import ROOT, awake, environment, free_disk, read, utc, write

OUT = ROOT / "results/prefixfresh_1937_20261127"
WORK = OUT / "generated"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
LANE2 = ROOT.parent / "NoitaEyePuzzle-lane2"
PREVIOUS = ROOT / "results/prefixrel_1936_20261127/generated/inputs"
FR = Path("results/frontiers_1930_20261127")
JM = Path("results/jointmenu_1896_20261127")
FREEZE = "7bd0ba818"
HARD_SECONDS = 14400
CLOSEOUT_SECONDS = 150


def git(*args):
    return check_output(["git", *args], cwd=ROOT)


def initialize():
    environment(WORK / "tmp")
    if not (OUT / "START.json").exists():
        initial = datetime.fromisoformat("2026-11-27T15:29:21+00:00")
        elapsed = (datetime.now(timezone.utc) - initial).total_seconds()
        write(OUT / "START.json", dict(utc=initial.isoformat(), awake_origin=awake() - elapsed,
                                      hard_awake_seconds=HARD_SECONDS, step=1937,
                                      clock="CLOCK_UPTIME_RAW, anchored to initial UTC check",
                                      max_workers=2))


def deadline():
    return read(OUT / "START.json")["awake_origin"] + HARD_SECONDS - CLOSEOUT_SECONDS


def checkpoint(label, status, **fields):
    origin = read(OUT / "START.json")["awake_origin"]
    row = dict(utc=utc(), awake_seconds=round(awake() - origin, 3), status=status, **fields)
    write(OUT / f"{label}.json", row)
    print(label, status, row["awake_seconds"], flush=True)
    return row


def begin(label):
    end = deadline()
    if awake() >= end:
        raise TimeoutError(f"Awake allowance reached before {label}")
    checkpoint(f"{label}_START", "RUNNING", free_bytes=free_disk(), research_deadline=end)
    return end


def folder(label):
    path = WORK / label
    path.mkdir(parents=True, exist_ok=True)
    return path
