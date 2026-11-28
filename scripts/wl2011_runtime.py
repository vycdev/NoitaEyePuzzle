"""Paths and measured clocks for the bounded shared-advance puzzle check."""
import hashlib
import json
from pathlib import Path
from shutil import disk_usage
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/windowlegal_2011_20261128"
WORK = OUT / "generated"
GEOMETRY = Path("results/softties_1933_20261127/EYE.json")
FRAME = Path("results/commtrim_1761_20261125/PROTOCOL.json")
FRESH = Path("results/joinlow_1966_20261128/FREEZE.json")
EYE_PIN = Path("results/trailer_1960_20261128/EYE_FREEZE.json")
EYE_LAYOUT = OUT / "EYE_LAYOUT.json"
N = 83
CASES = {"EN1": "A", "EN2": "A", "FI1": "A", "FI2": "A",
         "W4-EN1": "W4", "W4-EN2": "W4", "W4-FI1": "W4",
         "L1249-FI1": "L1249", "L1249-FI2": "L1249", "L1249-EN2": "L1249",
         "shuffle-EN1": "shuffle", "shuffle-FI1": "shuffle"}
PREMISES = {"E": 12, "F": 16}
PRACTICE_CAP = 240
EYE_CAP = 1200
EYE_WEAK_CAP = 600
PROBE_CAP = 1200

def read(path):
    return json.loads(path.read_bytes())

def write(path, value):
    pending = path.with_suffix(path.suffix + ".tmp")
    pending.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    pending.replace(path)

def pin(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def seed(label):
    return int.from_bytes(hashlib.sha256(f"WINDOWLEGAL2011/v1/{label}".encode()).digest()[:8], "big")

def awake():
    return clock_gettime(CLOCK_UPTIME_RAW) - read(OUT / "START.json")["awake_origin_conservative"]

def check_clock(reserve=0):
    elapsed = awake()
    if elapsed + reserve >= 12600:
        raise TimeoutError(f"Hard awake cap at {elapsed:.3f}s")
    return elapsed

def check_disk():
    free = disk_usage(ROOT).free
    if free < 6 * 2**30:
        raise OSError(f"Only {free} bytes free, below 6 GiB")
    return free

def receipt(name, **fields):
    row = dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(awake(), 3),
               controller_cpu_seconds=round(process_time(), 6), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row
