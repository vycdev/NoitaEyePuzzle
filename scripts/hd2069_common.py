"""Step-local paths, input format and budgets for the horizon experiment."""

from hashlib import sha256
from pathlib import Path
from random import Random
import subprocess

from br2061_build import models
from dr2012_model import LENGTHS, N, SPACE
from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/horizondescent_2069_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
BR = ROOT / "results/basinreach_2061_20261129"
ND = ROOT / "results/nearrepair_2059_20261129"
DA = ROOT / "results/deckanneal_2046_20261128"
PR = ROOT / "results/peelrepair_2058_20261129"
HORIZONS = (16, 24, 36, 48, 72, 108)
FULL = max(LENGTHS)
TOP = 24
PILOT_CAP = 600
GATE_CAP = 1500
SITE_CAP = 1800
TAGS = ("en1", "en2", "fi1", "fi2")
SEEDS = "step-2069/2026-11-29/hd2069-v1"


def seed(*labels):
    text = "/".join(map(str, (SEEDS, *labels)))
    return int.from_bytes(sha256(text.encode()).digest()[:8], "little")


def random_deck(*labels):
    return Random(seed(*labels, "deck")).sample(range(N), N)


def path_in_work(*parts):
    path = WORK.joinpath(*parts)
    path.mkdir(parents=True, exist_ok=True)
    return path


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["awake_start"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["awake_s"], flush=True)
    return row


def check(end):
    if awake() >= end:
        raise TimeoutError("measured awake deadline reached")


def begin(stage, reserve=90):
    start = read(OUT / "START.json")
    end = start["awake_start"] + start["hard_awake_s"] - reserve
    check(end)
    checkpoint(stage + "_START", status="RUNNING", deadline_awake=end, free_before=free_disk())
    return end


def run(command, end, cwd=ROOT, **kwargs):
    check(end)
    free_disk()
    return subprocess.run(command, check=True, timeout=min(120, end - awake()), cwd=cwd, **kwargs)


def task(case, arm, labels, role, deck, supplied=None, site=None, errors=N):
    key = case["key"] if supplied is None else supplied
    return dict(case=case, arm=arm, role=role, errors=errors, move=key["row"],
                site=key["sites"][SPACE] if site is None else site, deck=deck,
                reader_seed=seed(*labels, "reader"))


def wire(row, cap, end):
    glyphs, deck = row["case"]["glyphs"], row["deck"]
    assert list(map(len, glyphs)) == LENGTHS and sorted(deck) == list(range(N))
    parts = [[2, 1, row["reader_seed"], cap, end], deck, *([len(body), *body] for body in glyphs),
             [row["site"], 0], row["move"], [row["arm"], TOP]]
    return "\n".join(" ".join(map(str, part)) for part in parts) + "\n"


def checked_json(spec):
    return read(ROOT / verify(spec)["path"])


def source_files():
    return sorted((ROOT / "scripts").glob("hd2069_*"))


def git(*args):
    free_disk()
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=45).strip()
