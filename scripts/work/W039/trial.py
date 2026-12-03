"""Run the frozen W039 word-feedback menu and its matched controls."""

import csv
import hashlib
import io
import json
import random
import re
import sys
import time
from collections import Counter
from itertools import product
from pathlib import Path

from verify import encode

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle
from work.W004.replay import read_trigram_digits

CSV_PATH = ROOT / "data/derived/trigrams.csv"
NOTE = ROOT / "notes/work/WORK_W039.md"
OUTPUT = ROOT / "generated/work_W039/scratch/outputs.json"
RECEIPT = ROOT / "results/work/W039/receipt.json"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
PREFIX = LETTERS + " "
ALPHABET = (PREFIX + "".join(chr(n) for n in range(32, 127) if chr(n) not in PREFIX))[:83]
MENU = tuple(product(("IOVE", "SAMPO", "KOLMISILMÄ"), ("initial", "final")))
MASTER_SEED = 20261203039
NULL_COUNT = 99
LEADING_GLYPH = 66
PROSE_RUN = re.compile(r"""[A-ZÅÄÖa-o .,!?;:'"-]+""")
PLANTS = (
    "AT FIRST LIGHT, THE WATCHMAN SAW A BOAT PASS UNDER THE OLD STONE BRIDGE. "
    "THE LOG SAID ok BEFORE HE CLOSED THE GATE.",
    "KUN ILTA TULI, VARTIJA SYTYTTI LYHDYN JA LÄHTI SATAMAAN. "
    "VENE OLI YHÄ LAITURISSA, JA TUULI OLI JO TYYNTYNYT.",
    " !?  Ä7B  ... ÖZ A o ",
)
HAND_RANKS = {
    "initial": (37, 38, 68, 37, 37, 35, 60, 9, 37, 56, 70, 70, 70, 56, 55, 52, 56, 28, 57, 82, 29),
    "final": (37, 38, 68, 37, 37, 35, 60, 9, 37, 30, 44, 44, 44, 30, 29, 26, 30, 25, 54, 82, 29),
}


def decrypt(glyphs, primer, feedback, chart):
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    shift = LETTERS.index(primer)
    word_rank = None
    text = []
    for glyph in glyphs:
        rank = (chart_ranks[glyph] - shift) % 83
        char = ALPHABET[rank]
        text.append(char)
        if char == " ":
            if word_rank is not None:
                shift = word_rank
            word_rank = None
        elif rank < len(LETTERS) and (word_rank is None or feedback == "final"):
            word_rank = rank
    return "".join(text)


def plant_controls():
    chart = tuple(glyph for glyph in range(125) if glyph % 3 != 1)[:83]
    assert len(set(chart)) == len(set(ALPHABET)) == 83
    for feedback, ranks in HAND_RANKS.items():
        ciphertext = [chart[rank] for rank in ranks]
        assert encode(PLANTS[-1], "I", feedback, chart) == ciphertext
        assert decrypt(ciphertext, "I", feedback, chart) == PLANTS[-1]
    for keyword, feedback in MENU:
        for plain in PLANTS:
            ciphertext = encode(plain, keyword[0], feedback, chart)
            assert decrypt(ciphertext, keyword[0], feedback, chart) == plain
            for other_keyword, other_feedback in MENU:
                if (other_keyword, other_feedback) != (keyword, feedback):
                    assert decrypt(ciphertext, other_keyword[0], other_feedback, chart) != plain


def read_eye(csv_bytes):
    rows = {name: [] for name in NAMES}
    for item in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        row = rows[item["message"]]
        assert int(item["index"]) == len(row)
        row.append(int(item["value"]))
    assert all(len(row) >= 2 and row[1] == LEADING_GLYPH for row in rows.values())
    return rows


def matched_null(bodies, rng):
    tails = [body[1:] for body in bodies.values()]
    seeds = []
    for _ in range(100):
        seeds.append(rng.getrandbits(64))
        shuffled, attempts = constrained_shuffle(tails, seeds[-1])
        if any(tail[0] == LEADING_GLYPH for tail in shuffled):
            continue
        packet = {name: [LEADING_GLYPH] + tail for name, tail in zip(bodies, shuffled)}
        for name, body in packet.items():
            assert Counter(body) == Counter(bodies[name])
            assert all(a != b for a, b in zip(body, body[1:]))
        return packet, seeds, attempts
    raise RuntimeError("The fixed no-double packet attempt budget was exhausted")


