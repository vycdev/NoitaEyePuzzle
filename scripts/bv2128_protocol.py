"""Task-local paths, clock and frozen range-screen contracts."""
import signal
from pathlib import Path

import eb2125_protocol as prior

from rc2124_protocol import (
    CAP, LANE1, MEMORY, ROOT, awake, check, json_at, pin, read, utc, verified, write,
)

OUT = ROOT / "results/bankvariant_2128_20261130"
WORK = OUT / "generated"
FREEZE = OUT / "FREEZE.json"
PARENT = prior.OUT
FRAMETEST = ROOT / "results/frametest_2105_20261130"
ORDER = PARENT / "BANK_ORDER.json"
RESERVE = 180
RANGES = {"base": ((8, 16),), "V1": ((4, 7), (17, 24)), "V2": ((8, 16),)}
SEED = "bv2128/20261130/controls/v1"
REFUTED, CAPPED, CONSISTENT = prior.OUTCOMES
TOTAL = prior.TOTAL


def environment():
    from unittest.mock import patch

    with patch.object(prior, "WORK", WORK):
        prior.environment()
    signal.signal(signal.SIGTERM, interrupt)


def interrupt(signum, _frame):
    raise InterruptedError(f"Received signal {signum}")


def deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - RESERVE


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    now = awake()
    elapsed = now - start["start_awake"]
    row = dict(utc=utc(), awake_s=round(elapsed, 3),
               remaining_awake_s=round(start["hard_awake_seconds"] - elapsed, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_s"], flush=True)
    return row


def begin(name):
    stop = deadline()
    check(stop)
    checkpoint(f"{name}_START", status="RUNNING", deadline_awake=stop)
    return stop


def verify_parent():
    freeze = json_at(read(PARENT / "FROZEN.json")["freeze"])
    for field in ("archive", "order", "parent_freeze", "sampler", "stage0"):
        verified(freeze[field])
    for spec in freeze["harness"]:
        verified(spec)
    for book in freeze["positive_control"]["books"].values():
        verified(book["file"])
    for spec in freeze["positive_control"]["forms"].values():
        verified(spec, LANE1)
    assert read(ORDER) == prior.frozen_order()
    return prior.verify_archive()


def check_freeze():
    freeze = read(FREEZE)
    for spec in (*freeze["scripts"], *freeze["baselines"], freeze["order"]):
        verified(spec)
    return freeze
