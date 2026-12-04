"""W295 frame, constants, and read-only access to the W273 implementations."""

import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts/work/W273")]

from spec import (  # noqa: E402
    BODIES, CALIBRATION, CPU_SECONDS, FRESH, KEYS, LENGTHS, MOD, PACKET_DRAWS,
    PALETTES, SHUFFLE_DRAWS, SOURCES, TRAIN, digest, dumps, hamming, pin, read,
    repeats, text, utc, write,
)

OUT = ROOT / "results/work/W295"
BULK = ROOT / "generated/work_W295/scratch"
NOTE = ROOT / "notes/work/WORK_W295.md"
INDICATOR = 66
PAYLOAD = tuple(length - 1 for length in LENGTHS)
TERMS = sum(length - 2 for length in PAYLOAD)
SOURCE_DRAWS = 256
SEED = 20261203295
KINDS = ("plant", "histogram", "euler24", "euler48tail12")
LOCKS = {"histogram": (24, 0), "euler24": (25, 1), "euler48tail12": (48, 12)}
MUTABLE = {
    kind: sum(length - head - tail for length in LENGTHS)
    for kind, (head, tail) in LOCKS.items()
}


def rng_for(*parts):
    return random.Random("|".join(map(str, (SEED, "W295", *parts))))


def frame(payload, indicator=INDICATOR):
    return [indicator, *payload]


def unframe(body, indicator=INDICATOR):
    if not body or body[0] != indicator:
        raise ValueError("Missing fixed external indicator")
    return body[1:]


def validate(packet):
    if tuple(map(len, packet)) != LENGTHS:
        raise ValueError("Unexpected framed lengths")
    for body in packet:
        unframe(body)
        if repeats(body) or any(not 0 <= rank < MOD for rank in body):
            raise ValueError("Framed body has an adjacent double or an out-of-field rank")
