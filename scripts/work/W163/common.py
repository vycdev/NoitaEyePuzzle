"""Paths, I/O, and the shared W122 physical model for W163."""

import hashlib
import random
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
BULK = ROOT / "generated/work_W163"
RESULTS = ROOT / "results/work/W163"
BOOK = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
NOTE = ROOT / "notes/work/WORK_W163.md"
W122 = HERE.parent / "W122"
sys.path.insert(0, str(W122))
import model
import oracle
import slots
from run import file_pin, json_bytes, load, save, verified_menu


ALPHABET = model.ALPHABETS["FI30"]
LETTERS = {ch: i for i, ch in enumerate(ALPHABET)}
SIZE = model.SIZE
LENGTHS = model.LENGTHS
KNOWN = model.CRIB
HOLD = model.HOLD
DEPTHS = (9, 13, 17)
WIDTH = DEPTHS[-1]
SEED = 163000
PACKETS = 24
CPU_CAP = 2400


def rng(seed, role):
    return random.Random(f"W163:{seed}:{role}")


def codes(text):
    return [LETTERS[ch] for ch in text]


def digest(value):
    return hashlib.sha256(json_bytes(value)).hexdigest()


def checked_load(path, pin):
    if pin != file_pin(path):
        raise ValueError(f"Seal mismatch for {path.name}")
    return load(path)


def protocol_pin():
    text = NOTE.read_text(encoding="utf-8")
    fixed = text.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    return hashlib.sha256(fixed.encode()).hexdigest()


def input_pins():
    paths = [BOOK]
    paths += [HERE / name for name in ("common.py", "packets.py", "solve.py", "replay.py", "score.py")]
    paths += [W122 / name for name in ("run.py", "model.py", "slots.py", "oracle.py", "short_crib.py")]
    paths += [ROOT / "scripts" / f"tier1_{name}.py" for name in (
        "affine_rank_insertion", "insertion_crib_projection",
    )]
    return {str(p.relative_to(ROOT)): file_pin(p) for p in paths}


class Budget:
    def __init__(self, used=0, limit=CPU_CAP):
        self.began = time.process_time()
        self.wall_began = time.monotonic()
        self.used = used
        self.limit = limit

    @property
    def elapsed(self):
        return time.process_time() - self.began

    @property
    def wall(self):
        return time.monotonic() - self.wall_began

    def check(self):
        if self.used + self.elapsed >= self.limit:
            raise TimeoutError("W163 aggregate CPU budget exhausted")
