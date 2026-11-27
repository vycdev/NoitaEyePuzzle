"""Task-local awake-time limits, receipts, and seed derivation."""

from hashlib import sha256
from pathlib import Path
from shutil import disk_usage
import subprocess

from ft1578_runtime import awake, environment, pin, read, utc, write

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/sepeye_1944_20261127"
WORK = OUT / "generated"
START = OUT / "START.json"
EYE_PATH = ROOT / "data/derived/trigrams.csv"
FRAME_PATH = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
GEOMETRY_PATH = ROOT / "results/softties_1933_20261127/EYE.json"
TRIM_PATH = ROOT / "results/softties_1933_20261127/TRIM_RULE.json"
LOWFLOOR = ROOT / "results/lowfloor_1929_20261127/FREEZE.json"
OLD_SEPARATOR = ROOT / "results/recoverafter_1941_20261127/FREEZE.json"
LAWS = ("Separator16", "Separator32", "L1249", "W4")
N = 83
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PRACTICE_PER_LAW = 40
NULLS_PER_PANEL = 40
EYE_NULLS = 256
TRIM = 4


def start_stage(index):
    elapsed = awake() - read(START)["awake_origin"]
    cap = read(START)["stage_caps_seconds"][index] if index < 4 else 900
    free = disk_usage(ROOT).free
    if free < 6 * 2**30:
        raise OSError(f"Only {free} bytes free, below 6 GiB")
    if elapsed >= 10800:
        raise TimeoutError("Hard awake-time limit")
    # Intake's clock began at the original disk check.
    end = min(10800, cap if index == 0 else elapsed + cap)
    if elapsed >= end:
        raise TimeoutError(f"Stage {index} awake-time limit")
    checkpoint(f"STAGE{index}_START", free_bytes=free, deadline_awake_seconds=end)
    return end


def tick(end):
    elapsed = awake() - read(START)["awake_origin"]
    if elapsed >= end:
        raise TimeoutError(f"Stage awake-time limit at {elapsed:.3f}s")
    return elapsed


def checkpoint(label, **fields):
    elapsed = awake() - read(START)["awake_origin"]
    record = dict(utc=utc(), awake_seconds=round(elapsed, 3), **fields)
    write(OUT / f"{label}.json", record)
    print(f"{label} {fields.get('status', '')} {elapsed:.3f}s", flush=True)
    return record


def seed(scope):
    return int.from_bytes(sha256(f"SEPEYE1944/v1/{scope}".encode()).digest()[:8], "big")


def git(*args, timeout=45):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT,
                                   timeout=timeout)


def setup():
    environment(WORK / "tmp")
