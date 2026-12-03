"""Screen the fixed W037 melody feedback rule and its two decoys."""

import csv
import hashlib
import io
import json
import random
import re
import sys
import time
from collections import Counter
from itertools import accumulate, cycle
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts/work/W004"))
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle
from replay import read_trigram_digits
from trial import ALPHABET, PLANT_TEXT

CSV_PATH = ROOT / "data/derived/trigrams.csv"
NOTE = ROOT / "notes/work/WORK_W037.md"
OUTPUT = ROOT / "generated/work_W037/scratch/outputs.json"
RECEIPT = ROOT / "results/work/W037/receipt.json"
PRINTED = (7, 3, 7, 4, 9, 4, 0, 11, 8, 5)
MENU = {"printed": PRINTED, "reversed": PRINTED[::-1], "zero_pitch": (0,) * 10}
KNOWN = {
    "printed": [0, 8, 20, 66],
    "reversed": [0, 6, 21, 74],
    "zero_pitch": [0, 1, 3, 32],
}
SIZE = len(ALPHABET)
PLAIN_RANK = {letter: rank for rank, letter in enumerate(ALPHABET)}
ORDINARY_RUN = re.compile(r"""[A-Za-zÅÄÖåäö0-9 .,;:!?'"()-]+""")
NULL_COUNT = 99
MASTER_SEED = 20261203037


def decode(glyphs, steps, chart_rank):
    phase = previous = 0
    letters = []
    for glyph, pitch in zip(glyphs, cycle(steps)):
        current = chart_rank[glyph]
        letters.append(ALPHABET[(current - phase - previous) % SIZE])
        phase = (phase + pitch) % SIZE
        previous = current
    return "".join(letters)


def encode_independently(plain, steps, chart):
    """Unroll the recurrence using the sum of all phase values through each cell."""
    out = []
    for position, plain_sum in enumerate(accumulate(PLAIN_RANK[ch] for ch in plain)):
        rotations = sum(
            (position - earlier) * steps[earlier % len(steps)]
            for earlier in range(position)
        )
        out.append(chart[(plain_sum + rotations) % SIZE])
    return out


def plant_controls():
    assert SIZE == len(PLAIN_RANK) == 83
    identity = list(range(SIZE))
    sparse = [glyph for glyph in range(125) if glyph % 3 != 1][:SIZE]
    identity_rank = {glyph: rank for rank, glyph in enumerate(identity)}
    sparse_rank = {glyph: rank for rank, glyph in enumerate(sparse)}
    for setting, steps in MENU.items():
        expected = KNOWN[setting]
        assert encode_independently("ABC ", steps, identity) == expected
        assert decode(expected, steps, identity_rank) == "ABC "
        for plain in PLANT_TEXT[:2]:
            cipher = encode_independently(plain, steps, sparse)
            recovered = decode(cipher, steps, sparse_rank)
            assert recovered == plain and encode_independently(recovered, steps, sparse) == cipher
            for other, wrong_steps in MENU.items():
                if setting != other:
                    assert decode(cipher, wrong_steps, sparse_rank) != plain


def no_doubles(body):
    return all(left != right for left, right in zip(body, body[1:]))


def read_values(csv_bytes):
    values = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        body = values[row["message"]]
        assert int(row["index"]) == len(body)
        body.append(int(row["value"]))
    assert all(len(body) > 1 and body[1] == 66 and no_doubles(body[1:]) for body in values.values())
    return values


def longest_run(plain):
    return max((len(found[0]) for found in ORDINARY_RUN.finditer(plain)), default=0)


def run_menu(bodies, reference, chart):
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    outputs = {}
    diagnostics = {}
    for setting, steps in MENU.items():
        outputs[setting] = {}
        for name, body in bodies.items():
            plain = decode(body, steps, chart_rank)
            assert encode_independently(plain, steps, chart) == reference[name], (setting, name)
            outputs[setting][name] = plain
        diagnostics[setting] = {
            "letter_space_cells": sum(ch in ALPHABET[:30] for plain in outputs[setting].values() for ch in plain),
            "longest_runs": {name: longest_run(plain) for name, plain in outputs[setting].items()},
        }
    return outputs, diagnostics


def readout_selection(nulls):
    selection = {}
    for setting in MENU:
        rows = [
            {"replicate": null["replicate"], "body": name, "run": length}
            for null in nulls
            for name, length in null["diagnostics"][setting]["longest_runs"].items()
        ]
        rows.sort(key=lambda row: -row["run"])
        selection[setting] = [
            row for index, row in enumerate(rows) if index < 3 or row["run"] >= 50
        ]
    return selection


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, payload):
    data = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": sha256(data)}


def main():
    started = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    plant_controls()

    csv_bytes = CSV_PATH.read_bytes()
    values = read_values(csv_bytes)
    by_digits = read_trigram_digits(CSV_PATH)
    assert values == by_digits
    bodies = {name: body[1:] for name, body in values.items()}
    reference = {name: body[1:] for name, body in by_digits.items()}
    chart = sorted({glyph for body in bodies.values() for glyph in body})
    assert len(chart) == SIZE
    outputs, eye_diagnostics = run_menu(bodies, reference, chart)

    null_outputs, nulls = [], []
    rng = random.Random(MASTER_SEED)
    histograms = {name: Counter(body) for name, body in bodies.items()}
    for replicate in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        shuffled, attempts = constrained_shuffle(bodies.values(), seed)
        packet = dict(zip(bodies, shuffled))
        assert all(Counter(body) == histograms[name] and no_doubles(body) for name, body in packet.items())
        plain, diagnostics = run_menu(packet, packet, chart)
        null_outputs.append(plain)
        nulls.append({
            "replicate": replicate,
            "seed": seed,
            "attempts": dict(zip(bodies, attempts)),
            "changed_cells": sum(
                left != right for name, body in bodies.items() for left, right in zip(body, packet[name])
            ),
            "diagnostics": diagnostics,
        })

    output = write_json(OUTPUT, {"eyes": outputs, "nulls": null_outputs})
    receipt = {
        "command": "python3 -B scripts/work/W037/screen.py",
        "python": sys.version.split()[0],
        "protocol_sha256": sha256(protocol.encode("utf-8")),
        "input": {"path": str(CSV_PATH.relative_to(ROOT)), "bytes": len(csv_bytes), "sha256": sha256(csv_bytes)},
        "raw_frame": {name: body[0] for name, body in values.items()},
        "body_lengths": {name: len(body) for name, body in bodies.items()},
        "chart": chart,
        "alphabet": ALPHABET,
        "pitch_menu": MENU,
        "plant_known_ranks": KNOWN,
        "plant_long_lengths": list(map(len, PLANT_TEXT[:2])),
        "plant_roundtrips": len(MENU) * 3,
        "plant_wrong_setting_checks": len(MENU) * (len(MENU) - 1) * 2,
        "eye_replays": len(MENU) * len(bodies),
        "null_replays": len(MENU) * len(bodies) * NULL_COUNT,
        "eye_diagnostics": eye_diagnostics,
        "null_count": NULL_COUNT,
        "null_master_seed": MASTER_SEED,
        "nulls": nulls,
        "null_readout_selection": readout_selection(nulls),
        "output": output,
        "elapsed_seconds": time.perf_counter() - started,
    }
    pin = write_json(RECEIPT, receipt)
    print(json.dumps({**pin, "elapsed_seconds": receipt["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
