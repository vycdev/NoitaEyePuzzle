#!/usr/bin/env python3
"""Screen one fixed codebook for compatibility with a reused quinary additive."""

import csv
import hashlib
import itertools
import json
import random
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
RECEIPT = ROOT / "results/work/W026/screen.json"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
DIGITS = tuple(itertools.product(range(5), repeat=3))
WORDS = range(len(DIGITS))
BOOK = tuple(range(0, len(DIGITS), 3))
ALL_MASKS = (1 << len(DIGITS)) - 1
PLANT_SEED = 26160
NULL_SEED = 26161


def subtract(cipher, mask):
    a, rest = divmod(cipher, 25)
    b, c = divmod(rest, 5)
    x, rest = divmod(mask, 25)
    y, z = divmod(rest, 5)
    return 25 * ((a - x) % 5) + 5 * ((b - y) % 5) + (c - z) % 5


def add(plain, mask):
    # Forward encoder and reference checker, independent of the inverse table.
    result = 0
    for digit, shift in zip(DIGITS[plain], DIGITS[mask]):
        result = 5 * result + (digit + shift) % 5
    return result


def columns(bodies):
    return [
        {body[clock] for body in bodies if clock < len(body)}
        for clock in range(max(map(len, bodies)))
    ]


def scan(observed, book, inverse):
    legal_words = set(book)
    allowed = [
        sum(1 << mask for mask, plain in enumerate(row) if plain in legal_words)
        for row in inverse
    ]
    counts = []
    for glyphs in observed:
        masks = ALL_MASKS
        for glyph in glyphs:
            masks &= allowed[glyph]
        counts.append(bin(masks).count("1"))

    forward_books = [{add(plain, mask) for plain in book} for mask in WORDS]
    reference = [sum(glyphs <= translated for translated in forward_books) for glyphs in observed]
    if counts != reference:
        raise ValueError("Inverse intersections and forward translates disagree")
    return counts


def plant_pair(rng, inverse):
    tape = [rng.randrange(len(WORDS)) for _ in range(max(LENGTHS) + len(PANELS) - 1)]
    synchronous, asynchronous = [], []
    for panel_index, length in enumerate(LENGTHS):
        sync_body, async_body = [], []
        for clock in range(length):
            sync_mask, async_mask = tape[clock], tape[clock + panel_index]
            while True:
                plain = rng.choice(BOOK)
                sync_glyph, async_glyph = add(plain, sync_mask), add(plain, async_mask)
                if not sync_body or (sync_glyph != sync_body[-1] and async_glyph != async_body[-1]):
                    break
            if (inverse[sync_glyph][sync_mask], inverse[async_glyph][async_mask]) != (plain, plain):
                raise ValueError("Synthetic forward and inverse replay disagree")
            sync_body.append(sync_glyph)
            async_body.append(async_glyph)
        synchronous.append(sync_body)
        asynchronous.append(async_body)
    return synchronous, asynchronous


def run_controls(inverse):
    rng = random.Random(PLANT_SEED)
    records = []
    for case in range(1, 9):
        sync, async_ = plant_pair(rng, inverse)
        sync_empty = scan(columns(sync), BOOK, inverse).count(0)
        async_empty = scan(columns(async_), BOOK, inverse).count(0)
        records.append({
            "case": case,
            "synchronized_empty_clocks": sync_empty,
            "asynchronous_empty_clocks": async_empty,
        })
    return records


def read_eye():
    # corpus.load only reads the published JSON. Calling corpus.py directly regenerates files.
    sys.path.insert(0, str(ROOT / "scripts"))
    from corpus import NAMES, load

    if tuple(name[0].upper() + name[-1] for name in NAMES) != PANELS:
        raise ValueError("Corpus panel order disagrees with the declared order")
    from_json = load()
    from_csv = {name: [] for name in NAMES}
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            values = from_csv[row["message"]]
            digits = row["digits_base5"]
            value = int(row["value"])
            if len(digits) != 3 or int(digits, 5) != value or int(row["index"]) != len(values):
                raise ValueError("CSV trigram digits, value or index disagree")
            values.append(value)
    bodies = []
    for name, length in zip(NAMES, LENGTHS):
        values = from_csv[name]
        if values != from_json[name]["values"] or values[1:2] != [66] or len(values) != length + 1:
            raise ValueError(f"{name} disagrees with JSON or the declared framing")
        bodies.append(values[1:])
    return bodies


def run_eye(inverse):
    bodies = read_eye()
    observed = columns(bodies)
    counts = scan(observed, BOOK, inverse)
    empty_clocks = [clock for clock, count in enumerate(counts) if count == 0]
    first_empty = None
    if empty_clocks:
        clock = empty_clocks[0]
        first_empty = {
            "body_clock_zero_based": clock,
            "values_by_panel": {
                name: body[clock] for name, body in zip(PANELS, bodies) if clock < len(body)
            },
        }

    rng = random.Random(NULL_SEED)
    null_empty = [scan(observed, rng.sample(WORDS, len(BOOK)), inverse).count(0) for _ in range(99)]
    lower_tail = sum(count <= len(empty_clocks) for count in null_empty)
    rank = (1 + lower_tail) / (1 + len(null_empty))
    result = {
        "input_sha256": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (CSV_PATH, JSON_PATH)
        },
        "empty_clock_count": len(empty_clocks),
        "empty_body_clocks_zero_based": empty_clocks,
        "first_empty": first_empty,
        "admissible_counts_by_clock": counts,
        "distinct_glyphs_by_clock": list(map(len, observed)),
        "panels_present_by_clock": [
            sum(clock < length for length in LENGTHS) for clock in range(len(counts))
        ],
        "null_empty_counts": null_empty,
        "null_books_with_at_most_eye_empty_count": lower_tail,
        "lower_tail_reference_rank": rank,
    }
    if empty_clocks:
        return "NOTHING", result
    return ("SIGNAL" if rank <= 0.05 else "UNCLEAR"), result


def main():
    start = time.perf_counter()
    inverse = [[subtract(cipher, mask) for mask in WORDS] for cipher in WORDS]
    controls = run_controls(inverse)
    sync_passes = sum(row["synchronized_empty_clocks"] == 0 for row in controls)
    async_rejections = sum(row["asynchronous_empty_clocks"] > 0 for row in controls)
    verdict, eye = "UNCLEAR", None
    if sync_passes == 8 and async_rejections >= 7:
        verdict, eye = run_eye(inverse)

    receipt = {
        "verdict": verdict,
        "python_version": sys.version.split()[0],
        "panel_order": PANELS,
        "body_lengths": LENGTHS,
        "codebook": BOOK,
        "plant_seed": PLANT_SEED,
        "null_seed": NULL_SEED,
        "control_packets": controls,
        "synchronous_passes": sync_passes,
        "asynchronous_rejections": async_rejections,
        "eye": eye,
        "wall_seconds": time.perf_counter() - start,
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"{verdict}: synchronous {sync_passes}/8, asynchronous rejects {async_rejections}/8")
    if eye is not None:
        print(f"Eye empty clocks: {eye['empty_clock_count']}; reference rank: {eye['lower_tail_reference_rank']}")


if __name__ == "__main__":
    main()
