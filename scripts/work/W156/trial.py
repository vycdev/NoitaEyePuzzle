"""Run the eight fixed W156 settings and the opening-matched controls."""

import csv
import hashlib
import io
import json
import random
import re
import subprocess
import sys
import time
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from string import ascii_uppercase


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles

import plants
import replay


SIZE = 83
HEAD = ascii_uppercase + "ÅÄÖ "
ALPHABET = (HEAD + "".join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:SIZE]
WORDS = (("POND", "TREE"), ("LEDGE", "SUN"))
MASTER_SEED = 20261203156
NULL_COUNT = 39
OPENING = 24
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
OUTPUT = ROOT / "generated/work_W156"
RESULTS = ROOT / "results/work/W156"


@dataclass(frozen=True)
class Setting:
    words: tuple
    slope: int
    frame_phase: bool

    @property
    def label(self):
        phase = "frame" if self.frame_phase else "zero"
        return f"{'/'.join(self.words)} {self.slope:+d} {phase}"

    def phase(self, raw):
        return raw % SIZE if self.frame_phase else 0


MENU = [Setting(*args) for args in product(WORDS, (1, -1), (False, True))]


def build_strip(word):
    head = []
    for character in word:
        rank = ALPHABET.index(character)
        if rank not in head:
            head.append(rank)
    return head + [rank for rank in range(SIZE) if rank not in head]


def strip_arrays(words):
    strips = tuple(build_strip(word) for word in words)
    return strips, tuple([strip.index(rank) for rank in range(SIZE)] for strip in strips)


