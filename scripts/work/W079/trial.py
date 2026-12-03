"""Run the fixed Magick-ring trial and matched no-double controls."""

import argparse
import csv
import hashlib
import io
import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

from replay import ALPHABET as REPLAY_ALPHABET
from replay import encode

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles
from latin_homophonic_search import constrained_shuffle

CSV_PATH = ROOT / "data/derived/trigrams.csv"
PHYSICAL_PATH = ROOT / "data/derived/messages.json"
NOTE = ROOT / "notes/work/WORK_W079.md"
RECEIPTS = ROOT / "results/work/W079"
BULK = ROOT / "generated/work_W079/scratch"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (LETTERS + "".join(chr(i) for i in range(32, 127) if chr(i) not in LETTERS))[:83]
RANK = {letter: value for value, letter in enumerate(ALPHABET)}
PLAIN_RUN = re.compile(r"[A-ZÅÄÖ ]+")
MENU = {
    "recorded": ("MGICK", "MAGICK", True),
    "swapped": ("MAGICK", "MGICK", True),
    "clock-only": ("MGICK", "MAGICK", False),
}
PRIMARY_SEED = 20261203079
NULL_COUNT = 99
PLANT_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PLANT_TEXT = (
    "AT DAWN WE WALKED DOWN TO THE OLD STONE BRIDGE. THE RIVER HAD RISEN IN THE NIGHT AND LEFT A LINE OF TWIGS ABOVE THE PATH. WE MARKED THE LEVEL IN OUR NOTEBOOK.",
    "AAMULLA KULJIMME VANHALLE KIVISILLALLE. JOEN VESI OLI YÖLLÄ NOUSSUT JA JÄTTÄNYT OKSIA POLUN REUNALLE. MERKITSIMME VEDEN KORKEUDEN VIHKOON.",
    "THE FERRY WAITED UNDER THE WILLOWS WHILE A BOAT CAME UP THE RIVER. WHEN THE LAST PASSENGER REACHED THE BANK, THE FERRYMAN PUSHED AWAY FROM THE STONES.",
    "LAUTTA ODOTTELI PAJUJEN ALLA, KUN VENE NOUSI JOKEA PITKIN. VIIMEINEN MATKUSTAJA ASTUI RANNALLE JA LAUTTURI TYÖNSI LAUTAN IRTI KIVISTÄ.",
    "WE FOLLOWED THE FOOTPATH INTO THE WOODS, WHERE THE WIND COULD HARDLY REACH US. AT THE FIRST CLEARING WE SAW A RED HOUSE AND HEARD SOMEONE CHOPPING WOOD BEHIND IT.",
    "SEURASIMME POLKUA METSÄÄN, JOSSA TUULI EI JUURI TUNTUNUT. ENSIMMÄISELLÄ AUKEALLA NÄIMME PUNAISEN TALON JA KUULIMME, KUINKA SEN TAKANA HAKATTIIN PUITA.",
    "THE MILLER PUT THE LAST BAG OF FLOUR ON THE WAGON AND TIED IT TO THE RAIL. HIS DAUGHTER CLOSED THE GATE WHILE THE HORSES WAITED BESIDE THE MILL.",
    "MYLLÄRI NOSTI VIIMEISEN JAUHOSÄKIN VAUNUIHIN JA SITOI SEN LAITAAN. HÄNEN TYTTÄRENSÄ SULKI PORTIN SILLÄ AIKAA KUN HEVOSET ODOTTIVAT MYLLYN VIERESSÄ.",
    "WHEN WE RETURNED BEFORE NIGHTFALL, THE ROAD WAS DRY AND THE CLOUDS HAD MOVED EAST. WE LEFT THE WAGON IN THE YARD AND WENT INSIDE FOR SUPPER.",
)
HAND_VECTORS = {
    "recorded": [24, 19, 10, 7, 14, 23, 22],
    "swapped": [24, 11, 14, 21, 12, 23, 20],
    "clock-only": [24, 7, 16, 13, 16, 27, 24],
}


