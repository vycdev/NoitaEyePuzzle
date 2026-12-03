"""Run the fixed W004 keyword menu and verify every framed ciphertext."""

import csv
import hashlib
import io
import json
import random
import sys
import time
from collections import Counter
from itertools import cycle, islice, product
from pathlib import Path

import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle

CSV_PATH = ROOT / "data/derived/trigrams.csv"
OUTPUT = ROOT / "generated/work_W004/scratch/outputs.json"
RECEIPT = ROOT / "results/work/W004/receipt.json"
NOTE = ROOT / "notes/work/WORK_W004.md"
INDICATOR = 66
ALPHABET_HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (ALPHABET_HEAD + "".join(
    chr(value) for value in range(32, 127) if chr(value) not in ALPHABET_HEAD
))[:83]
KEYWORDS = ("SAMPO", "PAHASILMÄ", "KOLMISILMÄ")
SCHEDULES = ("interrupted", "unbroken", "late")
MENU = list(product(KEYWORDS, SCHEDULES))
SHUFFLE_MASTER_SEED = 20261203004
NULL_COUNT = 3
PLANT_TEXT = (
    "AT FIRST LIGHT THE SURVEY TEAM LEFT THE CABIN AND FOLLOWED THE RIVER TO A "
    "STONE BRIDGE. THE WATER HAD RISEN IN THE NIGHT, BUT THE MARK ON THE THIRD "
    "STONE WAS STILL VISIBLE. THEY WROTE DOWN THE HEIGHT, CHECKED THE OLD MAP "
    "AND AGREED TO COME BACK BEFORE THE SUN WENT DOWN. BY NOON THE RAIN HAD STOPPED.",
    "AAMULLA TUTKIJAT LÄHTIVÄT MÖKILTÄ JA KULKIVAT JOKEA PITKIN VANHALLE "
    "KIVISILLALLE. VESI OLI YÖLLÄ NOUSSUT, MUTTA KOLMANNESSA KIVESSÄ OLEVA MERKKI "
    "NÄKYI VIELÄ. HE KIRJASIVAT VEDEN KORKEUDEN, TARKISTIVAT KARTAN JA SOPIVAT "
    "PALAAVANSA ENNEN AURINGONLASKUA. KESKIPÄIVÄLLÄ SADE LAKKASI JA HE SÖIVÄT EVÄÄNSÄ.",
    "WHEN THE TEAM RETURNED IN THE EVENING, THE SKY HAD CLEARED AND THE WATER "
    "WAS ALREADY LOWER. A BOAT PASSED UNDER THE BRIDGE AS THEY MADE THEIR LAST "
    "MEASUREMENT. BACK AT THE CABIN THEY COMPARED THE TWO READINGS AND PUT THE "
    "NOTEBOOK BY THE DOOR. THE NEXT MORNING THEY WOULD CHECK THE UPSTREAM GAUGE. "
    + ALPHABET,
)


def key_ranks(key, schedule, length):
    letters = cycle(ALPHABET.index(letter) for letter in key)
    if schedule == "unbroken":
        return list(islice(letters, length))
    ranks = []
    for group in cycle((1, 4, 2, 8, 5, 7)):
        ranks.extend(islice(letters, group))
        next(letters)
        if len(ranks) >= length:
            break
    if schedule == "late":
        ranks.insert(0, ranks[0])
    return ranks[:length]


def decrypt(framed, key, schedule, chart):
    if framed[0] != INDICATOR:
        raise ValueError(f"Expected leading indicator {INDICATOR}")
    body = framed[1:]
    shift = key_ranks(key, schedule, len(body))
    return "".join(ALPHABET[(chart.index(glyph) - rank) % 83] for glyph, rank in zip(body, shift))


def encrypt(text, key, schedule, chart):
    shift = key_ranks(key, schedule, len(text))
    return [INDICATOR] + [
        chart[(ALPHABET.index(letter) + rank) % 83] for letter, rank in zip(text, shift)
    ]


def plant_controls():
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    assert len(chart) == len(set(ALPHABET)) == 83 and INDICATOR in chart
    assert min(map(len, PLANT_TEXT)) > 270
    for key, schedule in MENU:
        for plain in PLANT_TEXT:
            framed = replay.encode(plain, key, schedule, chart)
            assert decrypt(framed, key, schedule, chart) == plain, (key, schedule)
            assert encrypt(plain, key, schedule, chart) == framed, (key, schedule)
            for other in SCHEDULES:
                if other != schedule:
                    assert decrypt(framed, key, other, chart) != plain, (key, schedule, other)


