"""Workspace and awake clock for the first-glyph puzzle test."""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/frametest_2105_20261130"
WORK = OUT / "generated"
FOUNDATION = ROOT / "results/foundation_2101_20261129"
LAYOUT = ROOT / "results/windowlegal_2011_20261128/EYE_LAYOUT.json"
HEADER = ROOT / "results/headerin_1827_20261126/STAGE0.json"


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as handle:
        json.dump(data, handle, indent=None if path.is_relative_to(WORK) else 2, sort_keys=True)
        handle.write("\n")


def pin(path):
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
            "bytes": len(data), "sha256": sha256(data).hexdigest()}


def awake():
    return clock_gettime(CLOCK_UPTIME_RAW) - read(OUT / "START.json")["uptime_at_start"]


def remaining():
    return read(OUT / "START.json")["hard_awake_s"] - awake()


def checkpoint(name, **data):
    elapsed = awake()
    if remaining() <= 0:
        raise TimeoutError("Three-hour awake budget expired")
    utc = datetime.now(timezone.utc).isoformat()
    write(OUT / f"{name}.json", {"utc": utc, "awake_s": round(elapsed, 3), **data})
    print(f"{name}  {elapsed:.3f} awake s", flush=True)


def begin(name):
    if remaining() <= 90:
        raise TimeoutError(f"Closeout reserve reached before {name}")
    checkpoint(f"{name}_START", status="STARTED")