def run_menu(bodies, reference, chart):
    settings = []
    for keyword, feedback in MENU:
        texts = {}
        for name, glyphs in bodies.items():
            plain = decrypt(glyphs, keyword[0], feedback, chart)
            assert encode(plain, keyword[0], feedback, chart) == reference[name], (keyword, feedback, name)
            texts[name] = plain
        settings.append({"primer": keyword, "feedback": feedback, "plaintexts": texts})
    return settings


def describe(settings):
    rows = []
    for setting in settings:
        texts = setting["plaintexts"].values()
        rows.append({
            "spaces": sum(plain.count(" ") for plain in texts),
            "longest_prose_character_run": max(
                (len(match[0]) for plain in texts for match in PROSE_RUN.finditer(plain)),
                default=0,
            ),
        })
    return rows


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.write_bytes(payload)
    return {"path": str(path.relative_to(ROOT)), "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest()}


def main():
    start = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    plant_controls()
    csv_bytes = CSV_PATH.read_bytes()
    raw_eyes = read_eye(csv_bytes)
    raw_reference = read_trigram_digits(CSV_PATH)
    assert raw_eyes == raw_reference
    eyes = {name: row[1:] for name, row in raw_eyes.items()}
    reference = {name: row[1:] for name, row in raw_reference.items()}
    assert all(a != b for row in eyes.values() for a, b in zip(row, row[1:]))
    chart = sorted({glyph for row in eyes.values() for glyph in row})
    assert len(chart) == 83
    eye_settings = run_menu(eyes, reference, chart)
    outputs = {"eye": eye_settings, "nulls": []}
    null_receipts = []
    rng = random.Random(MASTER_SEED)
    for replicate in range(1, NULL_COUNT + 1):
        null, seeds, attempts = matched_null(eyes, rng)
        settings = run_menu(null, null, chart)
        outputs["nulls"].append({"replicate": replicate, "menu": settings})
        null_receipts.append({
            "replicate": replicate,
            "packet_seed_draws": seeds,
            "retained_body_attempts": attempts,
            "changed_cells": sum(a != b for name, row in null.items() for a, b in zip(eyes[name], row)),
            "settings": describe(settings),
        })
    output_pin = write_json(OUTPUT, outputs)
    receipt = {
        "command": "python3 -B scripts/work/W039/trial.py",
        "python": sys.version.split()[0],
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "input": {"path": str(CSV_PATH.relative_to(ROOT)), "bytes": len(csv_bytes),
                  "sha256": hashlib.sha256(csv_bytes).hexdigest()},
        "chart": chart,
        "alphabet": ALPHABET,
        "menu": [{"primer": keyword, "initial_rank": LETTERS.index(keyword[0]), "feedback": direction}
                 for keyword, direction in MENU],
        "raw_frame": {name: row[0] for name, row in raw_eyes.items()},
        "leading_encrypted_glyph": LEADING_GLYPH,
        "body_lengths": {name: len(row) for name, row in eyes.items()},
        "plant_lengths": list(map(len, PLANTS)),
        "plant_exact_roundtrips": len(MENU) * len(PLANTS),
        "hand_vectors_checked": len(HAND_RANKS),
        "wrong_setting_inequalities": len(MENU) * len(PLANTS) * (len(MENU) - 1),
        "eye_exact_replays": len(MENU) * len(eyes),
        "null_exact_replays": len(MENU) * len(eyes) * NULL_COUNT,
        "eye_diagnostics": describe(eye_settings),
        "null_master_seed": MASTER_SEED,
        "null_packets": null_receipts,
        "outputs": output_pin,
        "elapsed_seconds": time.perf_counter() - start,
    }
    write_json(RECEIPT, receipt)
    print(f"Replayed {receipt['eye_exact_replays']} Eye and {receipt['null_exact_replays']} null bodies exactly "
          f"in {receipt['elapsed_seconds']:.3f} seconds.")


if __name__ == "__main__":
    main()
