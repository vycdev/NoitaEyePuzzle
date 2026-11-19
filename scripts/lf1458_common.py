"""Shared paths and guarded process launches for the synthetic layout exercise."""
import datetime
import time
from pathlib import Path

import rv1454_common as guard
from lb1394_common import ROOT, awake, load, pin, verify_pin, write

WORK = ROOT / "generated/lf1458"
OUT = ROOT / "results/layoutfam_1458_20261119"
ASSETS = WORK / "assets"
PACKETS = WORK / "packets"
ANSWERS = WORK / "answers"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
START_UTC = "2026-11-19T07:11:26+00:00"
LIMIT = 10800
OPENED = ("en0", "en1", "fi0", "fi1")
IN = ("family_en0", "family_fi0")
OFF = ("random_en0", "random_fi0")
NULL = "null_en0"
CASES = (*OPENED, *IN, *OFF, NULL)
HISTORY = ROOT / "results/freshgate716c_1412_20261118"
RDPINS = ROOT / "results/readers716_1452_20261119/STAGE0_PINS.json"
RSPINS = ROOT / "results/readsat_1455_20261119/STAGE0.json"
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")


def setup():
    guard.WORK, guard.OUT, guard.ASSETS = WORK, OUT, ASSETS
    guard.START, guard.LIMIT = OUT / "START.json", LIMIT
    guard.setup()
    if not guard.START.exists():
        lag = (datetime.datetime.now(datetime.timezone.utc) -
               datetime.datetime.fromisoformat(START_UTC)).total_seconds()
        write(guard.START, dict(utc=START_UTC, awake_clock=awake()-lag,
                               clock="CLOCK_UPTIME_RAW", initial_df="96 GiB",
                               first_exact_free_bytes=guard.disk(), cap_seconds=LIMIT))


def checkpoint(name, **fields):
    return guard.checkpoint(name, **fields)


def succeeded(command, directory, cap):
    result = guard.child(command, directory, cap)
    if result["returncode"] or result["watchdog"]:
        raise RuntimeError(f"Child failed: {result}; see {directory / 'log'}")
    return result