def decode(body, chart_ranks, setting):
    clock, second, feedback = MENU[setting]
    ranks = [chart_ranks[glyph] for glyph in body]
    letters = []
    for t, (previous, current) in enumerate(zip([0] + ranks[:-1], ranks)):
        shift = RANK[clock[t % len(clock)]]
        shift += RANK[second[(previous if feedback else t) % len(second)]]
        letters.append(ALPHABET[(current - shift) % 83])
    return "".join(letters)


def verify_plants():
    chart = sorted({66} | {glyph for glyph in range(125) if glyph % 3 != 1})[:83]
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    assert len(chart_ranks) == len(RANK) == 83 and 66 in chart
    assert chart_ranks[66] != 66 and REPLAY_ALPHABET == ALPHABET
    assert len(PLANT_TEXT) == len(PLANT_LENGTHS) == len(NAMES)
    truths = [source[:length] for source, length in zip(PLANT_TEXT, PLANT_LENGTHS)]
    assert tuple(map(len, truths)) == PLANT_LENGTHS
    for setting in MENU:
        assert encode("ABCDEFG", setting, range(83)) == HAND_VECTORS[setting]
        assert decode(HAND_VECTORS[setting], dict(enumerate(range(83))), setting) == "ABCDEFG"
        for number, plain in enumerate(truths + [ALPHABET]):
            seed_frame = (100 + number,)
            ciphertext = encode(plain, setting, chart, seed_frame)
            recovered = decode(ciphertext[1:], chart_ranks, setting)
            assert recovered == plain and encode(recovered, setting, chart, seed_frame) == ciphertext
            for other in MENU:
                if setting != other:
                    assert decode(ciphertext[1:], chart_ranks, other) != plain
            changed_letter = ALPHABET[(RANK[plain[0]] + 1) % 83]
            assert encode(changed_letter + plain[1:], setting, chart, seed_frame) != ciphertext
    return {
        "packet_round_trips": len(MENU),
        "body_round_trips": len(MENU) * len(truths),
        "alphabet_probes": len(MENU),
        "hand_vectors": HAND_VECTORS,
        "wrong_setting_mismatches": len(MENU) * (len(MENU) - 1) * (len(truths) + 1),
        "mutation_mismatches": len(MENU) * (len(truths) + 1),
        "chart": chart,
        "body_lengths": PLANT_LENGTHS,
    }


def pin(path, payload):
    return {
        "path": str(path.relative_to(ROOT)),
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }


def load_inputs():
    csv_bytes = CSV_PATH.read_bytes()
    physical_bytes = PHYSICAL_PATH.read_bytes()
    values = {name: [] for name in NAMES}
    digits = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        name, glyph = row["message"], row["digits_base5"]
        assert int(row["index"]) == len(values[name])
        assert len(glyph) == 3 and set(glyph) <= set("01234")
        values[name].append(int(row["value"]))
        digits[name].append(int(glyph, 5))

    physical = json.loads(physical_bytes)["messages"]
    physical_rows = {
        name: [triangle["value"] for triangle in triangles(physical[name]["rows"])]
        for name in NAMES
    }
    assert values == digits == physical_rows
    assert all(row[1] == 66 and len(row) >= 3 for row in values.values())
    assert all(a != b for row in values.values() for a, b in zip(row[1:], row[2:]))
    chart = sorted({glyph for row in values.values() for glyph in row[1:]})
    assert len(chart) == 83
    pins = [pin(CSV_PATH, csv_bytes), pin(PHYSICAL_PATH, physical_bytes)]
    return values, physical_rows, chart, pins


