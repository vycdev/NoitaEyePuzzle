"""Paths, serialization and fixed dimensions for W137."""

import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GENERATED = ROOT / "generated/work_W137"
RESULTS = ROOT / "results/work/W137"
CORPORA = {
    "EN": "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": "data/reference_texts/kalevala_finnish_pg7000.txt",
}
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
STARTS = {"P11": (10, 11), "P18": (11, 10)}
EXCESSES = {"P11": range(2, 5), "P18": range(5, 8)}
ARMS = ("substitution", "insertion", "deletion", "clean", "unrelated")
WARM = 2
CORE = 32
HALO = 8
CONTINUATION = 24
CARRIER = 16
SOURCE_WIDTH = WARM + CORE + CONTINUATION
OUTER = (8, 16)


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def record(path):
    blob = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(blob),
            "sha256": hashlib.sha256(blob).hexdigest()}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, value, compact=False):
    options = {"separators": (",", ":")} if compact else {"indent": 2}
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, sort_keys=True, **options)
        stream.write("\n")
    return record(path)


def no_doubles(values):
    return all(a != b for a, b in zip(values, values[1:]))
