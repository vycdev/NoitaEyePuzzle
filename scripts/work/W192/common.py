"""The W192 inputs, artifact paths, and elapsed CPU guard."""

import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W192"
BULK = ROOT / "generated/work_W192"
W173 = ROOT / "scripts/work/W173"
MENU = ((16, 19), (17, 18), (18, 17), (19, 16))
LENGTHS = (35, 37)
SEED = 19220261203
sys.path.insert(0, str(W173))

import placement


def load_native():
    placement.BULK = BULK
    return placement.load_native()


def read(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def write(name, result):
    placement.write(RESULTS / f"{name}.json", result)


def digest(value):
    payload = json.dumps(value, separators=(",", ":"), sort_keys=True).encode()
    return hashlib.sha256(payload).hexdigest()


def guard(deadline, detail="CPU cap"):
    left = deadline - time.process_time()
    if left <= 0:
        raise TimeoutError(detail)
    return left
