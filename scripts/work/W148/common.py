"""Public geometry, serialization and seed helpers for W148."""

import hashlib
import json
from pathlib import Path
import random


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
OUTPUT = ROOT / "results/work/W148"
GENERATED = ROOT / "generated/work_W148"
LABELS = tuple(range(83))
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
COPY_WIDTHS = (25, 28, 31, 34)
TRAIN_BODIES = 7
CASES = 24


def rng_for(*parts):
    name = "/".join(map(str, ("W148", *parts))).encode("utf-8")
    return random.Random(int.from_bytes(hashlib.sha256(name).digest(), "big"))


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        file.write("\n")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def case_directory(experiment, split, case):
    return GENERATED / experiment / split / f"{case:02d}"
