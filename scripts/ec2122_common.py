"""Paths, awake deadlines and replay helpers for the synthetic English crib study."""

from datetime import datetime, timezone
from itertools import pairwise
from random import Random

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/englishcrib_2122_20261130"
WORK = OUT / "generated"
BUILD = WORK / "build"
STAGE_CAPS = (1200, 4500, 6000, 1800)
FROZEN = ROOT / "results/w4proof_2110_20261130"
GRADED = ROOT / "results/p37run_2113_20261130"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
SIZES = list(range(8, 17))


def setup():
    environment(WORK / "tmp")


def elapsed():
    return awake() - read(OUT / "START.json")["awake_start"]


def checkpoint(label, **fields):
    row = dict(utc=utc(), awake_s=round(elapsed(), 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["awake_s"], flush=True)
    return row


def begin(stage):
    label = f"STAGE{stage}_START"
    if stage == 0:
        stamp = datetime.fromisoformat("2026-11-30T06:57:55+00:00")
        current = datetime.now(timezone.utc)
        write(OUT / "START.json", dict(utc=stamp.isoformat(), clock_utc=current.isoformat(),
                                     awake_start=awake() - (current - stamp).total_seconds(),
                                     max_awake_s=14400, workers=2, eye_glyphs_accessed=False))
    start = read(OUT / "START.json")["awake_start"]
    deadline = min(start + 14400 - 180, (start if stage == 0 else awake()) + STAGE_CAPS[stage])
    check(deadline)
    checkpoint(label, status="RUNNING", deadline_awake=deadline)
    return deadline


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError("Measured awake stage limit reached")
    free_disk()


def p37():
    return {row["sheet"]: row for row in read(GRADED / "STAGE2.json")["rows_in_opaque_order"]}


def input_p37(name):
    tag = p37()[name]["opaque"]
    return read(FROZEN / "P37_PACKETS.json")["packets"][tag]


def toy(seed):
    from cp2106_engine import inverse_encrypt, verify_key

    rng = Random(seed)
    n, width = 11, 3
    sites = [2, 4, 0]
    support = [n - 1, 5, 8]
    pull = list(range(n))
    for source, destination in zip(support, support[1:] + support[:1], strict=True):
        pull[destination] = source
    reset = rng.sample(range(n), n)
    text = [[rng.randrange(3) for _ in range(length)] for length in (14, 13, 10)]
    glyphs = inverse_encrypt(text, reset, pull, sites)
    assert all(a != b for row in glyphs for a, b in pairwise(row))
    case = dict(ciphertext=glyphs, pattern=[row[:9] for row in text],
                n=n, reader_count=3, width=width)
    key = dict(q=reset, sites=sites, separator_row=pull, plaintext=text)
    assert verify_key(case, key)
    return case, key
