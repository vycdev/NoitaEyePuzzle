"""Fixed W073 place-word menu, known-answer controls and matched shuffles."""

import csv
import hashlib
import io
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path
from statistics import median

import encode

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts/work/W004")]
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle
from replay import read_trigram_digits
from trial import ALPHABET

CSV_PATH = ROOT / "data/derived/trigrams.csv"
NOTE = ROOT / "notes/work/WORK_W073.md"
OUTPUT = ROOT / "generated/work_W073/scratch"
RESULT = ROOT / "results/work/W073"
MODULUS = 83
MENU = {
    "printed": ("POND", "TREE", "LEDGE", "SUN"),
    "reversed": ("SUN", "LEDGE", "TREE", "POND"),
    "fixed_pond": ("POND",),
}
EXPECTED = {
    "printed": (15, 14, 13, 3, 15, 19, 17, 4, 4, 19, 11, 4, 3, 6, 4, 18, 20, 13, 18, 20),
    "reversed": (18, 20, 13, 18, 20, 11, 4, 3, 6, 4, 19, 17, 4, 4, 19, 15, 14, 13, 3, 15),
    "fixed_pond": (15, 14, 13, 3, 15) * 4,
}
PLANTS = (
    "AT DAWN WE CROSSED THE POND AND LEFT THE BOAT UNDER AN OLD TREE. "
    "FROM THE LEDGE WE COULD SEE THE FIRST SUNLIGHT ON THE WATER.",
    "AAMULLA JÄTIMME VENEEN KALLION VIEREEN JA KULJIMME POLKUA PITKIN. "
    "KUN AURINKO NOUSI, JÄRVEN YLLÄ OLI VIELÄ SUMUA.",
    ALPHABET + ALPHABET[::-1],
)
SEED = 20261203073
NULL_COUNT = 99


def shifts(words, length, start=0):
    ranks = []
    for position in range(start, start + length):
        block, cell = divmod(position, 5)
        word = words[block % len(words)]
        ranks.append(ALPHABET.index(word[cell % len(word)]))
    return ranks


def decrypt(body, words, chart, start=0, clock=shifts):
    glyph_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    return "".join(
        ALPHABET[(glyph_ranks[glyph] - shift) % MODULUS]
        for glyph, shift in zip(body, clock(words, len(body), start))
    )


def known_answer_controls():
    assert ALPHABET == encode.alphabet()
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:MODULUS]
    assert len(chart) == len(set(ALPHABET)) == MODULUS
    for name, words in MENU.items():
        expected = 2 * EXPECTED[name] + EXPECTED[name][:1]
        assert shifts(words, len(expected)) == list(expected), name
        low = [chart[rank] for rank in expected]
        wrapped = [chart[(rank - 1) % MODULUS] for rank in expected]
        for char, glyphs in (("A", low), ("o", wrapped)):
            text = char * len(expected)
            assert encode.encrypt(text, words, chart) == glyphs, name
            assert decrypt(glyphs, words, chart) == text, name
        for plain in PLANTS:
            ciphertext = encode.encrypt(plain, words, chart)
            assert decrypt(ciphertext, words, chart) == plain, name
            late = encode.encrypt(plain, words, chart, clock=1)
            assert decrypt(late, words, chart) != plain, name
    return {"literal_vectors": 6, "vector_length": 41,
            "body_lengths": list(map(len, PLANTS)), "roundtrips": 9, "wrong_phase": 9}


def read_bodies(csv_bytes):
    raw = {name: [] for name in NAMES}
    for item in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        row = raw[item["message"]]
        assert int(item["index"]) == len(row), item
        row.append(int(item["value"]))
    assert raw == read_trigram_digits(CSV_PATH)
    bodies = {name: row[1:] for name, row in raw.items()}
    assert all(row and row[0] == 66 and no_double(row) for row in bodies.values())
    chart = sorted({glyph for row in bodies.values() for glyph in row})
    assert len(chart) == MODULUS
    return raw, bodies, chart


def no_double(row):
    return all(a != b for a, b in zip(row, row[1:]))


def summaries(texts):
    head = set(ALPHABET[:30])
    runs = (run for body in texts.values()
            for run in "".join("a" if letter in head else " " for letter in body).split())
    return {
        "head_cells": sum(letter in head for body in texts.values() for letter in body),
        "longest_head_run": max(map(len, runs), default=0),
    }


def run_menu(bodies, chart):
    decoded = {}
    for setting, words in MENU.items():
        texts = {name: decrypt(row, words, chart) for name, row in bodies.items()}
        assert encode.encrypt_packet(texts, words, chart) == bodies, setting
        decoded[setting] = texts
    return decoded


def digest(path, payload):
    return {"path": str(path.relative_to(ROOT)), "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest()}


def write_json(path, obj):
    payload = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return digest(path, payload)


def null_ranges(replicates, eye_counts):
    ranges = {}
    for setting, counts in eye_counts.items():
        ranges[setting] = {}
        for field in counts:
            values = [rep[setting][field] for rep in replicates]
            ranges[setting][field] = [min(values), median(values), max(values)]
    return ranges


def main():
    begin = time.perf_counter()
    test = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    test = test.split("## What was run\n", 1)[0].strip()
    plants = known_answer_controls()
    csv_bytes = CSV_PATH.read_bytes()
    raw, bodies, chart = read_bodies(csv_bytes)
    eyes = run_menu(bodies, chart)
    eye_counts = {setting: summaries(texts) for setting, texts in eyes.items()}
    nulls, null_counts, metadata = [], [], []
    rng = random.Random(SEED)
    for replicate in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        shuffled, attempts = constrained_shuffle(list(bodies.values()), seed)
        packet = dict(zip(bodies, shuffled))
        assert all(Counter(row) == Counter(bodies[name]) and no_double(row)
                   for name, row in packet.items()), replicate
        result = run_menu(packet, chart)
        nulls.append(result)
        null_counts.append({setting: summaries(texts) for setting, texts in result.items()})
        metadata.append({"replicate": replicate, "seed": seed, "attempts": attempts})
    receipt = {
        "command": "python3 -B scripts/work/W073/screen.py",
        "python": sys.version.split()[0],
        "test_sha256": hashlib.sha256(test.encode("utf-8")).hexdigest(),
        "input": digest(CSV_PATH, csv_bytes),
        "chart": chart,
        "alphabet": ALPHABET,
        "menu": MENU,
        "raw_frame": {name: row[0] for name, row in raw.items()},
        "canonical_lengths": {name: len(row) for name, row in bodies.items()},
        "known_answers": plants,
        "eye_replays": len(MENU) * len(bodies),
        "null_replays": NULL_COUNT * len(MENU) * len(bodies),
        "eye_diagnostics": eye_counts,
        "null_diagnostic_min_median_max": null_ranges(null_counts, eye_counts),
        "shuffle_seed": SEED,
        "shuffle_packets": metadata,
        "eye_output": write_json(OUTPUT / "eye.json", eyes),
        "null_output": write_json(OUTPUT / "null.json", nulls),
    }
    receipt["elapsed_seconds"] = time.perf_counter() - begin
    write_json(RESULT / "primary.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "shuffle_packets"},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
