"""Shared definitions and artifact helpers for W219."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NOTE = ROOT / "notes/work/WORK_W219.md"
GENERATED = ROOT / "generated/work_W219"
RESULTS = ROOT / "results/work/W219"
for previous in ("W104", "W149", "W067"):
    sys.path.append(str(HERE.parent / previous))

from common import GROUPS, LENGTHS, SIZES  # W104

ARMS = ("plant", "swap", "rotation")
PAIRS = ((0, 3), (4, 9), (10, 17), (18, 27))
ENDPOINTS = frozenset(i for pair in PAIRS for i in pair)
WINDOW_TRIPLETS = PAIRS[-1][-1] + 1
CASES = 24


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def load(path):
    return json.loads(path.read_bytes())


def save(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, sort_keys=True, separators=(",", ":"))
        stream.write("\n")


def record(path):
    payload = path.read_bytes()
    return {"bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}


def checked(path, expected):
    if record(path) != expected:
        raise ValueError(f"Hash mismatch: {path}")
    return load(path)


def triplets(body, phase):
    return [tuple(body[start:start + 3]) for start in range(phase, len(body) - 2, 3)]


def queries(arms, phase, pairs=PAIRS):
    return [tuple(triples[left:right + 1]) for arm in ARMS for body in arms[arm]
            for triples in [triplets(body, phase)] for left, right in pairs]


def source_manifest():
    sources = sorted(HERE.glob("*.py"))
    for previous, names in {
        "W104": ("common", "generate", "opaque", "grade", "weighted", "predict", "phase_certify", "select"),
        "W149": ("model", "run", "audit", "counterfactual", "projection_replay", "replay"),
        "W067": ("experiment", "sat_search"),
    }.items():
        sources.extend(HERE.parent / previous / f"{name}.py" for name in names)
    return {str(path.relative_to(ROOT)): record(path) for path in sources}


def inputs():
    manifest = load(RESULTS / "inputs.json")
    assert record(GENERATED / "protocol.md") == manifest["protocol"]
    for path, digest in manifest["sources"].items():
        assert record(ROOT / path) == digest, path
    return manifest["files"]
