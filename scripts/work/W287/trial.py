"""Run the frozen W287 menu and replay all ciphertext and physical orientations."""

import csv
import hashlib
import io
import json
import random
import sys
import time
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path

import replay
from passages import PASSAGES

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle

NOTE = ROOT / "notes/work/WORK_W287.md"
RESULTS = ROOT / "results/work/W287"
BULK = ROOT / "generated/work_W287/scratch"
CSV_INPUT = ROOT / "data/derived/trigrams.csv"
JSON_INPUT = ROOT / "data/derived/messages.json"
KEYWORDS = ("POND", "TREE", "LEDGE", "SUN")
PALETTE = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (PALETTE + "".join(chr(c) for c in range(32, 127) if chr(c) not in PALETTE))[:83]
CHAR_RANK = {label: rank for rank, label in enumerate(ALPHABET)}
NULL_SEED = 20261203287
NULL_COUNT = 39
PREFIX = 24
ASSIGNMENTS = ("own", "next")


@dataclass(frozen=True)
class Setting:
    reverse: bool
    phased: bool
    complement: bool

    @property
    def rule(self):
        return ("reverse" if self.reverse else "listed",
                "quotient" if self.phased else "zero",
                "complement" if self.complement else "direct")

    @property
    def order(self):
        return (3, 2, 1, 0) if self.reverse else (0, 1, 2, 3)

    def driver(self, frame):
        phase, sector = divmod(frame, 8)
        return (sector ^ (7 if self.complement else 0), phase if self.phased else 0)


MENU = tuple(Setting(*flags) for flags in product((False, True), repeat=3))


def rotation_tables():
    tables = []
    for word in KEYWORDS:
        ring = tuple(CHAR_RANK[label] for label in dict.fromkeys(word + ALPHABET))
        position = [ring.index(rank) for rank in range(83)]
        tables.append(tuple(tuple(ring[(i + shift) % 83] for i in position)
                            for shift in range(83)))
    return tuple(tables)


ROTATIONS = rotation_tables()


def apply(rank, clock, sector, order, inverse=False):
    direction = -1 if inverse else 1
    rings = reversed(order) if inverse else order
    for ring in rings:
        sign = -1 if ring < 3 and sector & (1 << ring) else 1
        rank = ROTATIONS[ring][(direction * sign * clock) % 83][rank]
    return rank


def decode(body, frame, setting, chart_rank):
    sector, phase = setting.driver(frame)
    order = setting.order
    return "".join(
        ALPHABET[apply(chart_rank[glyph], position + phase, sector, order, inverse=True)]
        for position, glyph in enumerate(body)
    )


def encode(text, frame, setting, chart):
    sector, phase = setting.driver(frame)
    order = setting.order
    return tuple(
        chart[apply(CHAR_RANK[label], position + phase, sector, order)]
        for position, label in enumerate(text)
    )


def forward(text, frame, setting, chart):
    return replay.forward(text, frame, setting.reverse, setting.phased, setting.complement, chart)


def no_doubles(row):
    return all(a != b for a, b in zip(row, row[1:]))


def shifted(frames):
    return frames[1:] + frames[:1]


