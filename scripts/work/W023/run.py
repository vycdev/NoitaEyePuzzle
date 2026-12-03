#!/usr/bin/env python3
"""Reproduce the W023 supplied-key screen and its matched controls."""

import csv
import hashlib
import io
import json
import random
import statistics
import time
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
CSV_PATH = "data/derived/trigrams.csv"
JSON_PATH = "data/derived/messages.json"
OUTPUT = ROOT / "results/work/W023/RESULT.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
BODY_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
SIZE = 83
CORE = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (CORE + "".join(chr(n) for n in range(32, 127) if chr(n) not in CORE))[:SIZE]
SPACE = ALPHABET.index(" ")
KEYS = ("SALAKIELI", "KIRJOKANSI", "TAIVAANNUPPI")
POWERS = ("L", 0, 1)
SEED = 20261203023
NULL_PACKETS = 99
DRAW_CAP = 10_000
PLANTS = (
    "WE LEFT THE LAMPS ON IN THE HALL. WHEN THE RAIN STOPPED, WE WALKED HOME.",
    "I FOUND THE OLD MAP IN A DRAWER. IT SHOWED A BRIDGE ACROSS THE RIVER.",
    "PALASIMME RANNALLE ENNEN PIMEÄÄ. VENE ODOTTI LAITURIN VIERESSÄ, JA VESI OLI AIVAN TYYNI.",
    "ETSIN AVAINTA VANHAN TAMMEN ALTA. KUN LÖYSIN SEN, VEIN SEN TAKAISIN YSTÄVÄLLENI.",
    "  " + ALPHABET + " " + "A" * 82 + " " + "Z" * 83 + "  ÅÄÖ ",
)


def reset_deck(key):
    return sorted(
        range(SIZE),
        key=lambda rank: (hashlib.sha256(f"{key}/{rank}".encode("utf-8")).digest(), rank),
    )


def update(deck, index, length, power):
    cut = index + 1
    rotated = deck[cut:] + deck[:cut]
    if index != SPACE:
        return rotated, length + 1
    exponent = length if power == "L" else power
    inverse = pow(pow(2, exponent, SIZE), -1, SIZE)
    return [rotated[(inverse * pos) % SIZE] for pos in range(SIZE)], 0


def encode(text, initial, power):
    deck = initial
    length = 0
    wire = []
    for char in text:
        index = ALPHABET.index(char)
        wire.append(deck[index])
        deck, length = update(deck, index, length, power)
    return wire, deck


def decode(wire, initial, power):
    deck = initial
    length = 0
    text = []
    for glyph in wire:
        index = deck.index(glyph)
        text.append(ALPHABET[index])
        deck, length = update(deck, index, length, power)
    return "".join(text), deck


def replay(text, initial, power):
    """Re-encrypt using card-to-position maps and forward position updates."""
    positions = [initial.index(card) for card in range(SIZE)]
    length = 0
    wire = []
    for char in text:
        slot = ALPHABET.find(char)
        assert slot >= 0
        wire.append(positions.index(slot))
        stride = 1
        if char == " ":
            exponent = length if power == "L" else power
            for _ in range(exponent):
                stride = (stride + stride) % SIZE
            length = 0
        else:
            length += 1
        positions = [((old - slot - 1) * stride) % SIZE for old in positions]
    final = sorted(range(SIZE), key=positions.__getitem__)
    return wire, final


def check_controls(cells):
    assert len(set(ALPHABET)) == SIZE
    identity = list(range(SIZE))
    examples = {"L": [1, 3, 33, 76], 0: [1, 3, 33, 36], 1: [1, 3, 33, 35]}
    for power, expected in examples.items():
        wire, final = encode("BB C", identity, power)
        assert wire == expected
        assert replay("BB C", identity, power) == (expected, final)
        assert decode(expected, identity, power) == ("BB C", final)

    for cell in cells:
        deck, power = cell["reset_deck"], cell["power"]
        for text in PLANTS:
            wire, final = encode(text, deck, power)
            assert replay(text, deck, power) == (wire, final)
            assert decode(wire, deck, power) == (text, final)
    return {
        "known_answer_traces": len(examples),
        "plant_round_trips": len(cells) * len(PLANTS),
        "plant_characters": len(cells) * sum(map(len, PLANTS)),
        "plant_texts": PLANTS,
    }


def has_double(wire):
    return any(left == right for left, right in zip(wire, wire[1:]))


