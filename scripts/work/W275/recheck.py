"""Qualify the two encoders, then run all full Eye and matched control bodies."""

import csv
import hashlib
import io
import json
import random
import subprocess
import sys
import time
from collections import Counter
from dataclasses import replace
from itertools import product
from pathlib import Path

import model
import torus_oracle as oracle


ROOT = Path(__file__).resolve().parents[3]
sys.path.extend((str(ROOT / "scripts"), str(ROOT / "scripts/work/W156")))
from corpus import NAMES, triangles
from plants import LENGTHS, SOURCES
from replay import read_physical, restore, synthetic_rows


RESULTS = ROOT / "results/work/W275"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
NULL_COUNT = 39
PREFIX = 24
NULL_SEED = 20261203275
PLANT_SEED = 2026120327501
MENU = model.menu()


def utc_now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def finish_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def qualification_maps():
    assert model.ALPHABET == oracle.ALPHABET and len(set(model.ALPHABET)) == 83
    counts = {}
    for order in ("row", "column"):
        counts[order] = Counter()
        for dr, dc in product(range(9), range(10)):
            expected = oracle.occupied_successors(order, dr, dc)
            for rank in range(83):
                target, skipped = model.walk(rank, order, dr, dc)
                assert target == expected[rank]
                assert model.walk(target, order, -dr, -dc) == (rank, skipped)
                counts[order][skipped] += 1
    return {order: dict(sorted(count.items())) for order, count in counts.items()}


def encode(text, setting, west, chart):
    return oracle.forward(text, oracle.schedule(setting, west), chart)


def qualification_packets():
    rng = random.Random(PLANT_SEED)
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    index = {glyph: rank for rank, glyph in enumerate(chart)}
    receipts = []
    for packet, main in enumerate(setting for setting in model.menu(("both",)) for _ in range(2)):
        text, starts = {}, []
        for i, (name, length) in enumerate(zip(NAMES, LENGTHS)):
            source = SOURCES[(i + packet) % len(SOURCES)]
            start = rng.randrange(len(source) - length + 1)
            starts.append(start)
            text[name] = source[start:start + length]
        receipt = {"draw": packet + 1, "starts": starts, "arms": {}}
        for axes in ("both", "row", "column"):
            setting = replace(main, axes=axes)
            skipped_sites = []
            encoded = {}
            ragged_panels = 0
            for i, name in enumerate(NAMES):
                west = name.startswith("west")
                plain = text[name]
                body = encode(plain, setting, west, chart)
                frame = (91 + 7 * i + packet) % 125
                rows = synthetic_rows([frame] + body)
                slots = triangles(rows)
                values = [slot["value"] for slot in slots]
                recovered, skipped = model.decrypt(values[1:], setting, west, index)
                ragged_panels += len(rows[-2]) < len(rows[0])
                assert recovered == plain and values == [frame] + body
                replayed = [values[0]] + encode(recovered, setting, west, chart)
                assert replayed == [frame] + body and restore(replayed, rows, slots) == rows
                skipped_sites.append(skipped)
                encoded[name] = body
            matches = [
                other.label
                for other in MENU
                if all(
                    model.decrypt(encoded[name], other, name.startswith("west"), index)[0] == text[name]
                    for name in NAMES
                )
            ]
            assert setting.label in matches and ragged_panels
            if axes == "both":
                assert sum(skipped_sites) > 0
            receipt["arms"][setting.label] = {
                "skipped_sites": skipped_sites,
                "ragged_panels": ragged_panels,
                "exact_settings": matches,
            }
        receipts.append(receipt)
    return receipts


def read_eye(csv_bytes, json_bytes):
    bodies = {name: [] for name in NAMES}
    for item in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        body = bodies[item["message"]]
        assert int(item["index"]) == len(body)
        body.append(int(item["value"]))
    physical = read_physical(csv_bytes, json_bytes)
    assert tuple(len(values) - 1 for values in bodies.values()) == LENGTHS
    for name in NAMES:
        rows, slots, values = physical[name]
        assert bodies[name] == values and values[1] == 66 and no_double(values[1:])
        assert restore(bodies[name], rows, slots) == rows
    chart = sorted({glyph for values in bodies.values() for glyph in values[1:]})
    assert len(chart) == len(model.ALPHABET)
    return bodies, physical, chart


def no_double(values):
    return all(a != b for a, b in zip(values, values[1:]))


