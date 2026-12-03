"""Run the eight fixed W135 settings, their controls, and the atlas comparison."""

import argparse
import csv
import hashlib
import io
import json
import random
import re
import subprocess
import time
from collections import Counter
from itertools import product
from pathlib import Path

import replay

ROOT = Path(__file__).resolve().parents[3]
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
NOTE = ROOT / "notes/work/WORK_W135.md"
RESULTS = ROOT / "results/work/W135"
GENERATED = ROOT / "generated/work_W135"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
WIDTH = 83
PREFIX = 24
SEED = 20261203135
NULL_COUNT = 39
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
BASE = (HEAD + "".join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:WIDTH]
WORDS = ("VOGELSTRAUZIBQFJNDHKXMCYPW", "PORTUGALMIXJKSZFWVEDQCNYHB")
GEAR = (7, 6, 7, 5, 6, 7, 6, 8, 6, 10, 5, 6, 5, 7, 6, 5, 9)
MENU = tuple(product(("frame", "zero"), ("printed", "swapped"), ("forward", "reverse")))
EN = (
    "AT DAWN WE WALKED TO THE BRIDGE. THE RIVER WAS STILL HIGH, SO WE LEFT THE BOAT "
    "TIED TO AN ALDER AND TOOK THE FOREST PATH BACK TO THE CABIN. WE WROTE THE WATER "
    "LEVEL ON A SLATE AND HUNG IT BY THE DOOR. "
)
FI = (
    "AAMULLA KÄVELIMME SILLALLE. JOEN VESI OLI YHÄ KORKEALLA, JOTEN JÄTIMME VENEEN "
    "RANTAAN JA PALASIMME METSÄPOLKUA PITKIN MÖKILLE. MERKITSIMME VEDEN KORKEUDEN "
    "TAULUUN JA RIPUSTIMME SEN OVEN VIEREEN. "
)
COPY = "THE BELL RANG AT SUNRISE."


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def pin(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def write_json(path, data):
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
    path.write_bytes(payload)
    return {"path": str(path.relative_to(ROOT)), **pin(payload)}


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def shifts(length, phase, gear):
    displacement = 0
    out = []
    for cell in range(length):
        out.append(displacement)
        displacement = (displacement + gear[(phase + cell) % len(gear)]) % WIDTH
    return out


def decode(raw, setting, glyphs):
    _, roles, direction = setting
    plain_seed, display_seed = WORDS if roles == "printed" else WORDS[::-1]
    plain = "".join(dict.fromkeys(plain_seed + BASE))
    order = dict.fromkeys([BASE.index(letter) for letter in display_seed] + list(range(WIDTH)))
    display_index = {glyphs[rank]: index for index, rank in enumerate(order)}
    gear = GEAR if direction == "forward" else GEAR[::-1]
    phase = raw[0] % 17 if setting[0] == "frame" else 0
    delta = shifts(len(raw) - 1, phase, gear)
    mixed = [display_index[glyph] for glyph in raw[1:]]
    decoded = "".join(plain[(rank - step) % WIDTH] for rank, step in zip(mixed, delta))
    return decoded, mixed, delta


def load_eyes(csv_bytes, json_bytes):
    indexed = {name: {} for name in NAMES}
    for item in csv.DictReader(io.StringIO(csv_bytes.decode(), newline="")):
        row = indexed[item["message"]]
        index = int(item["index"])
        assert index not in row
        row[index] = int(item["value"])
    eyes = []
    for name, length in zip(NAMES, LENGTHS):
        assert sorted(indexed[name]) == list(range(length + 1))
        eyes.append([indexed[name][index] for index in range(length + 1)])
    corpus = json.loads(json_bytes)
    assert corpus["row_delimiter"] == 5 and set(corpus["messages"]) == set(NAMES)
    panels = [corpus["messages"][name] for name in NAMES]
    for raw, panel in zip(eyes, panels):
        assert raw == replay.extract_geometry(replay.rendered_rows(panel)) == panel["values"]
        assert raw[1] == 66 and no_doubles(raw[1:])
    glyphs = sorted({glyph for raw in eyes for glyph in raw[1:]})
    assert len(glyphs) == WIDTH
    return eyes, panels, glyphs


def atlas_rows(atlas):
    pattern = r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
    rows = []
    for name, a, left, end_a, b, right, end_b in re.findall(pattern, atlas, flags=re.M):
        left, right, end_a, end_b = map(int, (left, right, end_a, end_b))
        assert end_a - left == end_b - right > 0
        assert end_a <= LENGTHS[SHORT.index(a)] and end_b <= LENGTHS[SHORT.index(b)]
        rows.append((name, SHORT.index(a), left, SHORT.index(b), right, end_a - left))
    assert [row[0] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    return rows


def copy_comparison(decoded, book, raw, setting, glyphs):
    plain_check, display_check = replay.wheels(setting, glyphs)
    result = []
    for name, a, left, b, right, length in book:
        text_a, chart_a, delta_a = decoded[a]
        text_b, chart_b, delta_b = decoded[b]
        actual = [(chart_b[right + i] - chart_a[left + i]) % WIDTH for i in range(length)]
        expected = [(delta_b[right + i] - delta_a[left + i]) % WIDTH for i in range(length)]
        mismatch = next((i for i in range(length) if actual[i] != expected[i]), None)
        for i in range(length):
            char_a, char_b = text_a[left + i], text_b[right + i]
            va, vb = raw[a][left + 1 + i], raw[b][right + 1 + i]
            actual_check = (display_check.index(vb) - display_check.index(va)) % WIDTH
            check = (
                actual_check - (plain_check.index(char_b) - plain_check.index(char_a))
            ) % WIDTH
            assert (actual[i], expected[i]) == (actual_check, check)
            assert (actual[i] == expected[i]) == (char_a == char_b)
        result.append({
            "id": name, "a": SHORT[a], "start_a": left, "b": SHORT[b], "start_b": right,
            "length": length, "chart_difference": actual, "scheduled_difference": expected,
            "matches": sum(x == y for x, y in zip(actual, expected)),
            "first_mismatch": None if mismatch is None else {
                "offset": mismatch, "a_body_index": left + mismatch, "b_body_index": right + mismatch,
                "a_raw_glyph": raw[a][left + 1 + mismatch], "b_raw_glyph": raw[b][right + 1 + mismatch],
                "actual": actual[mismatch], "expected": expected[mismatch],
            },
        })
    return result


def plant_texts(rng):
    texts = []
    for panel, length in enumerate(LENGTHS):
        if panel in (0, 1, 2):
            text = (EN[15 * panel:] + EN)[:length]
        elif panel in (4, 5, 6):
            text = (FI[17 * (panel - 4):] + FI)[:length]
        else:
            order = "".join(rng.sample(BASE, WIDTH))
            text = order + "".join(rng.choices(BASE, k=length - WIDTH))
        if panel in (3, 7):
            start = 23 if panel == 3 else 41
            text = text[:start] + COPY + text[start + len(COPY):]
        texts.append(text)
    return texts


def plant_controls():
    # Numeric labels skip every third value, while the frame may use any raw value.
    glyphs = tuple(glyph for glyph in range(125) if glyph % 3 != 1)
    assert len(glyphs) == len(set(BASE)) == WIDTH and 66 in glyphs
    rng = random.Random(SEED)
    frames = rng.sample(range(17), len(NAMES))
    book = [("plant", 3, 23, 7, 41, len(COPY))]
    for setting in MENU:
        texts = plant_texts(rng)
        assert tuple(map(len, texts)) == LENGTHS and set("".join(texts)) == set(BASE)
        raw = [replay.encode(text, frame, setting, glyphs) for text, frame in zip(texts, frames)]
        decoded = [decode(row, setting, glyphs) for row in raw]
        assert [out[0] for out in decoded] == texts
        for length, values in zip(LENGTHS, raw):
            # Start with one full up/down pair, and let the next pair exercise partial ends.
            tiles, extra = divmod(length - 1, 2)
            rows = replay.rebuild_rows(values, (3, 3, 3 * tiles + 2 * extra, 3 * tiles + extra))
            assert replay.extract_geometry(["".join(map(str, row)) for row in rows]) == values
        assert copy_comparison(decoded, book, raw, setting, glyphs)[0]["matches"] == len(COPY)
        bad = texts[7][:41] + "A" + texts[7][42:]
        raw[7] = replay.encode(bad, frames[7], setting, glyphs)
        decoded[7] = decode(raw[7], setting, glyphs)
        check = copy_comparison(decoded, book, raw, setting, glyphs)[0]
        assert check["matches"] == len(COPY) - 1 and check["first_mismatch"]["offset"] == 0
    for phase in range(len(GEAR)):
        for direction, gear in (("forward", GEAR), ("reverse", GEAR[::-1])):
            assert shifts(136, phase, gear) == [replay.shift_at(i, phase, direction) for i in range(136)]
    return {
        "packets": 8, "body_roundtrips": len(MENU) * len(NAMES), "cells": len(MENU) * sum(LENGTHS),
        "all_83_ranks_each": True, "frames": frames, "synthetic_glyph_chart": glyphs,
        "shift_replays": 2 * len(GEAR) * 136, "copy_positives": 8, "copy_mutants": 8,
    }


def shuffle_packet(eyes, seed):
    rng = random.Random(seed)
    packet, attempts = [], []
    for raw in eyes:
        prefix = raw[:PREFIX + 1]
        tail = raw[PREFIX + 1:]
        for attempt in range(1, 10001):
            candidate = tail.copy()
            rng.shuffle(candidate)
            if candidate[0] != prefix[-1] and no_doubles(candidate):
                packet.append(prefix + candidate)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError("Suffix permutation budget exceeded")
    assert all(
        a[:PREFIX + 1] == b[:PREFIX + 1] and Counter(a) == Counter(b) and no_doubles(b[1:])
        for a, b in zip(eyes, packet)
    )
    return packet, attempts


def letter_count(texts):
    return sum(ch.upper() in HEAD[:-1] for text in texts for ch in text)


def evaluate(raw, setting, glyphs):
    out = [decode(panel, setting, glyphs) for panel in raw]
    texts = [data[0] for data in out]
    encoded = [replay.encode(text, panel[0], setting, glyphs) for text, panel in zip(texts, raw)]
    assert encoded == raw, setting
    return out, encoded


def run():
    start = utc()
    timer = time.perf_counter()
    protocol = NOTE.read_bytes().split(b"## Test as fixed before running\n", 1)[1]
    protocol = protocol.split(b"## What was run\n", 1)[0].strip()
    controls = plant_controls()
    csv_bytes, json_bytes, atlas_bytes = CSV.read_bytes(), JSON.read_bytes(), ATLAS.read_bytes()
    eyes, panels, glyphs = load_eyes(csv_bytes, json_bytes)
    book = atlas_rows(atlas_bytes.decode())
    rng = random.Random(SEED)
    draws = [rng.getrandbits(64) for _ in range(NULL_COUNT)]
    shuffled = [shuffle_packet(eyes, seed) for seed in draws]
    packets = [packet for packet, _ in shuffled]
    copies, physical, printable, outputs = [], [], [], []
    for setting in MENU:
        decoded, encoded = evaluate(eyes, setting, glyphs)
        physical.append(replay.verify_physical(encoded, glyphs, eyes, panels))
        copies.append({"setting": setting, "pairs": copy_comparison(decoded, book, eyes, setting, glyphs)})
        texts = [out[0] for out in decoded]
        null_texts = [[out[0] for out in evaluate(packet, setting, glyphs)[0]] for packet in packets]
        count = letter_count(texts)
        null_counts = [letter_count(text) for text in null_texts]
        closest = min(range(NULL_COUNT), key=lambda i: (abs(null_counts[i] - count), i))
        printable.append({
            "setting": setting, "eye": texts, "eye_letters": count,
            "closest_id": closest + 1, "closest": null_texts[closest], "null_letters": null_counts,
        })
        outputs.append({"setting": setting, "nulls": null_texts})
    pins = [
        write_json(RESULTS / "review.json", {"panels": SHORT, "settings": printable}),
        write_json(RESULTS / "atlas.json", copies),
        write_json(GENERATED / "null_outputs.json", outputs),
    ]
    receipt = {
        "start": start, "end": utc(), "elapsed_seconds": time.perf_counter() - timer,
        "command": "python3 -B scripts/work/W135/trial.py run",
        "protocol": pin(protocol),
        "inputs": {str(path.relative_to(ROOT)): pin(data) for path, data in
                   ((CSV, csv_bytes), (JSON, json_bytes), (ATLAS, atlas_bytes))},
        "body_lengths": LENGTHS, "display_chart": glyphs, "base_alphabet": BASE, "menu": MENU,
        "gear": GEAR, "components": WORDS,
        "frames": [panel[0] for panel in eyes], "physical_replays": physical, "plants": controls,
        "shuffle_seed": SEED, "null_body_roundtrips": len(MENU) * len(packets) * len(NAMES),
        "nulls": [{
            "id": i, "seed": seed, "attempts": attempts,
            "changed_cells": sum(a != b for source, null in zip(eyes, packet) for a, b in zip(source, null)),
        } for i, (seed, (packet, attempts)) in enumerate(zip(draws, shuffled), 1)],
        "outputs": pins,
    }
    write_json(RESULTS / "receipt.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("start", "end", "elapsed_seconds", "plants", "outputs")},
                     ensure_ascii=False, indent=2))


def show(index):
    saved = json.loads((RESULTS / "review.json").read_bytes())
    entry = saved["settings"][index - 1]
    print(f"{index}: {entry['setting']} | Eye: {entry['eye_letters']}/{sum(LENGTHS)} letters")
    for panel, body in zip(saved["panels"], entry["eye"]):
        print(f"{panel}  {body}")
    replicate = entry["closest_id"]
    print(f"Control #{replicate}: {entry['null_letters'][replicate - 1]}/{sum(LENGTHS)} letters")
    for panel, body in zip(saved["panels"], entry["closest"]):
        print(f"{panel}  {body}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("preflight")
    commands.add_parser("run")
    view = commands.add_parser("show")
    view.add_argument("index", type=int, choices=range(1, 9))
    args = parser.parse_args()
    if args.command == "preflight":
        print(json.dumps(plant_controls(), indent=2))
    elif args.command == "run":
        run()
    else:
        show(args.index)
