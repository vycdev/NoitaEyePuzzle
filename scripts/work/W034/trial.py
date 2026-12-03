"""Screen the three fixed W034 decks and replay all decoded prefixes."""

import csv
import hashlib
import io
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

from replay import encode

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle

NOTE = ROOT / "notes/work/WORK_W034.md"
EYE_CSV = ROOT / "data/derived/trigrams.csv"
OUTPUT = ROOT / "generated/work_W034/scratch/outputs.json"
RECEIPT = ROOT / "results/work/W034/receipt.json"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
KEYWORDS = ("SAMPO", "PAHA SILMÄ", "KOLMISILMÄ")
NULL_SEED = 20261203034
NULL_COUNT = 99
PLANTS = (
    "AT DAWN WE CROSSED THE BRIDGE AND WALKED ALONG THE EAST BANK "
    "THE WATER WAS STILL RISING SO WE MOVED THE BOAT TO HIGHER GROUND",
    "AAMULLA LÄHDIMME MÖKILTÄ JA KULJIMME JÄRVEN RANTAA PITKIN "
    "YÖN SADE OLI NOSTANUT VETTÄ JA POLKU KATOSI VÄHÄN ENNEN SILTAA",
    "THE CLERK CHECKED THE LABELS ON THE CRATES AND LOCKED THE STOREHOUSE "
    "BEFORE LEAVING SHE LEFT A NOTE ON THE DOOR WITH THE DELIVERY TIMES "
    + ALPHABET,
)


def reset_deck(keyword):
    front = list(dict.fromkeys(ALPHABET.index(letter) for letter in keyword))
    return front + [rank for rank in range(83) if rank not in front]


def decode(body, keyword, glyph_ranks):
    deck = reset_deck(keyword)
    plaintext = []
    failure = None
    for index, glyph in enumerate(body):
        rank = glyph_ranks[glyph]
        position = deck.index(rank)
        plain_rank = position - 4
        if not 0 <= plain_rank < len(ALPHABET):
            failure = {
                "body_cell": index,
                "glyph": glyph,
                "chart_rank": rank,
                "deck_index": position,
                "implied_rank": plain_rank,
            }
            break
        plaintext.append(ALPHABET[plain_rank])
        deck = deck[position:] + deck[3:position] + deck[:3][::-1]
    return {"plaintext": "".join(plaintext), "first_illegal": failure}


def decode_and_replay(body, keyword, chart, glyph_ranks):
    result = decode(body, keyword, glyph_ranks)
    emitted, deck = encode(result["plaintext"], keyword, chart)
    assert emitted == body[:len(emitted)]
    failure = result["first_illegal"]
    if failure is None:
        assert len(emitted) == len(body)
    else:
        assert failure["body_cell"] == len(emitted)
        observed = body[len(emitted)]
        assert failure["glyph"] == observed
        assert failure["deck_index"] == deck.index(observed)
        assert failure["implied_rank"] == deck.index(observed) - 4
        assert not 4 <= deck.index(observed) <= 33
    return result


def no_doubles(body):
    return all(left != right for left, right in zip(body, body[1:]))


def verify_plants():
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    assert len(chart) == len(set(chart)) == 83
    glyph_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    checks = []
    for keyword, plain in zip(KEYWORDS, PLANTS):
        body, _ = encode(plain, keyword, chart)
        assert no_doubles(body)
        result = decode_and_replay(body, keyword, chart, glyph_ranks)
        assert result == {"plaintext": plain, "first_illegal": None}
        checks.append({"keyword": keyword, "cells": len(body), "exact": True})

    prefix = "A Z"
    body, deck = encode(prefix, KEYWORDS[0], chart)
    body.extend((deck[34], deck[35]))
    assert no_doubles(body)
    witness = decode_and_replay(body, KEYWORDS[0], chart, glyph_ranks)
    assert witness["plaintext"] == prefix
    assert witness["first_illegal"] == {
        "body_cell": 3,
        "glyph": deck[34],
        "chart_rank": glyph_ranks[deck[34]],
        "deck_index": 34,
        "implied_rank": 30,
    }
    return {"plants": checks, "illegal_witness": {"body": body, **witness}}


def read_eye(csv_bytes):
    rows = {name: [] for name in NAMES}
    for record in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        row = rows[record["message"]]
        assert int(record["index"]) == len(row)
        glyph = int(record["value"])
        digits = record["digits_base5"]
        assert len(digits) == 3 and glyph == int(digits, 5)
        row.append(glyph)
    bodies = {name: rows[name][1:] for name in NAMES}
    assert all(body and body[0] == 66 and no_doubles(body) for body in bodies.values())
    return bodies


def run_menu(bodies, chart, glyph_ranks):
    return {
        keyword: {
            name: decode_and_replay(body, keyword, chart, glyph_ranks)
            for name, body in bodies.items()
        }
        for keyword in KEYWORDS
    }


def packet_stats(menu):
    stats = {}
    for keyword, results in menu.items():
        lengths = [len(row["plaintext"]) for row in results.values()]
        stats[keyword] = {
            "complete_bodies": sum(row["first_illegal"] is None for row in results.values()),
            "longest_prefix": max(lengths),
            "total_prefix_cells": sum(lengths),
        }
    return stats


def write_json(path, data):
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return {
        "path": str(path.relative_to(ROOT)),
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }


def main():
    started = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    controls = verify_plants()
    csv_bytes = EYE_CSV.read_bytes()
    eye = read_eye(csv_bytes)
    chart = sorted({glyph for body in eye.values() for glyph in body})
    assert len(chart) == 83
    glyph_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    eye_menu = run_menu(eye, chart, glyph_ranks)

    master_rng = random.Random(NULL_SEED)
    histograms = {name: Counter(body) for name, body in eye.items()}
    null_outputs, null_receipts = [], []
    for replicate in range(1, NULL_COUNT + 1):
        seed = master_rng.getrandbits(64)
        shuffled, attempts = constrained_shuffle(eye.values(), seed)
        null_bodies = dict(zip(eye, shuffled))
        for name, body in null_bodies.items():
            assert Counter(body) == histograms[name] and no_doubles(body)
        menu = run_menu(null_bodies, chart, glyph_ranks)
        null_outputs.append({"replicate": replicate, "menu": menu})
        null_receipts.append({
            "replicate": replicate,
            "seed": seed,
            "shuffle_attempts": dict(zip(eye, attempts)),
            "menu_stats": packet_stats(menu),
        })

    output = write_json(OUTPUT, {"eye": eye_menu, "nulls": null_outputs})
    receipt = {
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "input_sha256": hashlib.sha256(csv_bytes).hexdigest(),
        "python": sys.version.split()[0],
        "alphabet": ALPHABET,
        "chart": chart,
        "body_lengths": {name: len(row) for name, row in eye.items()},
        "initial_deck_fronts": {key: reset_deck(key)[:34] for key in KEYWORDS},
        "controls": controls,
        "eye_stats": packet_stats(eye_menu),
        "eye": eye_menu,
        "null_master_seed": NULL_SEED,
        "nulls": null_receipts,
        "output": output,
        "seconds": time.perf_counter() - started,
    }
    write_json(RECEIPT, receipt)
    print(json.dumps({
        "controls": controls,
        "eye_stats": receipt["eye_stats"],
        "null_packets": len(null_receipts),
        "seconds": receipt["seconds"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
