"""Run the frozen W066 supplied-key menu and matched shuffled packets."""

import csv
import hashlib
import io
import itertools
import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle

NOTE = ROOT / "notes/work/WORK_W066.md"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
PHYSICAL_PATH = ROOT / "data/derived/messages.json"
GENERATED = ROOT / "generated/work_W066/scratch"
RESULTS = ROOT / "results/work/W066"
MODULUS = 83
CORE = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (CORE + "".join(chr(i) for i in range(32, 127) if chr(i) not in CORE))[:MODULUS]
PRINTED = {
    "1929-17": (3, 2, 3, 1, 2, 3, 2, 4, 2, 6, 1, 2, 1, 3, 2, 1, 5),
    "1930-23": (6, 9, 8, 10, 6, 9, 7, 8, 10, 7, 9, 8, 10, 6, 7, 9, 10, 5, 7, 6, 5, 7, 10),
}
KEYWORDS = ("SAMMAS", "KIRJOKANSI")
MASTER_SEED = 20261203066
NULL_COUNT = 99
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PLANT_BODY_TEXT = (
    "THE SENTRY OPENED THE SMALL GATE AT DAWN. TWO RIDERS WAITED IN THE RAIN "
    "WHILE SHE LOOKED FOR THEIR NAMES IN THE BOOK. ",
    "VARTIJA AVASI PORTIN AAMUNKOITTEESSA. KAKSI RATSASTAJAA ODOTTAA SATEESSA, "
    "KUN HÄN ETSI HEIDÄN NIMIÄÄN KIRJASTA. ",
)


def menu():
    for schedule_name, keyword in itertools.product(PRINTED, KEYWORDS):
        steps = PRINTED[schedule_name]
        yield schedule_name, keyword, "printed", steps
        yield schedule_name, keyword, "reversed", steps[::-1]


def mixed_ranks(keyword):
    head = (ALPHABET.index(letter) for letter in keyword)
    return list(dict.fromkeys(itertools.chain(head, range(MODULUS))))


def decode(body, keyword, schedule, chart):
    inverse = {chart[rank]: i for i, rank in enumerate(mixed_ranks(keyword))}
    result = []
    shift = 0
    for glyph, increment in zip(body, itertools.cycle(schedule)):
        result.append(ALPHABET[(inverse[glyph] - shift) % MODULUS])
        shift = (shift + increment) % MODULUS
    return "".join(result)


def core_stats(text):
    return {
        "noncore_cells": sum(symbol not in CORE for symbol in text),
        "longest_core_run": max(map(len, re.findall(r"[A-ZÅÄÖ ]+", text)), default=0),
    }


def read_eyes():
    raw_bytes = CSV_PATH.read_bytes()
    panels = {name: [] for name in NAMES}
    for item in csv.DictReader(io.StringIO(raw_bytes.decode("utf-8"))):
        panel = panels[item["message"]]
        assert int(item["index"]) == len(panel)
        assert int(item["value"]) == int(item["digits_base5"], 5)
        panel.append(int(item["value"]))
    physical = replay.physical_panels(PHYSICAL_PATH)
    assert panels == physical
    bodies = {name: row[1:] for name, row in panels.items()}
    chart = sorted({glyph for body in bodies.values() for glyph in body})
    assert tuple(map(len, bodies.values())) == LENGTHS
    assert len(chart) == MODULUS
    assert all(body[0] == 66 and no_double(body) for body in bodies.values())
    return bodies, {name: row[1:] for name, row in physical.items()}, chart


def no_double(body):
    return all(a != b for a, b in zip(body, body[1:]))


def plants():
    chart = [x for x in range(125) if x % 3 != 1][:MODULUS]
    assert len(chart) == len(set(ALPHABET)) == MODULUS
    assert ALPHABET == replay.SYMBOLS
    assert mixed_ranks("SAMMAS")[:4] == [18, 0, 12, 1]
    assert mixed_ranks("KIRJOKANSI")[:8] == [10, 8, 17, 9, 14, 0, 13, 18]
    assert [(len(s), sum(s)) for s in PRINTED.values()] == [(17, 43), (23, 179)]
    texts = dict(zip(NAMES, ((PLANT_BODY_TEXT[i % 2] + ALPHABET)[:length]
                              for i, length in enumerate(LENGTHS))))
    texts[NAMES[-1]] = ALPHABET + texts[NAMES[-1]][MODULUS:]
    assert tuple(map(len, texts.values())) == LENGTHS
    assert set().union(*map(set, texts.values())) == set(ALPHABET)
    checks = []
    for schedule_name, keyword, orientation, schedule in menu():
        for name, text in texts.items():
            body = replay.encode(text, keyword, schedule, chart)
            assert decode(body, keyword, schedule, chart) == text, (keyword, orientation, name)
            assert decode(body, keyword, schedule[::-1], chart) != text
        checks.append((schedule_name, keyword, orientation, len(texts)))
    return checks


def run_menu(bodies, reference, chart):
    trials = []
    for schedule_name, keyword, orientation, schedule in menu():
        texts = {}
        for name, body in bodies.items():
            text = decode(body, keyword, schedule, chart)
            assert replay.encode(text, keyword, schedule, chart) == reference[name]
            texts[name] = text
        trials.append({
            "schedule": schedule_name, "keyword": keyword, "orientation": orientation,
            "plaintexts": texts, "body_diagnostics": {name: core_stats(text) for name, text in texts.items()},
        })
    return trials


def pin(path):
    contents = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(contents),
            "sha256": hashlib.sha256(contents).hexdigest()}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return pin(path)


def main():
    start = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    checks = plants()
    bodies, reference, chart = read_eyes()
    eyes = run_menu(bodies, reference, chart)
    rng = random.Random(MASTER_SEED)
    nulls, null_records = [], []
    for i in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        shuffled, attempts = constrained_shuffle(list(bodies.values()), seed)
        packet = dict(zip(NAMES, shuffled))
        assert all(Counter(row) == Counter(bodies[name]) and no_double(row)
                   for name, row in packet.items())
        nulls.append(run_menu(packet, packet, chart))
        null_records.append({"packet": i, "seed": seed, "draws": attempts})
    outputs = write_json(GENERATED / "outputs.json", {"eyes": eyes, "nulls": nulls})
    receipt = {
        "command": "python3 -B scripts/work/W066/screen.py",
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "inputs": [pin(CSV_PATH), pin(PHYSICAL_PATH)],
        "chart": chart, "alphabet": ALPHABET, "lengths": LENGTHS,
        "mixed_rank_prefixes": {key: mixed_ranks(key)[:len(set(key))] for key in KEYWORDS},
        "schedules": PRINTED, "plant_checks": checks, "eye_replays": len(eyes) * len(NAMES),
        "null_replays": len(nulls) * len(eyes) * len(NAMES), "master_seed": MASTER_SEED,
        "null_records": null_records, "outputs": outputs,
        "elapsed_seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "screen.json", receipt)
    print(f"Verified {receipt['eye_replays']} Eye and {receipt['null_replays']} shuffled bodies")


if __name__ == "__main__":
    main()
