"""Paths, serialization and declared constants for W168."""

import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GENERATED = ROOT / "generated/work_W168"
RESULTS = ROOT / "results/work/W168"
NOTE = ROOT / "notes/work/WORK_W168.md"
BOOK = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
WIDTHS = {letter: 3 if letter in "ABCDEFGHIJ" else 2 for letter in LETTERS}
LABELS = tuple(range(83))
RESERVES = 19
RATE = 0.12
TOLERANCE = 0.04
PACKETS = 24


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
    temporary.replace(path)


def density_target(lengths):
    total = sum(lengths)
    return RATE * (total - len(lengths)) / ((1 + RATE) * total)


def classify(fit, holdout):
    if fit["status"] != "complete":
        return {"status": "UNKNOWN", "qualified": False}
    selected = set(fit["forced"])
    lengths = [len(body) for body in holdout]
    hits = [sum(label in selected for label in body) for body in holdout]
    density = sum(hits) / sum(lengths)
    target = density_target(lengths)
    in_band = abs(density - target) <= TOLERANCE
    size_and_density = bool(fit["solutions"] and len(selected) >= 16 and in_band)
    return {
        "status": "complete",
        "lengths": lengths,
        "hits": hits,
        "density": density,
        "target": target,
        "density_pass": in_band,
        "without_context_veto": size_and_density,
        "qualified": size_and_density and fit["context_witness"] is None,
    }