def run_menu(packet, reference, chart, fixed_prefix=1):
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    decoded = {}
    for setting in MENU:
        texts = {}
        for name, row in packet.items():
            plain = decode(row[fixed_prefix:], chart_ranks, setting)
            assert encode(plain, setting, chart, row[:fixed_prefix]) == reference[name], (setting, name)
            texts[name] = plain
        decoded[setting] = texts
    return decoded


def describe(text):
    matches = list(PLAIN_RUN.finditer(text))
    longest = max(matches, key=lambda match: len(match[0]), default=None)
    return {
        "cells": len(text),
        "letters_or_space": sum(len(match[0]) for match in matches),
        "longest_letter_space_run": len(longest[0]) if longest else 0,
    }


def generate_nulls(eyes, chart):
    rng = random.Random(PRIMARY_SEED)
    menus, metadata = [], []
    bodies = [eyes[name][1:] for name in NAMES]
    for _ in range(NULL_COUNT):
        seed = rng.getrandbits(64)
        shuffled, attempts = constrained_shuffle(bodies, seed)
        packet = {}
        changed = 0
        for name, original, shuffled_body in zip(NAMES, bodies, shuffled):
            assert Counter(original) == Counter(shuffled_body)
            assert all(a != b for a, b in zip(shuffled_body, shuffled_body[1:]))
            packet[name] = eyes[name][:1] + shuffled_body
            changed += sum(a != b for a, b in zip(original, shuffled_body))
        menus.append(run_menu(packet, packet, chart))
        metadata.append({"seed": seed, "attempts": attempts, "changed_cells": changed})
    return menus, metadata


def reading_sample(nulls):
    candidates = []
    for replicate, menu in enumerate(nulls[3:], start=4):
        for setting_index, (setting, bodies) in enumerate(menu.items()):
            for body_index, (name, plain) in enumerate(bodies.items()):
                run = describe(plain)["longest_letter_space_run"]
                candidates.append((-run, replicate, setting_index, body_index, setting, name))
    return [
        {"replicate": replicate, "setting": setting, "body": name, "run": -run}
        for run, replicate, _, _, setting, name in sorted(candidates)[:10]
    ]


def save(path, data):
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.write_bytes(payload)
    return pin(path, payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plants-only", action="store_true")
    args = parser.parse_args()
    start = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip().encode("utf-8")
    plants = verify_plants()
    if args.plants_only:
        print(json.dumps(plants, indent=2))
        return
    eyes, reference, chart, pins = load_inputs()
    eye_texts = run_menu(eyes, reference, chart)
    nulls, null_metadata = generate_nulls(eyes, chart)
    eye_stats = {setting: {name: describe(s) for name, s in bodies.items()} for setting, bodies in eye_texts.items()}
    null_stats = [
        {setting: {name: describe(s) for name, s in bodies.items()} for setting, bodies in packet.items()}
        for packet in nulls
    ]
    output = save(BULK / "outputs.json", {"eyes": eye_texts, "nulls": nulls})
    receipt = {
        "command": "python3 -B scripts/work/W079/trial.py",
        "python": sys.version.split()[0],
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "scripts": [pin(path, path.read_bytes()) for path in (Path(__file__).resolve(), HERE / "replay.py")],
        "input_pins": pins,
        "chart": chart,
        "alphabet": ALPHABET,
        "menu": MENU,
        "plants": plants,
        "raw_frames": {name: row[0] for name, row in eyes.items()},
        "body_lengths": {name: len(row) - 1 for name, row in eyes.items()},
        "eye_replays": len(MENU) * len(NAMES),
        "null_replays": len(MENU) * len(NAMES) * len(nulls),
        "eye_stats": eye_stats,
        "null_stats": null_stats,
        "null_packets": null_metadata,
        "null_reading_sample_after_first_three": reading_sample(nulls),
        "output": output,
        "elapsed_seconds": time.perf_counter() - start,
    }
    save(RECEIPTS / "trial.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("eye_replays", "null_replays", "elapsed_seconds")}))


if __name__ == "__main__":
    main()