def encode(text, setting, phase, clock=0):
    (a, b), _ = strip_arrays(setting.words)
    output = []
    for start in range(0, len(text) - 1, 2):
        x, y = ALPHABET.index(text[start]), ALPHABET.index(text[start + 1])
        t = start // 2 + clock
        u = a[(x + t + phase) % SIZE]
        v = b[(y + setting.slope * t + phase) % SIZE]
        output.extend(((u + v) % SIZE, (u + 2 * v) % SIZE))
    if len(text) % 2:
        x = ALPHABET.index(text[-1])
        output.append(a[(x + len(text) // 2 + clock + phase) % SIZE])
    return output


def decode(ranks, setting, phase, clock=0, arrays=None):
    _, (inverse_a, inverse_b) = arrays or strip_arrays(setting.words)
    output = []
    for start in range(0, len(ranks) - 1, 2):
        c, d = ranks[start:start + 2]
        t = start // 2 + clock
        x = (inverse_a[(2 * c - d) % SIZE] - t - phase) % SIZE
        y = (inverse_b[(d - c) % SIZE] - setting.slope * t - phase) % SIZE
        output.extend((ALPHABET[x], ALPHABET[y]))
    if len(ranks) % 2:
        x = (inverse_a[ranks[-1]] - len(ranks) // 2 - clock - phase) % SIZE
        output.append(ALPHABET[x])
    return "".join(output)


def read_atlas():
    alias = {name[0].upper() + name[-1]: name for name in NAMES}
    pattern = re.compile(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
        r" \| (-?\d+) \| (\d+) \|",
        re.M,
    )
    windows = []
    for label, left, a, end_a, right, b, end_b, offset, length in pattern.findall(
        ATLAS.read_text(encoding="utf-8")
    ):
        a, b, end_a, end_b, offset, length = map(int, (a, b, end_a, end_b, offset, length))
        assert b - a == offset and end_a - a == end_b - b == length
        windows.append((label, alias[left], a, alias[right], b, length))
    assert [row[0] for row in windows] == [f"P{i:02d}" for i in range(1, 19)]
    return windows


def pair_partner(index, size):
    partner = index ^ 1
    return partner if partner < size else None


def copy_masks(windows, lengths):
    masks = []
    for label, left, a, right, b, width in windows:
        assert 0 <= a < a + width <= lengths[left] and 0 <= b < b + width <= lengths[right]
        eligible = []
        for i in range(width):
            partner_a = pair_partner(a + i, lengths[left])
            partner_b = pair_partner(b + i, lengths[right])
            if (partner_a is not None and a <= partner_a < a + width and
                    partner_b is not None and b <= partner_b < b + width):
                eligible.append(i)
        assert eligible == replay.independently_eligible(
            (left, a), (right, b), width, (lengths[left], lengths[right])
        )
        masks.append((label, left, a, right, b, width, eligible))
    return masks


def copy_summary(texts, masks):
    seen = {}
    rows = []
    for label, left, a, right, b, width, eligible in masks:
        equalities = [texts[left][a + i] == texts[right][b + i] for i in range(width)]
        for i in eligible:
            coordinates = tuple(sorted(((left, a + i), (right, b + i))))
            seen[coordinates] = equalities[i]
        credited = sum(equalities[i] for i in eligible)
        rows.append({
            "id": label, "eligible": len(eligible), "matches": credited,
            "excluded_edge": width - len(eligible),
            "excluded_edge_matches": sum(equalities) - credited,
        })
    return {
        "matches": sum(seen.values()), "eligible": len(seen),
        "exact_windows": [row["id"] for row in rows if row["matches"] == row["eligible"]],
        "windows": rows,
    }


def read_eye(csv_bytes):
    sequences = {name: [] for name in NAMES}
    for item in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        sequence = sequences[item["message"]]
        assert int(item["index"]) == len(sequence)
        sequence.append(int(item["value"]))
    assert tuple(len(values) - 1 for values in sequences.values()) == plants.LENGTHS
    assert all(values[1] == 66 and no_double(values[1:]) for values in sequences.values())
    return sequences


def no_double(values):
    return all(a != b for a, b in zip(values, values[1:]))


def histogram_null(sequences, seed):
    rng = random.Random(seed)
    null, attempts = {}, []
    for name in NAMES:
        values = sequences[name]
        prefix, suffix = values[:1 + OPENING], values[1 + OPENING:]
        for attempt in range(1, 10_001):
            changed = list(suffix)
            rng.shuffle(changed)
            if no_double([prefix[-1]] + changed):
                break
        else:
            raise RuntimeError(f"Constrained shuffle capped for {name} with seed {seed}")
        candidate = prefix + changed
        assert candidate[:1 + OPENING] == values[:1 + OPENING]
        assert Counter(candidate[1:]) == Counter(values[1:])
        assert no_double(candidate[1:])
        null[name] = candidate
        attempts.append(attempt)
    return null, attempts


def run_menu(sequences, chart, masks, physical=None):
    chart_index = {value: index for index, value in enumerate(chart)}
    by_name = {name: [chart_index[glyph] for glyph in values[1:]]
               for name, values in sequences.items()}
    outputs = {}
    summaries = []
    for setting in MENU:
        arrays = strip_arrays(setting.words)
        texts = {}
        for name, values in sequences.items():
            phase = setting.phase(values[0])
            text = decode(by_name[name], setting, phase, arrays=arrays)
            assert len(text) == len(values) - 1
            reencoded = [values[0]] + replay.forward(text, setting.words, setting.slope, phase, chart)
            assert reencoded == values
            if physical is not None:
                rows, slots, expected = physical[name]
                assert values == expected and replay.restore(reencoded, rows, slots) == rows
            texts[name] = text
        outputs[setting.label] = texts
        summary = copy_summary(texts, masks)
        summary["setting"] = setting.label
        summary["ascii_filler"] = sum(
            character not in HEAD for text in texts.values() for character in text
        )
        summaries.append(summary)
    return outputs, summaries


def finite_checks():
    assert ALPHABET == replay.ALPHABET and len(set(ALPHABET)) == SIZE
    known_answers = (
        (MENU[0], 0, 0, "AA", [34, 53]),
        (MENU[3], 82, 84, "AC", [34, 53]),
        (MENU[3], 82, 84, "B", [14]),
        (MENU[5], 82, 82, "BC", [17, 35]),
        (MENU[5], 82, 82, "B", [82]),
    )
    chart = list(range(SIZE))
    for setting, phase, clock, text, cipher in known_answers:
        assert encode(text, setting, phase, clock) == cipher
        assert replay.forward(text, setting.words, setting.slope, phase, chart, clock) == cipher
        assert decode(cipher, setting, phase, clock) == text
    for setting in MENU:
        seen = set()
        phase = setting.phase(82)
        for x, y in product(ALPHABET, repeat=2):
            text = x + y
            cipher = encode(text, setting, phase, 84)
            assert replay.forward(text, setting.words, setting.slope, phase, chart, 84) == cipher
            assert decode(cipher, setting, phase, 84) == text
            seen.add(tuple(cipher))
        assert len(seen) == SIZE ** 2
        for text in ALPHABET:
            cipher = encode(text, setting, phase, 84)
            assert replay.forward(text, setting.words, setting.slope, phase, chart, 84) == cipher
            assert decode(cipher, setting, phase, 84) == text
    return {"known_answers": len(known_answers), "digraphs": len(MENU) * SIZE ** 2,
            "singletons": len(MENU) * SIZE}


def plant_checks():
    chart = [rank + rank // 2 for rank in range(SIZE)]
    assert len(set(chart)) == SIZE and chart[-1] < 125
    records = []
    for index, setting in enumerate(MENU):
        texts, copies = plants.build(NAMES, index)
        copies = (("opening-24", NAMES[0], 0, NAMES[1], 0, 24),) + copies
        masks = copy_masks(copies, {name: len(text) for name, text in texts.items()})
        sequences, physical = {}, {}
        for name, frame in zip(NAMES, plants.FRAMES):
            encrypted = [chart[rank] for rank in encode(texts[name], setting, setting.phase(frame))]
            raw = [frame] + encrypted
            rows = replay.synthetic_rows(raw)
            slots = triangles(rows)
            assert [slot["value"] for slot in slots] == raw
            sequences[name] = raw
            physical[name] = (rows, slots, raw)
        outputs, summaries = run_menu(sequences, chart, masks, physical)
        ties = [label for label, decoded in outputs.items() if decoded == texts]
        assert setting.label in ties
        selected = next(row for row in summaries if row["setting"] == setting.label)
        assert selected["matches"] == selected["eligible"]
        records.append({
            "planted": setting.label, "exact_packets": ties, "copy_counts": selected,
            "body_lengths": list(map(len, texts.values())),
        })
    return records


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save_json(path, value):
    data = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.write_bytes(data)
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": digest(data)}


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    if not (OUTPUT / ".gitignore").exists():
        (OUTPUT / ".gitignore").write_text("*\n", encoding="utf-8")
    start = utc()
    timer = time.perf_counter()
    checks = finite_checks()
    planted = plant_checks()
    controls_seconds = time.perf_counter() - timer

    csv_bytes, json_bytes = CSV.read_bytes(), JSON.read_bytes()
    sequences = read_eye(csv_bytes)
    physical = replay.read_physical(csv_bytes, json_bytes)
    chart = sorted({glyph for values in sequences.values() for glyph in values[1:]})
    assert len(chart) == SIZE
    masks = copy_masks(read_atlas(), {name: len(values) - 1 for name, values in sequences.items()})
    eye_text, eye = run_menu(sequences, chart, masks, physical)
    eye_file = save_json(OUTPUT / "eye_decodes.json", eye_text)

    rng = random.Random(MASTER_SEED)
    null_records, null_texts = [], []
    for index in range(NULL_COUNT):
        seed = rng.getrandbits(64)
        null, attempts = histogram_null(sequences, seed)
        null_phys = {}
        for name, raw in null.items():
            cover, slots, _ = physical[name]
            rows = replay.restore(raw, cover, slots)
            readback = triangles(rows)
            assert [topic["value"] for topic in readback] == raw
            null_phys[name] = (rows, readback, raw)
        texts, summaries = run_menu(null, chart, masks, null_phys)
        null_texts.append(texts)
        null_records.append({
            "index": index + 1, "seed": seed, "attempts": attempts,
            "changed_cells": sum(sum(a != b for a, b in zip(null[name], sequences[name]))
                                 for name in NAMES),
            "settings": [
                {key: value for key, value in row.items() if key != "windows"} for row in summaries
            ],
        })
    null_file = save_json(OUTPUT / "null_decodes.json", null_texts)
    best = max(row["matches"] for row in eye)
    null_maxima = [max(row["matches"] for row in record["settings"]) for record in null_records]
    count_ge = sum(value >= best for value in null_maxima)
    receipt = {
        "started_utc": start, "complete_utc": utc(),
        "runtime_seconds": time.perf_counter() - timer, "control_seconds": controls_seconds,
        "command": "python3 -B scripts/work/W156/trial.py",
        "python": sys.version.split()[0],
        "inputs_sha256": {str(CSV.relative_to(ROOT)): digest(csv_bytes),
                          str(JSON.relative_to(ROOT)): digest(json_bytes),
                          str(ATLAS.relative_to(ROOT)): digest(ATLAS.read_bytes())},
        "alphabet": ALPHABET, "chart": chart, "frames": [values[0] for values in sequences.values()],
        "body_lengths": [len(values) - 1 for values in sequences.values()],
        "settings": [setting.label for setting in MENU],
        "finite_checks": checks, "plant_packets": planted,
        "independent_exact_replay_bodies": {"eyes": 72, "plants": 576, "nulls": 2808},
        "physical_eye_glyphs": 3 * sum(map(len, sequences.values())),
        "copy_windows": masks, "eye": eye, "null_seed": MASTER_SEED, "nulls": null_records,
        "eye_maximum": best, "null_maxima": null_maxima, "null_ge_eye": count_ge,
        "eye_rank_plus_one": [count_ge + 1, NULL_COUNT + 1],
        "generated": [eye_file, null_file],
    }
    save_json(RESULTS / "trial.json", receipt)
    print(json.dumps({key: receipt[key] for key in
                      ("started_utc", "complete_utc", "runtime_seconds", "finite_checks",
                       "body_lengths", "frames", "eye_maximum", "null_maxima", "eye_rank_plus_one")},
                     indent=2))


if __name__ == "__main__":
    main()
