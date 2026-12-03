"""Run the frozen W182 literal menu, physical replay, and copy diagnostics."""

import csv
import hashlib
import json
import random
import re
import sys
import time
from collections import Counter

from routes import (
    ALPHABET, CHAR_RANK, MENU, N, PLANT_TEXT, ROOT,
    decrypt, encrypt, layout, replay_encrypt, replay_layout,
)
from corpus import NAMES, triangles
from latin_homophonic_search import constrained_shuffle
from replay import read_trigram_digits

CSV = ROOT / "data/derived/trigrams.csv"
MESSAGES = ROOT / "data/derived/messages.json"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
NOTE = ROOT / "notes/work/WORK_W182.md"
GENERATED = ROOT / "generated/work_W182"
RESULTS = ROOT / "results/work/W182"
NAMES_SHORT = tuple(name[0].upper() + name[-1] for name in NAMES)
SYNTHETIC_CHART = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
PREFIX = 24
NULL_COUNT = 39
SEED = 20261203182


def chart_ranks(chart):
    return {glyph: rank for rank, glyph in enumerate(chart)}


def read_eyes():
    with CSV.open(encoding="utf-8", newline="") as stream:
        rows = {name: [] for name in NAMES}
        for item in csv.DictReader(stream):
            row = rows[item["message"]]
            assert int(item["index"]) == len(row), item
            row.append(int(item["value"]))
    assert rows == read_trigram_digits(CSV), "CSV digits and values differ"
    messages = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    assert set(messages) == set(rows)
    for name in NAMES:
        message = messages[name]
        physical = triangles(message["rows"])
        assert physical == message["trigrams"]
        assert [cell["value"] for cell in physical] == rows[name] == message["values"]
        assert rows[name][1] == 66 and all(a != b for a, b in zip(rows[name], rows[name][1:]))
    return dict(zip(NAMES_SHORT, rows.values()))


def read_atlas():
    pattern = re.compile(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) "
        r"\[(\d+),(\d+)\) \| (-?\d+) \| (\d+) \|",
        re.MULTILINE,
    )
    rows = []
    for name, a, lo1, hi1, b, lo2, hi2, offset, length in pattern.findall(
        ATLAS.read_text(encoding="utf-8")
    ):
        lo1, hi1, lo2, hi2, offset, length = map(int, (lo1, hi1, lo2, hi2, offset, length))
        assert hi1 - lo1 == hi2 - lo2 == length and lo2 - lo1 == offset
        rows.append((name, a, range(lo1, hi1), b, range(lo2, hi2)))
    assert [row[0] for row in rows] == [f"P{i:02d}" for i in range(1, 19)]
    return rows


def compare(aligned, raw, texts, maps, reference, ranks):
    name, a, positions_a, b, positions_b = aligned
    counts = Counter()
    sites_a, sites_b = [], []
    first_rank_failure = None
    first_offset_failure = None
    nonzero = 0
    matches = 0
    for cell_a, cell_b in zip(positions_a, positions_b):
        source_a, shift_a = maps[a][cell_a]
        source_b, shift_b = maps[b][cell_b]
        assert (source_a, shift_a) == reference[a][cell_a]
        assert (source_b, shift_b) == reference[b][cell_b]
        observed = (ranks[raw[b][1 + cell_b]] - ranks[raw[a][1 + cell_a]]) % N
        predicted = (shift_b - shift_a) % N
        equal = observed == predicted
        assert equal == (texts[a][source_a] == texts[b][source_b])
        matches += equal
        nonzero += equal and observed != 0
        if not equal and first_rank_failure is None:
            first_rank_failure = [cell_a, cell_b, source_a, source_b, observed, predicted]
        displacement = source_b - source_a
        if counts and displacement not in counts and first_offset_failure is None:
            first_offset_failure = [cell_a, cell_b, source_a, source_b, displacement]
        counts[displacement] += 1
        sites_a.append(source_a)
        sites_b.append(source_b)
    assert len(sites_a) == len(sites_b) == len(positions_a) == len(positions_b)
    assert len(sites_a) == len(set(sites_a)) == len(set(sites_b))
    assert (len(counts) == 1) == all(
        y - sites_b[0] == x - sites_a[0] for x, y in zip(sites_a, sites_b)
    )
    contiguous = (
        len(sites_a) == max(sites_a) - min(sites_a) + 1
        and len(sites_b) == max(sites_b) - min(sites_b) + 1
    )
    return {
        "id": name, "length": len(sites_a), "matched": matches, "matched_nonzero": nonzero,
        "displacements": sorted(counts.items()), "contiguous": contiguous,
        "first_rank_failure": first_rank_failure, "first_offset_failure": first_offset_failure,
    }


