"""Shared paths and immutable receipts for the synthetic W104 packet test."""

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "scripts/work/W104"
W067 = ROOT / "scripts/work/W067"
GENERATED = ROOT / "generated/work_W104"
RESULTS = ROOT / "results/work/W104"
NOTE = ROOT / "notes/work/WORK_W104.md"
ARMS = ("plant", "swap", "rotation")
GROUPS = ((0, 1, 6), (2, 3, 7), (4, 5, 8))
PACKETS = 16
BUDGET = 45
MIN_LINKS = 8

sys.path.append(str(W067))
import experiment as prior


SIZES = prior.SIZES
LENGTHS = prior.LENGTHS
load = prior.load_json
save = prior.save_json
digest = prior.digest
utc = prior.utc


def datafile(cohort, stage):
    return GENERATED / f"{cohort}_{stage}.json"


def receipt(cohort, stage):
    return RESULTS / f"{cohort}_{stage}.json"


def record(path):
    return {"sha256": digest(path), "bytes": path.stat().st_size}


def verify(path, expected):
    assert record(path) == expected, path
