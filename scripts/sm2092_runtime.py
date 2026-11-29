"""Clock, scratch paths, and frozen dependency lookup for step 2092."""

from pathlib import Path

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, write

OUT = ROOT / "results/secondmove_2092_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
ARCHIVE = ROOT / "results/twomoverrepair_2087_20261129"
PROGRAM = BUILD / "sm2092-v1"
SEED = "step-2092/2026-11-29/sm2092-v1"


def check(end):
    if awake() >= end:
        raise TimeoutError("Step 2092 reached its measured awake deadline")


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["awake_start"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status", ""), row["awake_s"], flush=True)
    return row


def begin(stage, reserve=180):
    start = read(OUT / "START.json")
    end = start["awake_start"] + start["hard_awake_s"] - reserve
    check(end)
    checkpoint(f"{stage}_START", status="RUNNING", deadline_awake=end, free_bytes=free_disk())
    return end


def program_pins():
    return {Path(row["path"]).name: row for row in read(ARCHIVE / "PROTOCOL.json")["pins"]
            if Path(row["path"]).parent == ARCHIVE.relative_to(ROOT) / "generated/build"}


def manifest(paths):
    return [pin(path) for path in sorted(paths)]