def qualify():
    assert ALPHABET == replay.LABELS
    assert len(set(ALPHABET)) == 83
    exhaustive = 0
    for setting in (s for s in MENU if not s.phased):
        for sector_in_frame in range(8):
            sector, phase = setting.driver(sector_in_frame)
            assert phase == 0
            for clock in range(83):
                want = replay.permutation(clock, sector, setting.reverse)
                for rank, image in enumerate(want):
                    assert apply(rank, clock, sector, setting.order) == image
                    assert apply(image, clock, sector, setting.order, inverse=True) == rank
                    exhaustive += 1
    chart = tuple(g for g in range(125) if g % 3 != 1)[:83]
    chart_rank = {g: rank for rank, g in enumerate(chart)}
    by_setting = []
    coverage = Counter()
    sizes = [len(text) for language in PASSAGES for text in language]
    for setting in MENU:
        total = Counter()
        for ticket in range(16):
            frames = tuple((ticket + j) % 8 + 8 * ((3 * ticket + 7 * j) % 10)
                           for j in range(len(NAMES)))
            for j, (frame, other) in enumerate(zip(frames, shifted(frames))):
                language = (ticket // 8 + j) % 2
                passage = PASSAGES[language][(ticket + j // 2) % 8]
                coverage[language, frame % 8] += 1
                target = forward(passage, frame, setting, chart)
                recovered = decode(target, frame, setting, chart_rank)
                assert recovered == passage
                assert encode(recovered, frame, setting, chart) == target
                wrong = decode(target, other, setting, chart_rank)
                assert forward(wrong, other, setting, chart) == target
                alias = setting.driver(frame) == setting.driver(other)
                assert not alias or wrong == passage
                total["bodies"] += 1
                total["cells"] += len(target)
                total["wrong_driver_aliases"] += alias
                total["wrong_exact_nonaliases"] += wrong == passage and not alias
                total["wrong_changed_cells"] += sum(a != b for a, b in zip(passage, wrong))
                total["no_double_bodies"] += no_doubles(target)
        by_setting.append({"rule": setting.rule, **total})
    assert len(coverage) == 16
    return {"exhaustive_forward_and_inverse_rank_cases": exhaustive, "packets": 16,
            "authored_passage_length_range": [min(sizes), max(sizes)],
            "language_x_raw_sector_bodies_per_setting": [
                [coverage[lang, sector] // len(MENU) for sector in range(8)]
                for lang in range(2)
            ],
            "by_setting": by_setting}


def digest(path, payload):
    return {"path": str(path.relative_to(ROOT)), "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest()}


def read_eye():
    csv_bytes, json_bytes = CSV_INPUT.read_bytes(), JSON_INPUT.read_bytes()
    csv_panels = {name: [] for name in NAMES}
    for item in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        rows = csv_panels[item["message"]]
        assert int(item["index"]) == len(rows)
        rows.append(item)
    panels = json.loads(json_bytes)["messages"]
    assert set(panels) == set(NAMES)
    source, physical = [], []
    for name in NAMES:
        panel = panels[name]
        geometry = replay.PhysicalPanel.from_rows(panel["rows"])
        glyphs = tuple(int(item["value"]) for item in csv_panels[name])
        assert glyphs == tuple(panel["values"]) == geometry.glyphs
        for item, triangle, glyph in zip(csv_panels[name], geometry.triangles, glyphs):
            assert len(item["digits_base5"]) == 3 and int(item["digits_base5"], 5) == glyph
            assert int(item["row_pair"]) == min(row for row, _ in triangle) // 2
            assert item["type"] == ("up" if triangle[0][0] % 2 == 0 else "down")
        assert geometry.paint(glyphs) == geometry.rows
        assert len(glyphs) > PREFIX + 1 and glyphs[1] == 66 and no_doubles(glyphs[1:])
        source.append(glyphs)
        physical.append(geometry)
    return tuple(source), tuple(physical), [digest(CSV_INPUT, csv_bytes), digest(JSON_INPUT, json_bytes)]


def matched_null(source, rng):
    attempts = []
    for _ in range(100):
        seed = rng.getrandbits(64)
        tails, body_attempts = constrained_shuffle([row[PREFIX + 1:] for row in source], seed)
        attempts.append({"seed": seed, "tail_attempts": body_attempts})
        if any(row[PREFIX] == tail[0] for row, tail in zip(source, tails)):
            continue
        packet = tuple(row[:PREFIX + 1] + tuple(tail) for row, tail in zip(source, tails))
        for found, original in zip(packet, source):
            assert len(found) == len(original) and found[:PREFIX + 1] == original[:PREFIX + 1]
            assert Counter(found[1:]) == Counter(original[1:]) and no_doubles(found[1:])
        changes = sum(a != b for left, right in zip(source, packet) for a, b in zip(left, right))
        return packet, {"attempts": attempts, "changed_body_cells": changes}
    raise RuntimeError("fixed packet boundary redraw budget exceeded")


def run_menu(packet, physical, chart, eye=False):
    frames = tuple(row[0] for row in packet)
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    reference = tuple(panel.rows if eye else panel.paint(target)
                      for panel, target in zip(physical, packet))
    for panel, target in zip(physical, reference):
        assert replay.PhysicalPanel.from_rows(target).triangles == panel.triangles
    outputs = {}
    for setting in MENU:
        for assignment, drivers in zip(ASSIGNMENTS, (frames, shifted(frames))):
            texts = {}
            for name, row, driver, geometry, target_rows in zip(
                NAMES, packet, drivers, physical, reference
            ):
                text = decode(row[1:], driver, setting, chart_rank)
                encoded = forward(text, driver, setting, chart)
                assert encoded == row[1:] == encode(text, driver, setting, chart)
                assert geometry.paint((row[0],) + encoded) == target_rows
                texts[name] = text
            setting_id = "/".join((*setting.rule, assignment))
            outputs[setting_id] = texts
    return outputs


def density(texts):
    return sum(c in PALETTE for text in texts.values() for c in text)


def write_json(path, data, indent=2):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(data, ensure_ascii=False, indent=indent) + "\n").encode("utf-8")
    path.write_bytes(payload)
    return digest(path, payload)


def protocol_digest(heading):
    part = NOTE.read_text(encoding="utf-8").split(heading + "\n", 1)[1]
    part = part.split("\n## ", 1)[0].strip()
    return hashlib.sha256(part.encode("utf-8")).hexdigest()


def main():
    begin = time.perf_counter()
    protocol = protocol_digest("## Test as fixed before running")
    controls = qualify()
    source, physical, pins = read_eye()
    chart = tuple(sorted({glyph for row in source for glyph in row[1:]}))
    assert len(chart) == 83
    eyes = run_menu(source, physical, chart, eye=True)
    null_outputs, null_draws = [], []
    rng = random.Random(NULL_SEED)
    for draw in range(1, NULL_COUNT + 1):
        packet, metadata = matched_null(source, rng)
        null_draws.append({"draw": draw, **metadata})
        null_outputs.append(run_menu(packet, physical, chart))
    selection = {}
    for setting_id, texts in eyes.items():
        densities = [density(packet[setting_id]) for packet in null_outputs]
        index = max(range(NULL_COUNT), key=densities.__getitem__)
        selection[setting_id] = {
            "eye_palette": density(texts), "null_palette_by_draw": densities,
            "selected_draw": index + 1, "selected_null_palette": densities[index],
        }
    pins.append(write_json(BULK / "outputs.json", {"eyes": eyes, "nulls": null_outputs}))
    pins.append(write_json(BULK / "inspection.json", {
        "eyes": eyes,
        "selected_null": {
            setting_id: null_outputs[item["selected_draw"] - 1][setting_id]
            for setting_id, item in selection.items()
        },
    }))
    frame_values = tuple(row[0] for row in source)
    aliases = {
        "/".join(setting.rule): [
            name for name, frame, other in zip(NAMES, frame_values, shifted(frame_values))
            if setting.driver(frame) == setting.driver(other)
        ]
        for setting in MENU
    }
    write_json(RESULTS / "trial.json", {
        "command": "python3 -B scripts/work/W287/trial.py",
        "python": sys.version.split()[0], "protocol_sha256": protocol, "pins": pins,
        "chart": chart, "alphabet": ALPHABET, "keyword_order": KEYWORDS,
        "frames": dict(zip(NAMES, frame_values)), "body_lengths": [len(row) - 1 for row in source],
        "eye_next_frame_aliases": aliases, "menu": [setting.rule for setting in MENU],
        "controls": controls, "null_seed": NULL_SEED, "null_draws": null_draws,
        "selection": selection, "eye_replayed_bodies": len(eyes) * len(NAMES),
        "null_replayed_bodies": len(eyes) * len(NAMES) * len(null_outputs),
        "eye_replayed_orientations": len(eyes) * 3 * sum(map(len, source)),
        "null_replayed_orientations": len(eyes) * 3 * len(null_outputs) * sum(map(len, source)),
        "seconds": time.perf_counter() - begin,
    })
    print(f"Qualified {controls['packets']} packets and replayed all {len(eyes)} "
          f"Eye settings and {len(null_outputs)} matched null packets.")


if __name__ == "__main__":
    main()