def read_eye(csv_bytes):
    messages = {name: [] for name in NAMES}
    for item in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        body = messages[item["message"]]
        assert int(item["index"]) == len(body)
        body.append(int(item["value"]))
    assert all(len(row) >= 2 and row[1] == INDICATOR for row in messages.values())
    assert all(a != b for row in messages.values() for a, b in zip(row, row[1:]))
    return messages


def matched_null(messages, rng):
    tails = [row[1:] for row in messages.values()]
    packet_seeds = []
    for _ in range(100):
        packet_seeds.append(rng.getrandbits(64))
        shuffled, attempts = constrained_shuffle(tails, packet_seeds[-1])
        if any(body[0] == INDICATOR for body in shuffled):
            continue
        rows = {name: [INDICATOR] + body for name, body in zip(messages, shuffled)}
        for name, row in rows.items():
            assert Counter(row) == Counter(messages[name])
            assert all(a != b for a, b in zip(row, row[1:]))
        return rows, packet_seeds, attempts
    raise RuntimeError("No valid shuffled packet within the fixed budget")


def run_menu(messages, reference, chart):
    menu = []
    for key, schedule in MENU:
        texts = {}
        for name, row in messages.items():
            plain = decrypt(row, key, schedule, chart)
            assert encrypt(plain, key, schedule, chart) == row, (key, schedule, name)
            assert replay.encode(plain, key, schedule, chart) == reference[name], (key, schedule, name)
            texts[name] = plain
        menu.append({"keyword": key, "schedule": schedule, "plaintexts": texts})
    return menu


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.write_bytes(payload)
    return {"path": str(path.relative_to(ROOT)), "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest()}


def main():
    begin = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    plant_controls()
    csv_bytes = CSV_PATH.read_bytes()
    raw_eyes = read_eye(csv_bytes)
    raw_reference = replay.read_trigram_digits(CSV_PATH)
    assert raw_eyes == raw_reference
    eyes = {name: row[1:] for name, row in raw_eyes.items()}
    reference = {name: row[1:] for name, row in raw_reference.items()}
    chart = sorted({glyph for row in eyes.values() for glyph in row})
    assert len(chart) == 83
    output = {"eyes": run_menu(eyes, reference, chart), "nulls": []}
    null_metadata = []
    rng = random.Random(SHUFFLE_MASTER_SEED)
    for replicate in range(1, NULL_COUNT + 1):
        null, packet_seeds, body_attempts = matched_null(eyes, rng)
        output["nulls"].append({"replicate": replicate, "menu": run_menu(null, null, chart)})
        null_metadata.append({
            "replicate": replicate, "packet_seeds": packet_seeds, "body_attempts": body_attempts,
            "changed_cells": sum(a != b for name, row in null.items() for a, b in zip(eyes[name], row)),
        })
    output_pin = write_json(OUTPUT, output)
    receipt = {
        "command": "python3 -B scripts/work/W004/trial.py",
        "python": sys.version.split()[0],
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "input": {"path": str(CSV_PATH.relative_to(ROOT)), "bytes": len(csv_bytes),
                  "sha256": hashlib.sha256(csv_bytes).hexdigest()},
        "chart": chart, "alphabet": ALPHABET, "keyword_schedule_menu": MENU,
        "raw_frame": {name: row[0] for name, row in raw_eyes.items()},
        "indicator": INDICATOR, "payload_lengths": {name: len(row) - 1 for name, row in eyes.items()},
        "plant_body_lengths": list(map(len, PLANT_TEXT)),
        "plant_framed_roundtrips": len(MENU) * len(PLANT_TEXT),
        "plant_wrong_schedule_inequalities": len(MENU) * len(PLANT_TEXT) * (len(SCHEDULES) - 1),
        "eye_framed_roundtrips": len(MENU) * len(eyes),
        "null_framed_roundtrips": len(MENU) * len(eyes) * NULL_COUNT,
        "shuffle_master_seed": SHUFFLE_MASTER_SEED,
        "null_packets": null_metadata, "output": output_pin,
        "elapsed_seconds": time.perf_counter() - begin,
    }
    write_json(RECEIPT, receipt)
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
