"""Task-local files and awake-time checks for the Noita copy panel."""

from datetime import datetime, timezone
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
from shutil import disk_usage
from time import CLOCK_UPTIME_RAW, clock_gettime

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/sharedcycle_2042_20261128"
WORK = OUT / "generated"
N = 83
LAYOUT_FILE = ROOT / "results/windowimply_2013_20261128/FREEZE.json"
LAYOUT_CHECK = ROOT / "results/fixsize_2041_20261128/STAGE0.json"
BOOK_FILE = ROOT / "results/tiesize_2034_20261128/FREEZE.json"
EYE_PACKET = ROOT / "results/windowlegal_2011_20261128/EYE_WINDOWS.json"
EYE_RECEIPT = ROOT / "results/windowlegal_2011_20261128/EYE_ACCESS.json"


def read(path):
    return json.loads(path.read_bytes())


def write(path, value, *, compact=False):
    temporary = WORK / (path.name + ".tmp")
    with temporary.open("x") as stream:
        json.dump(value, stream, indent=None if compact else 2, sort_keys=True)
        stream.write("\n")
    temporary.replace(path)


def pin(path):
    data = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(data), sha256=sha256(data).hexdigest())


def verify(spec):
    assert pin(ROOT / spec["path"]) == spec, spec["path"]


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


@cache
def start():
    return read(OUT / "START.json")


def tick(reserve=0):
    elapsed = clock_gettime(CLOCK_UPTIME_RAW) - start()["awake_origin"]
    if not 0 <= elapsed < start()["awake_limit_s"] - reserve:
        raise TimeoutError(f"Step 2042 measured awake time {elapsed:.3f} s")
    return elapsed


def check_disk():
    free = disk_usage(ROOT).free
    if free < 6 * 2**30:
        raise OSError(f"Only {free} bytes free. Children require 6 GiB.")
    return free


def checkpoint(name, **data):
    path = OUT / f"{name}.json"
    if path.exists():
        raise FileExistsError(path)
    row = dict(utc=datetime.now(timezone.utc).isoformat(), awake_s=round(tick(), 3), **data)
    write(path, row)
    print(name, row.get("status", ""), row["awake_s"], flush=True)
    return row


def seed(label):
    return int.from_bytes(sha256(f"SHAREDCYCLE2042/v1/{label}".encode()).digest()[:8], "big")
