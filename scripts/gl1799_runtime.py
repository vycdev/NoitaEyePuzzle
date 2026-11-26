"""Clock and receipts for the single-worker gap-profile puzzle study."""

import subprocess

from ft1578_runtime import ROOT, awake, free_disk, read, utc, write

OUT = ROOT / "results/gaplayout_1799_20261126"
WORK = ROOT / "generated/gaplayout_1799"
CAP_MINUTES = {"A": 45, "B1": 25, "B2": 75, "B3": 40, "B4": 25}


def git(*args, input_bytes=None):
    return subprocess.run(
        ["git", "-c", "pack.threads=1", "-c", "fetch.parallel=1", *args],
        cwd=ROOT, input=input_bytes, capture_output=True, check=True, timeout=60,
    ).stdout


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake=awake(), **fields)
    row["elapsed_seconds"] = round(row["awake"] - read(OUT / "START.json")["start_awake"], 3)
    write(OUT / f"{name}.json", row)
    return row


def deadline(stage):
    start = read(OUT / "START.json")
    limit = start["start_awake"] + start["hard_awake_seconds"]
    before = awake()
    if before >= limit or (stage == "B4" and limit - before < 25 * 60):
        raise TimeoutError(f"Insufficient awake time for {stage}")
    free = free_disk()
    row = read(OUT / f"{stage}_START.json")
    if row is None:
        row = checkpoint(f"{stage}_START", free_bytes=free, hard_remaining_seconds=limit - before)
    stage_start = start["start_awake"] if stage == "A" else row["awake"]
    ceiling = min(limit, stage_start + 60 * CAP_MINUTES[stage])
    check_time(ceiling)
    return ceiling


def check_time(limit):
    if awake() >= limit:
        raise TimeoutError("Stage reached its measured awake limit")
