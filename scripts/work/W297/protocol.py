"""Frozen W297 dimensions and the named W273/W276 dependencies."""

import random
import sys
from itertools import accumulate, combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NOTE = ROOT / "notes/work/WORK_W297.md"
OUT = ROOT / "results/work/W297"
BULK = ROOT / "generated/work_W297/scratch"

for prior in ("W273", "W276"):
    sys.path.insert(0, str(ROOT / "scripts/work" / prior))

from spec import (  # W273's declared training, framing, and artifact helpers.
    ALPHABET, BODIES, CALIBRATION, FRESH, LENGTHS, MOD, PALETTES, PREFIX,
    SOURCES, TERMS, TRAIN, digest, dumps, pin, read, text, utc, write,
)

SEED = 20261204297
INCREMENTS = (3, 2, 3, 1, 2, 3, 2, 4, 2, 6, 1, 2, 1, 3, 2, 1, 5)
HALF = len(INCREMENTS)
PERIOD = 2 * HALF
BASE = tuple(accumulate((0, *INCREMENTS[:-1])))
DOSE = 4
SUBSETS = tuple((phases, sum(1 << phase for phase in phases))
                for phases in combinations(range(HALF), DOSE))
SIZE = (MOD - 1) * len(SUBSETS)
CPU_SECONDS = 180
REACH = (1, 16, 256, len(SUBSETS))
KINDS = ("plant", "histogram", "euler")


def rng_for(*parts):
    return random.Random("|".join(map(str, ("W297", SEED, *parts))))


def difference(left, right):
    assert [len(row) for row in left] == [len(row) for row in right]
    return sum(a != b for row, other in zip(left, right) for a, b in zip(row, other))


def validate_key(key):
    delta, phases = key
    assert 0 < delta < MOD and len(phases) == DOSE
    assert tuple(sorted(set(phases))) == tuple(phases)
    assert all(0 <= phase < HALF for phase in phases)
