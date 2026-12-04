"""Fixed protocol constants and write-once artifact helpers."""

import hashlib
import itertools
import json
import random
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NOTE = ROOT / "notes/work/WORK_W273.md"
OUT = ROOT / "results/work/W273"
BULK = ROOT / "generated/work_W273/scratch"
SOURCES = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
MOD = 83
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
PALETTES = {"EN": frozenset(range(26)) | {29}, "FI": frozenset(range(30))}
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
BODIES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
KEYS = tuple(itertools.product(range(1, MOD), repeat=2))
TRAIN = tuple(range(1, 17))
CALIBRATION = tuple(range(17, 26))
FRESH = (tuple(range(26, 38)), tuple(range(38, 51)))
SEED = 20261203273
PREFIX = 24
CPU_SECONDS = 120
PACKET_DRAWS = 256
SHUFFLE_DRAWS = 10_000
KINDS = ("plant", "histogram", "euler")
TERMS = sum(length - 2 for length in LENGTHS)


def rng_for(*parts):
    return random.Random("|".join(map(str, (SEED, "W273", *parts))))


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def dumps(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            + "\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return {"size": len(raw), "sha256": digest(raw)}


def write(path, value):
    raw = dumps(value)
    with path.open("xb") as stream:
        stream.write(raw)
    return digest(raw)


def read(path):
    return json.loads(path.read_bytes())


def text(body):
    return "".join(ALPHABET[value] for value in body)


def hamming(left, right):
    assert [len(body) for body in left] == [len(body) for body in right]
    return sum(a != b for xs, ys in zip(left, right) for a, b in zip(xs, ys))


def repeats(body):
    return sum(left == right for left, right in zip(body, body[1:]))
