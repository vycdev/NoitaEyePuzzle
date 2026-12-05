"""Fixed moving-alphabet law, framing, and task-local serialization."""

import hashlib
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NOTE = ROOT / "notes/work/WORK_W372.md"
OUT = ROOT / "results/work/W372"
BULK = ROOT / "generated/work_W372/scratch"

sys.path.insert(0, str(ROOT / "scripts/work/W060"))
from solver import HEAD as W060_HEAD, LENGTHS

ALPHABET = W060_HEAD.rstrip()
PALETTES = {"EN": 26, "FI": len(ALPHABET)}
SOURCES = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
BODY_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
RADIX = 82
HEAD = 66
A_VALUES = (1, -1, 3)
B_VALUES = (1, -1, 2)
TAPS = tuple(itertools.product(A_VALUES, B_VALUES))
BASE_KEYS = tuple(itertools.product(range(RADIX), A_VALUES, B_VALUES))
KEYS = tuple((*base, h) for base in BASE_KEYS for h in range(len(ALPHABET)))
KEY_SET = frozenset(KEYS)
PREFIX = 24
MUTABLE = sum(length - PREFIX - 2 for length in LENGTHS)
CELLS = sum(LENGTHS)
TERMS = CELLS - 3 * len(LENGTHS)
MIN_CORRECT = (98 * CELLS + 99) // 100
CPU_LIMIT = 120
ROOT_SEED = 20261205372
PACKET_DRAWS = 256
START_DRAWS = 10_000
TRAIN = range(1, 17)
DEVELOPMENT = (range(17, 21), range(21, 26))
FRESH = (range(26, 38), range(38, 51))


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


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    with path.open("xb") as stream:
        return stream.write(dumps(value))


def rng_for(*parts):
    return random.Random(int(digest(dumps(["W372", ROOT_SEED, *parts])), 16))


def hamming(left, right):
    assert [len(body) for body in left] == [len(body) for body in right]
    return sum(a != b for old, new in zip(left, right) for a, b in zip(old, new))


def packet_shape(wire, lengths=LENGTHS, radix=RADIX, head=HEAD, full=True):
    if tuple(map(len, wire)) != lengths:
        raise ValueError("Wrong number of bodies or wrong body length")
    palette = set()
    for body in wire:
        if body[0] != head:
            raise ValueError("Wrong common reset head")
        if any(type(rank) is not int or rank < 0 or rank > radix for rank in body):
            raise ValueError("Out-of-range ciphertext rank")
        if any(x == y for x, y in zip(body, body[1:])):
            raise ValueError("Adjacent ciphertext double")
        palette.update(body)
    if full and len(palette) != radix + 1:
        raise ValueError("Ciphertext palette incomplete")


def encrypt(body, key, radix=RADIX, head=HEAD):
    k, a, b, first = key
    assert body[0] == first
    older, last = 0, (body[0] + (head - first) % (radix + 1)) % (radix + 1)
    output = [last]
    for previous, current in zip(body, body[1:]):
        rank = (current + k + a * previous + b * older + last * last) % radix
        older, last = last, rank + (rank >= last)
        output.append(last)
    return output


def decode_terms(body, radix=RADIX):
    """Prepare ciphertext-only terms once, before enumerating the keys."""
    older = [0, *body[:-2]]
    return tuple((now - (now > last) - last * last, lag)
                 for now, last, lag in zip(body[1:], body, older))


def decode(terms, key, size=len(ALPHABET), radix=RADIX):
    k, a, b, first = key
    previous = first
    output = [first]
    for base, older in terms:
        previous = (base - k - a * previous - b * older) % radix
        if previous >= size:
            return None
        output.append(previous)
    return output


def normalized(body):
    return "".join(ALPHABET[rank] for rank in body)
