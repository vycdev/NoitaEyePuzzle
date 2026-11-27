"""Shared clocks, paths and synthetic frame for step 1895."""

from datetime import datetime, timezone
from pathlib import Path
from resource import RUSAGE_CHILDREN, RUSAGE_SELF, getrusage
from time import CLOCK_UPTIME_RAW, clock_gettime
import json

from un1893_source import Frame

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "results/unicity_1893_20261127"
OUT = ROOT / "results/uniscale_1895_20261127"
WORK = OUT / "generated"


def read(path):
    return json.loads(path.read_text())


def clock():
    start = read(OUT / "us1895_START.json")
    elapsed = clock_gettime(CLOCK_UPTIME_RAW) - start["start_uptime_raw"]
    remaining = start["awake_cap_seconds"] - elapsed
    if remaining <= 0:
        raise TimeoutError("Step 1895 reached the awake cap")
    return dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                awake_seconds=round(elapsed, 3), remaining_awake_seconds=round(remaining, 3))


def cpu():
    return sum(sum(getrusage(which)[:2]) for which in (RUSAGE_SELF, RUSAGE_CHILDREN))


def checkpoint(stage, **payload):
    path = OUT / f"us1895_{stage}.json"
    scratch = WORK / f"{stage}.tmp"
    scratch.write_text(json.dumps({**clock(), **payload}, indent=2, sort_keys=True,
                                  allow_nan=False) + "\n")
    scratch.replace(path)


def framing():
    """Use the serialized step-1893 toy topology without reopening puzzle glyphs."""
    spec = read(OLD / "un1893_FREEZE.json")["framing"]
    copies = [((i, p + t), (j, q + t))
              for i, p, j, q, size in spec["windows"] for t in range(size)]
    frame = Frame(spec["lengths"], [tuple(fork) for fork in spec["forks"]], copies)
    assert frame.class_count == spec["classes"] and len(frame.nodes) == spec["trie_nodes"]
    return frame
