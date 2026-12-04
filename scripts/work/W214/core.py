"""Fixed dimensions, legal ranks, and task-local receipt helpers."""

import hashlib
import itertools
import json
import random
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
NOTE = ROOT / "notes/work/WORK_W214.md"
OUT = ROOT / "results/work/W214"
BULK = ROOT / "generated/work_W214/scratch"
SOURCES = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
MOD = 83
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
PALETTES = {"EN": frozenset(range(26)) | {29}, "FI": frozenset(range(30))}
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
BODY_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
COEFFICIENTS = (-2, -1, 1, 2)
TAPS = tuple((*lags, *coeffs) for lags in itertools.combinations(range(1, 9), 2)
             for coeffs in itertools.product(COEFFICIENTS, repeat=2))
KEY_COUNT = len(TAPS) * (MOD - 1) * MOD
SEED = 20261203214
BUDGET = 180
FOLDS = (tuple(range(1, 9)), tuple(range(9, 17)), tuple(range(17, 26)))
HOLDOUT = (tuple(range(26, 38)), tuple(range(38, 51)))
TRAIN = tuple(range(1, 26))


def rng_for(*parts):
    return random.Random("|".join(map(str, ("W214", SEED, *parts))))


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


def no_doubles(body):
    return all(left != right for left, right in zip(body, body[1:]))


def glyph_text(body):
    return "".join(ALPHABET[value] for value in body)


def validate_packet(bodies):
    if tuple(map(len, bodies)) != LENGTHS:
        raise ValueError("Unexpected synthetic framing")
    if not all(min(body) >= 0 and max(body) < MOD and no_doubles(body) for body in bodies):
        raise ValueError("Packet must have in-range numbers and no adjacent doubles")