def body_maps(raw, setting):
    maps = {name: tuple(layout(len(row) - 1, setting)) for name, row in raw.items()}
    reference = {name: replay_layout(len(row) - 1, setting) for name, row in raw.items()}
    assert maps == reference, setting
    return maps, reference


def packet_text(raw, chart, setting):
    ranks = chart_ranks(chart)
    texts = {name: decrypt(row, ranks, setting) for name, row in raw.items()}
    for name, row in raw.items():
        assert encrypt(texts[name], row[0], chart, setting) == row
        assert replay_encrypt(texts[name], row[0], chart, setting) == row
    return texts


def copy_controls(setting):
    chart = SYNTHETIC_CHART
    ranks = chart_ranks(chart)
    source_cells = range(16, 50)
    target_cells = range(21, 55)
    a = PLANT_TEXT[0][:129]
    b = list(PLANT_TEXT[1][:132])
    map_a = replay_layout(len(a), setting)
    map_b = replay_layout(len(b), setting)
    for left, right in zip(source_cells, target_cells):
        b[map_b[right][0]] = a[map_a[left][0]]
    raw = {"a": replay_encrypt(a, 124, chart, setting),
           "b": replay_encrypt("".join(b), 123, chart, setting)}
    alignment = ("positive", "a", source_cells, "b", target_cells)
    maps, reference = body_maps(raw, setting)
    positive = compare(alignment, raw, packet_text(raw, chart, setting), maps, reference, ranks)
    assert positive["matched"] == 34 and positive["matched_nonzero"] > 0
    corrupt = 1 + target_cells[13]
    raw["b"][corrupt] = chart[(ranks[raw["b"][corrupt]] + 1) % N]
    negative = compare(alignment, raw, packet_text(raw, chart, setting), maps, reference, ranks)
    assert negative["matched"] == 33 and negative["first_rank_failure"][:2] == [29, 34]
    return positive["matched_nonzero"]


