"""Run the six fixed W238 repeat-sign trials and their controls."""

import csv
import hashlib
import json
import random
import sys
import unicodedata
from collections import Counter
from itertools import product
from pathlib import Path
from time import perf_counter, process_time

import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W060"))
from solver import ALPHABET, LENGTHS

NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
HEADS = ("SOKEA", "UMPISILMÄ", "")
RESERVED = ((82,), (81, 82))
MENU = tuple(product(HEADS, RESERVED))
RANKS = frozenset(range(len(ALPHABET)))
CSV = ROOT / "data/derived/trigrams.csv"
GEOMETRY = ROOT / "data/derived/messages.json"
REFERENCES = ROOT / "data/reference_texts/kalevala_manifest.json"
OUTPUT = ROOT / "results/work/W238/screen.json"
TRIAL_TEXT = "AABBBCCCCDDDDD "
SEED = 20261204238
NULL_COUNT = 39
MAX_DRAWS = 10_000
SOURCE_CHARS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ")
SOURCE_BOUNDS = {
    "Finnish": ("  Mieleni minun tekevi,\n", "\n*** END OF THE PROJECT GUTENBERG EBOOK KALEVALA"),
    "English": ("In primeval times, a maiden,\n", "\nEPILOGUE\n"),
}


def decode(wire, literals, reserved):
    last = None
    phase = 0
    plaintext = []
    for rank in wire:
        if rank in reserved:
            if last is None:
                return "".join(plaintext), "initial_marker"
            if rank != reserved[phase]:
                return "".join(plaintext), "marker_phase"
            phase = (phase + 1) % len(reserved)
        else:
            letter = literals[rank]
            if letter == last:
                return "".join(plaintext), "ordinary_repeat"
            last, phase = letter, 0
        plaintext.append(last)
    return "".join(plaintext), None


def encode(text, literal_ranks, reserved):
    last = None
    phase = 0
    wire = []
    for letter in text:
        if letter == last:
            wire.append(reserved[phase])
            phase = (phase + 1) % len(reserved)
        else:
            wire.append(literal_ranks[letter])
            last, phase = letter, 0
    return wire


def make_chart(head, reserved):
    mixed = list(dict.fromkeys(head + ALPHABET))
    ordinary = sorted(RANKS.difference(reserved))
    return dict(zip(ordinary, mixed)), mixed[len(ordinary):]


def check(wire, head, reserved, chart):
    text, error = decode(wire, chart, reserved)
    assert replay.expand(wire, ALPHABET, head, reserved) == (text, error)
    inverse = {letter: rank for rank, letter in chart.items()}
    prefix = wire[:len(text)]
    assert encode(text, inverse, reserved) == prefix
    assert replay.encode(text, ALPHABET, head, reserved) == prefix
    return text, error


def sha256(blob):
    return hashlib.sha256(blob).hexdigest()


def source_texts():
    streams = {}
    for entry in json.loads(REFERENCES.read_text(encoding="utf-8")):
        language = entry["language"]
        path = ROOT / entry["path"]
        blob = path.read_bytes()
        assert len(blob) == entry["size_bytes"] and sha256(blob) == entry["sha256"]
        text = blob.decode("utf-8-sig").replace("\r\n", "\n")
        first, end = SOURCE_BOUNDS[language]
        start = text.index(first)
        poem = unicodedata.normalize("NFC", text[start:text.index(end, start)]).upper()
        stream = " ".join("".join(
            letter for letter in poem if letter in SOURCE_CHARS or letter.isspace()
        ).split())
        streams[language] = stream
    assert set(streams) == set(SOURCE_BOUNDS)
    return streams


def eye_bodies():
    physical = replay.physical_cells(GEOMETRY, NAMES)
    csv_panels = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            records = csv_panels[row["message"]]
            assert int(row["index"]) == len(records)
            records.append({
                "row_pair": int(row["row_pair"]), "type": row["type"],
                "digits_base5": row["digits_base5"], "value": int(row["value"]),
            })
    for name, physical_body in zip(NAMES, physical):
        assert len(csv_panels[name]) == len(physical_body)
        for stored, derived in zip(csv_panels[name], physical_body):
            assert all(derived[field] == value for field, value in stored.items())
    glyph_chart = sorted({cell["value"] for panel in physical for cell in panel[1:]})
    assert len(glyph_chart) == len(RANKS) == 83
    ranks = {glyph: rank for rank, glyph in enumerate(glyph_chart)}
    bodies = [[ranks[cell["value"]] for cell in panel[1:]] for panel in physical]
    assert tuple(map(len, bodies)) == LENGTHS
    assert all(glyph_chart[wire[0]] == 66 and no_double(wire) for wire in bodies)
    return glyph_chart, bodies, physical


def no_double(wire):
    return all(left != right for left, right in zip(wire, wire[1:]))


