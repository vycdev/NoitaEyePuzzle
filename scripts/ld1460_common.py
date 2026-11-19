"""Timing, paths and input handling for opened synthetic layout comparisons."""
from datetime import datetime, timezone
import os

import lf1458_refute as refuter
import lf1458_run as layout_run
import rv1454_common as guard
from lb1394_common import awake, load, pin, verify_pin, write

ROOT = guard.ROOT
WORK = ROOT / "generated/ld1460"
OUT = ROOT / "results/layoutdec_1460_20261119"
PACKETS = WORK / "packets"
ANSWERS = WORK / "answers"
LF = ROOT / "generated/lf1458"
RS = ROOT / "generated/rs1455"
LF_OUT = ROOT / "results/layoutfam_1458_20261119"
RS_OUT = ROOT / "results/readsat_1455_20261119"
FG_OUT = ROOT / "results/freshgate716c_1412_20261118"
FG = LF / "correction/refill_layout"
ASSETS = LF / "assets"
CLAUSE = ROOT / "scripts/rs1455_solve.py"
START = OUT / "START.json"
PYTHON = guard.PYTHON
LIMIT = 12600
CAP = 1200
START_UTC = "2026-11-19T08:23:18+00:00"


def setup():
    guard.WORK, guard.OUT, guard.START, guard.LIMIT = WORK, OUT, START, LIMIT
    guard.setup()
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    if not START.exists():
        now = datetime.now(timezone.utc)
        write(START, dict(utc=START_UTC, clock="CLOCK_UPTIME_RAW", limit=LIMIT,
                          free_bytes=guard.disk(), awake_clock=awake() -
                          (now - datetime.fromisoformat(START_UTC)).total_seconds()))
    refuter.PACKETS, refuter.ANSWERS, refuter.ASSETS = PACKETS, ANSWERS, ASSETS
    layout_run.PACKETS, layout_run.ASSETS = PACKETS, ASSETS


def check_child(row):
    if row["watchdog"] not in (None, "AWAKE_TIMEOUT") or (row["returncode"] and not row["watchdog"]):
        raise RuntimeError(f"Child failed: {row}")
    return row


def launch_fg(case, readers, budget, directory):
    packet, sites = layout_run.runtime(case, readers, budget, directory)
    return guard.start_child([FG, packet, directory / "native.json", "--reader-layout", sites],
                             directory, budget)


def launch_clause(packet, root, budget, directory, readers=None):
    started = awake()
    args = [PYTHON, "-B", CLAUSE, "solve", "readers_clamped", packet, root,
            directory / "native.json", str(started + budget - 1.5), str(started)]
    if readers is not None:
        sites = directory.parent / "readers.json"
        write(sites, readers)
        args = [PYTHON, "-B", ROOT / "scripts/ld1460_clause.py", *args[3:], sites]
    return guard.start_child(args, directory, budget)