def read_bodies():
    paths = (CSV_PATH, JSON_PATH)
    raw = {path: (ROOT / path).read_bytes() for path in paths}
    rows = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(raw[CSV_PATH].decode("utf-8"))):
        body = rows[row["message"]]
        assert int(row["index"]) == len(body)
        glyph = int(row["value"])
        assert glyph == int(row["digits_base5"], 5)
        body.append(glyph)
    message_json = json.loads(raw[JSON_PATH])["messages"]
    assert all(rows[name] == message_json[name]["values"] for name in NAMES)
    bodies = [rows[name][1:] for name in NAMES]
    assert tuple(map(len, bodies)) == BODY_LENGTHS
    assert all(body[0] == 66 and not has_double(body) for body in bodies)
    chart = sorted({glyph for body in bodies for glyph in body})
    assert len(chart) == SIZE
    rank = {glyph: index for index, glyph in enumerate(chart)}
    return (
        [[rank[glyph] for glyph in body] for body in bodies],
        {
            "files": {path: hashlib.sha256(raw[path]).hexdigest() for path in paths},
            "glyph_chart": chart,
            "frames_removed": {name: rows[name][0] for name in NAMES},
            "body_lengths": dict(zip(NAMES, BODY_LENGTHS)),
        },
    )


def matched_shuffle(original, rng):
    for attempt in range(1, DRAW_CAP + 1):
        wire = original.copy()
        rng.shuffle(wire)
        if not has_double(wire):
            assert len(wire) == len(original) and Counter(wire) == Counter(original)
            return wire, attempt
    raise RuntimeError("UNKNOWN: matched shuffle draw cap exhausted")


def profile(text):
    run = longest = core = 0
    for char in text:
        if char in CORE:
            core += 1
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return {"core": core, "spaces": text.count(" "), "longest_core_run": longest}


def packet_profile(decoded):
    profiles = [profile(text) for text in decoded.values()]
    return {
        "core": sum(row["core"] for row in profiles),
        "spaces": sum(row["spaces"] for row in profiles),
        "longest_core_run": max(row["longest_core_run"] for row in profiles),
    }


def checked_decode(bodies, cell):
    initial, power = cell["reset_deck"], cell["power"]
    decoded = {}
    for name, wire in zip(NAMES, bodies):
        text, final = decode(wire, initial, power)
        assert replay(text, initial, power) == (wire, final), (name, cell["key"], power)
        decoded[name] = text
    return decoded


def run_nulls(bodies, cells):
    rng = random.Random(SEED)
    digest = hashlib.sha256()
    attempts = []
    whole_menu_witness = {"longest_core_run": -1}
    for packet_index in range(1, NULL_PACKETS + 1):
        shuffled = []
        for body in bodies:
            wire, draws = matched_shuffle(body, rng)
            attempts.append(draws)
            shuffled.append(wire)
            digest.update(bytes(wire))
        for cell in cells:
            decoded = checked_decode(shuffled, cell)
            cell["null_profiles"].append(packet_profile(decoded))
            for name, body in decoded.items():
                run = profile(body)["longest_core_run"]
                if run > whole_menu_witness["longest_core_run"]:
                    whole_menu_witness = {
                        "packet": packet_index,
                        "key": cell["key"],
                        "power": cell["power"],
                        "message": name,
                        "longest_core_run": run,
                        "text": body,
                    }
    for cell in cells:
        profiles = cell["null_profiles"]
        cell["null_summary"] = {}
        for metric in profiles[0]:
            series = [row[metric] for row in profiles]
            cell["null_summary"][metric] = [min(series), statistics.median(series), max(series)]
    return {
        "seed": SEED,
        "packets": NULL_PACKETS,
        "shuffled_bodies": len(attempts),
        "draws": sum(attempts),
        "max_draws_for_one_body": max(attempts),
        "ordered_rank_bodies_sha256": digest.hexdigest(),
        "whole_menu_longest_core_run_body": whole_menu_witness,
    }


def main():
    start = time.monotonic()
    cells = [
        {"key": key, "power": power, "reset_deck": reset_deck(key), "null_profiles": []}
        for key in KEYS
        for power in POWERS
    ]
    controls = check_controls(cells)
    bodies, inputs = read_bodies()
    for cell in cells:
        decoded = checked_decode(bodies, cell)
        cell["eye_text"] = decoded
        cell["eye_profile"] = packet_profile(decoded)
    nulls = run_nulls(bodies, cells)
    result = {
        "regenerate": "python3 -B scripts/work/W023/run.py",
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "inputs": inputs,
        "alphabet": ALPHABET,
        "message_order": NAMES,
        "control_checks": controls,
        "eye_replays": len(NAMES) * len(cells),
        "null_replays": len(NAMES) * len(cells) * NULL_PACKETS,
        "nulls": nulls,
        "cells": cells,
        "elapsed_seconds": time.monotonic() - start,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{OUTPUT.relative_to(ROOT)} in {result['elapsed_seconds']:.3f}s")


if __name__ == "__main__":
    main()