def plant_controls():
    chart = SYNTHETIC_CHART
    assert len(chart) == len(ALPHABET) == N == 83 and 66 in chart and chart != list(range(N))
    counts = Counter()
    nonzero_copy = {}
    for setting in MENU:
        for length in range(160):
            main, reference = tuple(layout(length, setting)), replay_layout(length, setting)
            assert main == reference
            tags = [source for source, _ in main]
            assert sorted(tags) == list(range(length)), (setting, length)
            for source, cipher in enumerate(sorted(range(length), key=tags.__getitem__)):
                assert tags[cipher] == source
            counts["tag_maps"] += 1
        for tail in range(16):
            texts = {}
            for j, name in enumerate(NAMES_SHORT):
                length = 96 + 16 * (j // 3) + tail
                start = 7 * j + 3 * tail
                source = PLANT_TEXT[j % 3]
                texts[name] = "".join(source[k % len(source)] for k in range(start, start + length))
            raw = {
                name: replay_encrypt(texts[name], 124 - j, chart, setting)
                for j, name in enumerate(NAMES_SHORT)
            }
            assert packet_text(raw, chart, setting) == texts, (setting, tail)
            counts["framed_bodies"] += len(raw)
        nonzero_copy[setting.label] = copy_controls(setting)
    assert len({tuple(layout(16, setting)) for setting in MENU}) == 10
    return dict(counts, nonzero_copy=nonzero_copy)


def shuffled_packet(eyes, rng):
    suffixes = [row[1 + PREFIX:] for row in eyes.values()]
    draws = []
    for _ in range(100):
        seed = rng.getrandbits(64)
        suffix, attempts = constrained_shuffle(suffixes, seed)
        draws.append({"seed": seed, "body_attempts": attempts})
        if any(row[PREFIX] == tail[0] for row, tail in zip(eyes.values(), suffix)):
            continue
        raw = {
            name: row[:1 + PREFIX] + tail for (name, row), tail in zip(eyes.items(), suffix)
        }
        for name, body in raw.items():
            assert body[:1 + PREFIX] == eyes[name][:1 + PREFIX]
            assert Counter(body[1:]) == Counter(eyes[name][1:])
            assert all(a != b for a, b in zip(body, body[1:]))
        changed = sum(a != b for name, body in raw.items() for a, b in zip(body, eyes[name]))
        return raw, {"draws": draws, "changed_cells": changed}
    raise RuntimeError("Fixed 100-draw null packet budget exceeded")


def copy_totals(rows):
    return {
        "matched": sum(r["matched"] for r in rows),
        "matched_nonzero": sum(r["matched_nonzero"] for r in rows),
        "whole_rank": sum(r["matched"] == r["length"] for r in rows),
        "one_offset": sum(len(r["displacements"]) == 1 for r in rows),
        "contiguous": sum(r["contiguous"] for r in rows),
        "whole_contiguous_copy": sum(
            r["matched"] == r["length"] and len(r["displacements"]) == 1 and r["contiguous"]
            for r in rows
        ),
    }


def letters(texts):
    return sum(ch.isalpha() for plain in texts.values() for ch in plain)


def pin(path):
    data = path.read_bytes()
    return {
        "path": str(path.relative_to(ROOT)), "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return pin(path)


def main():
    start = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0].strip()
    assert protocol.startswith("Fixed at ")
    plants = plant_controls()
    eyes = read_eyes()
    atlas = read_atlas()
    chart = sorted({glyph for row in eyes.values() for glyph in row[1:]})
    assert len(chart) == N
    ranks = chart_ranks(chart)
    rng = random.Random(SEED)
    nulls, null_log = zip(*(shuffled_packet(eyes, rng) for _ in range(NULL_COUNT)))
    outputs = {}
    summary = {}
    for setting in MENU:
        maps, reference = body_maps(eyes, setting)
        texts = packet_text(eyes, chart, setting)
        eye_copies = [compare(row, eyes, texts, maps, reference, ranks) for row in atlas]
        null_texts = [packet_text(null, chart, setting) for null in nulls]
        null_copies = [
            copy_totals([compare(row, null, plain, maps, reference, ranks) for row in atlas])
            for null, plain in zip(nulls, null_texts)
        ]
        counts = list(map(letters, null_texts))
        eye_letters = letters(texts)
        closest = min(range(NULL_COUNT), key=lambda i: (abs(counts[i] - eye_letters), i))
        highest = max(range(NULL_COUNT), key=lambda i: (counts[i], -i))
        outputs[setting.label] = {
            "eyes": texts, "closest": null_texts[closest], "highest": null_texts[highest],
        }
        summary[setting.label] = {
            "eye_letters": eye_letters, "null_letters": counts,
            "closest_null": closest + 1, "highest_null": highest + 1,
            "eye_copy_totals": copy_totals(eye_copies), "eye_copies": eye_copies,
            "null_copy_totals": null_copies,
        }
    output_pin = write_json(GENERATED / "inspection.json", outputs)
    receipt = {
        "command": "python3 -B scripts/work/W182/screen.py",
        "python": sys.version.split()[0],
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "inputs": [pin(path) for path in (CSV, MESSAGES, ATLAS)],
        "scripts": [pin(ROOT / "scripts/work/W182" / name) for name in ("screen.py", "routes.py")],
        "plant": plants, "output": output_pin, "chart": chart, "alphabet": ALPHABET,
        "raw_frames": {name: row[0] for name, row in eyes.items()},
        "body_lengths": {name: len(row) - 1 for name, row in eyes.items()},
        "atlas_pair_occurrences": sum(len(row[2]) for row in atlas),
        "atlas_distinct_position_pairs": len({
            (a, i, b, j) for _, a, p, b, q in atlas for i, j in zip(p, q)
        }),
        "null_seed": SEED, "null_log": null_log, "settings": summary,
        "elapsed_seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "screen.json", receipt)
    print("Validated", plants, "body lengths", receipt["body_lengths"])
    for setting, details in summary.items():
        print(setting, details["eye_letters"], details["closest_null"], details["highest_null"],
              details["eye_copy_totals"])
    print(f"{receipt['elapsed_seconds']:.3f} seconds")


if __name__ == "__main__":
    main()