def histogram_null(bodies, seed):
    rng = random.Random(seed)
    packet, attempts = {}, []
    for name, values in bodies.items():
        prefix, suffix = values[:1 + PREFIX], values[1 + PREFIX:]
        for attempt in range(1, 10_001):
            candidate = suffix.copy()
            rng.shuffle(candidate)
            if no_double([prefix[-1]] + candidate):
                break
        else:
            raise RuntimeError(f"No valid histogram shuffle for {name} and seed {seed}")
        packet[name] = prefix + candidate
        attempts.append(attempt)
    return packet, attempts


def run_menu(bodies, physical, chart):
    chart_index = {value: rank for rank, value in enumerate(chart)}
    output = {}
    expected_rows = {
        name: restore(values, physical[name][0], physical[name][1])
        for name, values in bodies.items()
    }
    for name, rows in expected_rows.items():
        assert [slot["value"] for slot in triangles(rows)] == bodies[name]
    for setting in MENU:
        texts, density, skips = {}, [], []
        for name, values in bodies.items():
            rows, slots, _ = physical[name]
            west = name.startswith("west")
            text, skipped = model.decrypt(values[1:], setting, west, chart_index)
            replayed = [values[0]] + encode(text, setting, west, chart)
            assert replayed == values and restore(replayed, rows, slots) == expected_rows[name]
            texts[name] = text
            density.append(sum(letter in model.PALETTE for letter in text))
            skips.append(skipped)
        output[setting.label] = {"texts": texts, "body_palette": density, "body_skips": skips}
    return output


def verify_null(packet, eye):
    for name, values in packet.items():
        target = eye[name]
        assert values[:1 + PREFIX] == target[:1 + PREFIX]
        assert Counter(values) == Counter(target)
        assert no_double(values[1:])


def write_selected(eye, top_nulls):
    lines = []
    for label, results in eye.items():
        null_palette, null_draw, null = top_nulls[label]
        lines += [
            f"[{label}]",
            f"Eye  palette={sum(results['body_palette'])}",
            *(f"{name} | {plain}" for name, plain in results["texts"].items()),
            f"Null {null_draw}  palette={null_palette}",
            *(f"{name} | {plain}" for name, plain in null["texts"].items()),
            "",
        ]
    (RESULTS / "readouts.txt").write_text("\n".join(lines), encoding="utf-8")


def main():
    started = utc_now()
    begin = time.monotonic()
    maps = qualification_maps()
    plants = qualification_packets()
    qualified = utc_now()
    csv_bytes, json_bytes = CSV.read_bytes(), JSON.read_bytes()
    eye, physical, chart = read_eye(csv_bytes, json_bytes)
    eye_outputs = run_menu(eye, physical, chart)

    top_nulls, draws = {}, []
    rng = random.Random(NULL_SEED)
    for draw in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        packet, attempts = histogram_null(eye, seed)
        verify_null(packet, eye)
        outputs = run_menu(packet, physical, chart)
        palettes = {label: sum(result["body_palette"]) for label, result in outputs.items()}
        for label, score in palettes.items():
            if label not in top_nulls or score > top_nulls[label][0]:
                top_nulls[label] = (score, draw, outputs[label])
        draws.append({
            "seed": seed,
            "attempts": attempts,
            "changes": sum(a != b for name, body in packet.items() for a, b in zip(body, eye[name])),
            "palette": palettes,
        })

    write_selected(eye_outputs, top_nulls)
    finish_json(RESULTS / "receipt.json", {
        "started_utc": started,
        "qualified_utc": qualified,
        "finished_utc": utc_now(),
        "elapsed_seconds": time.monotonic() - begin,
        "input_sha256": {CSV.name: hashlib.sha256(csv_bytes).hexdigest(),
                         JSON.name: hashlib.sha256(json_bytes).hexdigest()},
        "chart": chart,
        "alphabet": model.ALPHABET,
        "lengths": LENGTHS,
        "frames": [values[0] for values in eye.values()],
        "map_forward_checks_by_hole_count": maps,
        "plant_seed": PLANT_SEED,
        "plants": plants,
        "null_master_seed": NULL_SEED,
        "nulls": draws,
        "settings": {
            label: {
                "eye_body_palette": result["body_palette"],
                "eye_body_skips": result["body_skips"],
                "strongest_null_palette": top_nulls[label][0],
                "strongest_null_draw": top_nulls[label][1],
            }
            for label, result in eye_outputs.items()
        },
        "readouts_sha256": hashlib.sha256((RESULTS / "readouts.txt").read_bytes()).hexdigest(),
    })


if __name__ == "__main__":
    main()
