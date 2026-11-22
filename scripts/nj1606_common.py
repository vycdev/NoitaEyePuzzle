"""Clocks, pins, and independent synthetic puzzle replay for step 1606."""

from collections import Counter
from pathlib import Path
import random
import re
import shutil
import subprocess
import time

from fm1577_common import LENGTHS, decrypt, encrypt, legal
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

NAME = "nextjob33_1606_20261122"
OUT = ROOT / "results" / NAME
INPUTS = OUT / "inputs"
BULK = OUT / "generated"
WORK = ROOT / "generated/nj1606"
OLD_ROOT = ROOT.parent / "NoitaEyePuzzle-longjob-fulltextlong_1578_20261122"
OLD_OUT = OLD_ROOT / "results/fulltextlong_1578_20261122"
OLD_DATA = OLD_OUT / "generated"
LR = ROOT / "results/longrun33_1600_20261122"
SLOT = ROOT / "results/w4slot33_1588_20261122"
DECK = ROOT / "results/decktext83_1568_20261121"
GIB = 2**30
TOTAL = sum(LENGTHS)
CUTS_960 = (92, 95, 110, 94, 127, 115, 110, 111, 106)


def resources():
    vm = subprocess.check_output(["/usr/bin/vm_stat"], text=True)
    page_size = int(re.search(r"page size of (\d+) bytes", vm)[1])
    pages = [int(re.search(rf"^Pages {name}:\s+(\d+)", vm, re.M)[1])
             for name in ("free", "inactive")]
    return dict(free_plus_inactive_bytes=page_size * sum(pages),
                disk_available_bytes=shutil.disk_usage(ROOT).free)


def setup(directory):
    environment(directory)
    import sys
    sys.dont_write_bytecode = True
    import os
    os.environ.update(PYTHONPYCACHEPREFIX=str(directory), PYTHONDONTWRITEBYTECODE="1")


def launch_resources():
    sample = resources()
    if sample["free_plus_inactive_bytes"] < 7 * GIB or sample["disk_available_bytes"] < 6 * GIB:
        raise OSError(f"Launch capacity below 7 GiB RAM or 6 GiB disk: {sample}")
    return sample


def record(label, **fields):
    start = read(OUT / "START.json")
    elapsed = awake() - start["uptime_raw"] + start["startup_elapsed_seconds"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(start["awake_cap_s"] - elapsed, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["awake_seconds"], flush=True)
    return row


def stage(number, seconds):
    earlier = read(OUT / f"STAGE{number}_START.json")
    if earlier:
        deadline = earlier["deadline_awake"]
    else:
        start = read(OUT / "START.json")
        deadline = min(awake() + seconds, start["uptime_raw"] + start["awake_cap_s"]
                       - start["startup_elapsed_seconds"])
        record(f"STAGE{number}_START", status="RUNNING", deadline_awake=deadline)
    if awake() >= deadline:
        raise TimeoutError(f"Stage {number} awake limit reached")
    return deadline


def check_packet(packet, cards=None):
    n, a, readers = (packet[field] for field in ("n", "a", "sites"))
    assert a == 27 and (cards is None or cards == n)
    assert readers == [n * x // a for x in range(a)] and len(set(readers)) == a
    for field in ("ciphertext", "crib"):
        assert tuple(map(len, packet[field])) == LENGTHS, field
    for cipher, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
        assert all(type(g) is int and 0 <= g < n for g in cipher)
        assert all(x is None or type(x) is int and 0 <= x < a for x in crib)


def decode(packet, key):
    return decrypt(packet["ciphertext"], key["q"], key["T"], packet["sites"])


def replay(packet, key, law):
    """Check physical reads and invert each deck step back to the reset deck."""
    check_packet(packet)
    q, rows, text = (key[field] for field in ("q", "T", "plaintext"))
    n, a, readers = (packet[field] for field in ("n", "a", "sites"))
    assert sorted(q) == list(range(n)) and len(rows) == a
    assert all(legal(row, x, readers, law, n) for x, row in enumerate(rows))
    assert all(q[i] == g for i, g in packet["names"])
    assert all(rows[x] == row for x, row in packet["moves"])
    assert tuple(map(len, text)) == LENGTHS
    assert all(known is None or x == known
               for body, crib in zip(text, packet["crib"], strict=True)
               for x, known in zip(body, crib, strict=True))
    assert encrypt(text, q, rows, readers) == packet["ciphertext"]
    assert decode(packet, key) == text
    for body, cipher in zip(text, packet["ciphertext"], strict=True):
        deck = q[:]
        for x in body:
            deck = [deck[(source + 1) % n] for source in rows[x]]
        for x, glyph in zip(reversed(body), reversed(cipher), strict=True):
            previous = [None] * n
            for target, source in enumerate(rows[x]):
                previous[(source + 1) % n] = deck[target]
            assert previous[readers[x]] == glyph
            deck = previous
        assert deck == q
    return dict(messages=9, letters=TOTAL, forward=True, decoded=True, reverse=True)


def grade(packet, truth, key, law):
    from sc1409_replay_io import text_hash

    physical = replay(packet, key, law)
    replay(packet, truth, law)
    n, a = packet["n"], packet["a"]
    differences = [
        [m, i, expected, got]
        for m, (before, after) in enumerate(zip(truth["plaintext"], key["plaintext"], strict=True))
        for i, (expected, got) in enumerate(zip(before, after, strict=True)) if expected != got
    ]
    hidden = sum(x is None for body in packet["crib"] for x in body)
    reset_edits = [[i, x, y] for i, (x, y) in enumerate(zip(truth["q"], key["q"], strict=True)) if x != y]
    move_edits = [
        [letter, site, x, y]
        for letter, (before, after) in enumerate(zip(truth["T"], key["T"], strict=True))
        for site, (x, y) in enumerate(zip(before, after, strict=True)) if x != y
    ]
    return dict(**physical, ciphertext_equivalent=True, legal_distinct_key=bool(reset_edits or move_edits),
                total=TOTAL, correct=TOTAL - len(differences), hidden=hidden,
                hidden_correct=hidden - len(differences), residuals=differences,
                text_sha256=text_hash(key["plaintext"]),
                exact_reset_names=n - len(reset_edits), reset_names=n, reset_edits=reset_edits,
                exact_move_rows=a - len({e[0] for e in move_edits}), move_rows=a,
                exact_move_entries=n*a - len(move_edits), move_entries=n*a, move_edits=move_edits)


def mask(packet, cuts):
    return dict(packet, crib=[body[:cut] + [None] * (size-cut)
                              for body, cut, size in zip(packet["crib"], cuts, LENGTHS, strict=True)])


def protected_positions():
    geo = verify(read(DECK / "STAGE0.json")["geometry"])
    pairs = read(ROOT / geo["path"])["S3"]["fixed_background"]
    return {tuple(cell) for pair in pairs for cell in pair}


def shuffler():
    from cr1413_common import definitions

    scope = dict(Counter=Counter, random=random)
    definitions(ROOT / "scripts/cr1413_prepare.py", {"matched_null"}, scope)
    return scope["matched_null"]


def shuffle(packet, cuts, protected, seed):
    effective = [[-1 if x is None else x for x in row] for row in mask(packet, cuts)["crib"]]
    ciphertext, evidence = shuffler()(packet["ciphertext"], effective, protected, seed)
    return dict(packet, ciphertext=ciphertext), evidence
