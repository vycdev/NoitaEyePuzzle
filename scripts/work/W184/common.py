"""Shared paths, constants and W150 helpers for the W184 synthetic screen."""

import hashlib
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W150 = HERE.parent / "W150"
GEN = ROOT / "generated/work_W184"
RESULTS = ROOT / "results/work/W184"
CASES = 24
TRAIN = 4
WIDTH = 20
STARTS = (0, 1, 2)

sys.path.insert(0, str(W150))
import prepare as w150
import run as native

read, write, sha, utc = w150.read, w150.write, w150.sha, w150.utc


def rng(edition, case, role, cohort="primary"):
    value = f"W184|{cohort}|{edition}|{case}|{role}".encode()
    return random.Random(int.from_bytes(hashlib.sha256(value).digest(), "big"))


def digest(path):
    return sha(path.read_bytes())


def relaxed_capacity(edition):
    return [quota + 1 for quota in w150.capacity(edition)]


def input_path(edition):
    return GEN / f"primary_{edition}_input.json"


def answer_path(edition):
    return GEN / f"primary_{edition}_answer.json"


def oracle_path(edition):
    return GEN / f"primary_{edition}_starts.json"


def output_path(edition, mode):
    return GEN / f"primary_{edition}_{mode}_sealed.json"
