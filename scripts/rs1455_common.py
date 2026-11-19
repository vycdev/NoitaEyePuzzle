"""Repository-local timing and pins for the synthetic READSAT practice run."""
from datetime import datetime, timezone
from pathlib import Path
import shutil

import rv1454_common as guard
from sc1409_replay_io import pin, read, write
from sc1409_replay_sat import awake

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/rs1455"
OUT = ROOT / "results/readsat_1455_20261119"
STOCK = WORK / "stock"
ASSETS = WORK / "assets"
PACKETS = WORK / "packets"
ANSWERS = WORK / "answers"
PYTHON = guard.PYTHON
LIMIT = 12_600
START_UTC = "2026-11-19T06:32:23+00:00"
OPENED = ("en0", "en1", "fi0", "fi1")
REPLANTS = ("random_en0", "random_fi0")
CASES = (*OPENED, *REPLANTS, "null_en0", "shuffled")


def setup():
    guard.WORK = WORK
    guard.OUT = OUT
    guard.ASSETS = ASSETS
    guard.START = OUT / "START.json"
    guard.LIMIT = LIMIT
    guard.setup()
    STOCK.mkdir(exist_ok=True)
    if not guard.START.exists():
        utc = datetime.now(timezone.utc)
        conservative_start = awake() - (utc - datetime.fromisoformat(START_UTC)).total_seconds()
        write(guard.START, dict(utc=START_UTC, awake_clock=conservative_start,
                               free_bytes=101_200_000 * 1024, clock="CLOCK_UPTIME_RAW",
                               free_disk_at_clock_alignment=guard.disk(), cap_seconds=LIMIT))


def checkpoint(stage, **fields):
    return guard.checkpoint(stage, **fields)


def checked(path, spec):
    actual = pin(path)
    for field in ("bytes", "sha256"):
        if actual[field] != spec[field]:
            raise ValueError(f"Pin mismatch for {path}: {field}")
    return actual


def copy(source, target, spec):
    shutil.copy2(source, target)
    return checked(target, spec)


def child(command, directory, cap):
    record = guard.child(command, directory, cap)
    if record["returncode"] or record["watchdog"]:
        raise RuntimeError(f"Child failed at {directory}: {record}; see log")
    return record
