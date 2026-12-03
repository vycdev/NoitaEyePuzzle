"""Artifact paths and canonical encodings shared by W109's three processes."""

from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W109"
GENERATED = ROOT / "generated/work_W109"
ORDER = 83
DISCLOSED = 144
TOTAL = 192


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(value):
    return sha256(canonical(value)).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def write_json(path, value):
    with path.open("xb") as handle:
        handle.write(canonical(value) + b"\n")