def plant_controls(streams):
    plants = []
    for i, (head, reserved) in enumerate(MENU):
        chart, _ = make_chart(head, reserved)
        inverse = {letter: rank for rank, letter in chart.items()}
        language = ("Finnish", "English")[i % 2]
        offsets = [1200 + 3000 * i + 257 * j for j in range(len(LENGTHS))]
        texts = [streams[language][start:start + size] for start, size in zip(offsets, LENGTHS)]
        texts[0] = TRIAL_TEXT + texts[0][len(TRIAL_TEXT):-3] + "AAA"
        texts[1] = "AAA" + texts[1][3:]
        wires = [replay.encode(text, ALPHABET, head, reserved) for text in texts]
        assert tuple(map(len, wires)) == LENGTHS
        for wire, text in zip(wires, texts):
            assert check(wire, head, reserved, chart) == (text, None)

        assert wires[0][:5] == [inverse["A"], reserved[0], inverse["B"],
                                reserved[0], reserved[-1]]
        assert wires[1][:3] == [inverse["A"], reserved[0], reserved[-1]]
        decoded, reject = check(wires[0] + wires[1], head, reserved, chart)
        assert (len(decoded), reject) == (LENGTHS[0], "ordinary_repeat")
        checks = [
            ("initial marker after reset", 1, 0, reserved[0], "initial_marker"),
            ("duplicate literal", 0, 1, inverse["A"], "ordinary_repeat"),
            ("duplicate literal after marker", 0, 2, inverse["A"], "ordinary_repeat"),
        ]
        if len(reserved) == 2:
            checks += [
                ("second marker first", 0, 1, reserved[1], "marker_phase"),
                ("first marker twice", 0, 4, reserved[0], "marker_phase"),
            ]
        for _, body, index, substitution, error in checks:
            corrupt = wires[body].copy()
            corrupt[index] = substitution
            assert check(corrupt, head, reserved, chart) == (texts[body][:index], error)
        plants.append({
            "head": head, "reserved": reserved, "language": language, "offsets": offsets,
            "bodies": len(wires), "cells": sum(map(len, wires)), "corruptions": checks,
            "double_free_bodies": sum(map(no_double, wires)),
            "adjacent_cipher_doubles": sum(
                left == right for wire in wires for left, right in zip(wire, wire[1:])
            ),
        })
    return plants


def shuffle(wire, rng):
    interior = wire[1:-1]
    for draw in range(1, MAX_DRAWS + 1):
        rng.shuffle(interior)
        candidate = [wire[0], *interior, wire[-1]]
        if no_double(candidate):
            assert Counter(candidate) == Counter(wire)
            return candidate, draw
    raise RuntimeError(f"endpoint-fixed shuffle exceeded {MAX_DRAWS} draws")


def evaluate(bodies, glyph_chart=None, physical=None):
    assert len(bodies) == len(NAMES)
    rows = []
    for head, reserved in MENU:
        chart, dropped = make_chart(head, reserved)
        panel_rows = []
        for i, (name, wire) in enumerate(zip(NAMES, bodies)):
            text, error = check(wire, head, reserved, chart)
            panel = {"name": name, "length": len(wire), "legal_prefix": len(text), "error": error}
            if physical is not None:
                panel["text"] = text
                framed = physical[i]
                recreated = [framed[0]["value"]] + [
                    glyph_chart[rank] for rank in replay.encode(text, ALPHABET, head, reserved)
                ]
                assert recreated == [cell["value"] for cell in framed[:len(recreated)]]
                if error:
                    index = len(text) + 1
                    panel["first_rejection"] = {"raw_index": index, **framed[index]}
            panel_rows.append(panel)
        rows.append({
            "head": head, "reserved": reserved, "dropped": dropped,
            "score": (sum(row["error"] is None for row in panel_rows),
                      sum(row["legal_prefix"] for row in panel_rows)),
            "panels": panel_rows,
        })
    return rows


def arm_max(rows, reserved):
    return max(row["score"] for row in rows if row["reserved"] == reserved)


def main():
    wall_start, cpu_start = perf_counter(), process_time()
    streams = source_texts()
    plants = plant_controls(streams)
    glyph_chart, bodies, physical = eye_bodies()
    eye = evaluate(bodies, glyph_chart, physical)
    rng = random.Random(SEED)
    controls = []
    for i in range(NULL_COUNT):
        shuffled, draws = zip(*(shuffle(wire, rng) for wire in bodies))
        rows = evaluate(shuffled)
        controls.append({"packet": i + 1, "attempts": draws, "menu": rows})
    comparisons = []
    for reserved in RESERVED:
        target = arm_max(eye, reserved)
        scores = [arm_max(control["menu"], reserved) for control in controls]
        inclusive = sum(score >= target for score in scores)
        raw = (inclusive + 1) / (NULL_COUNT + 1)
        comparisons.append({
            "reserved": reserved, "eye": target, "null_scores": scores, "null_at_least_eye": inclusive,
            "raw_upper": raw, "bonferroni_two_arms": min(1.0, 2 * raw),
        })
    pins = {
        str(path.relative_to(ROOT)): sha256(path.read_bytes())
        for path in (CSV, GEOMETRY, REFERENCES, Path(__file__), Path(replay.__file__))
    }
    receipt = {
        "sha256": pins, "alphabet": ALPHABET, "rank_to_value": glyph_chart, "lengths": LENGTHS,
        "source_characters": {lang: len(stream) for lang, stream in streams.items()},
        "plants": plants, "eye": eye, "null_seed": SEED, "controls": controls,
        "comparisons": comparisons, "wall_seconds": perf_counter() - wall_start,
        "cpu_seconds": process_time() - cpu_start,
    }
    OUTPUT.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")
    for row in eye:
        print(repr(row["head"]), row["reserved"], row["score"])
        for panel in row["panels"]:
            print(panel["name"], panel.get("first_rejection", "complete"), repr(panel["text"]))


if __name__ == "__main__":
    main()
