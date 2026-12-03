"""Replay the three literal schedules across the two framing and reset choices."""

import hashlib
import json
import random
import time
from collections import Counter

import encode
from screen import (
    ALPHABET, CSV_PATH, MENU, NOTE, NULL_COUNT, OUTPUT, PLANTS, RESULT, SEED,
    decrypt, no_double, null_ranges, read_bodies, summaries, write_json,
)

FRAMES = {
    "include_reset": (False, False),
    "include_carry": (False, True),
    "skip_reset": (True, False),
    "skip_carry": (True, True),
}
PREFIX = 25
PERIOD = 20
INDICATOR = 66


def decode_packet(bodies, words, chart, skip, carry, decode=decrypt):
    offset = 0
    texts = {}
    for name, row in bodies.items():
        payload = row[int(skip):]
        texts[name] = decode(payload, words, chart, offset)
        if carry:
            offset += len(payload)
    return texts


def encode_packet(texts, words, chart, skip, carry):
    cipher = encode.encrypt_packet(texts, words, chart, carry)
    return {name: [INDICATOR] + row for name, row in cipher.items()} if skip else cipher


def controls():
    chart = [glyph for glyph in range(125) if glyph % 3 != 1]
    texts = dict(zip(("A", "B", "C"), (PLANTS[0] + " AGAIN", PLANTS[1], PLANTS[2] + "Aa")))
    lengths = list(map(len, texts.values()))
    assert all(length % 5 in (1, 3) for length in lengths)
    assert len({length % PERIOD for length in lengths}) == len(lengths)
    for words in MENU.values():
        for skip, carry in FRAMES.values():
            cipher = encode_packet(texts, words, chart, skip, carry)
            assert decode_packet(cipher, words, chart, skip, carry) == texts
            assert decode_packet(cipher, words, chart, skip, not carry) != texts
    return {"body_lengths": lengths, "exact_body_replays": 36,
            "wrong_reset_packet_inequalities": 12}


def phase_counts(row):
    return [Counter(row[phase::PERIOD]) for phase in range(PERIOD)]


def shuffle_packet(bodies, seed):
    rng = random.Random(seed)
    packet, attempts = {}, {}
    for name, row in bodies.items():
        positions = [list(range(start, len(row), PERIOD))
                     for start in range(PREFIX, PREFIX + PERIOD)]
        for attempt in range(1, 10001):
            candidate = list(row)
            for block in positions:
                values = [row[index] for index in block]
                rng.shuffle(values)
                for index, value in zip(block, values):
                    candidate[index] = value
            if candidate != row and no_double(candidate):
                break
        else:
            raise RuntimeError(f"No valid phase shuffle for {name} with seed {seed}")
        assert candidate[:PREFIX] == row[:PREFIX]
        assert phase_counts(candidate) == phase_counts(row)
        packet[name] = candidate
        attempts[name] = attempt
    return packet, attempts


def run_menu(bodies, chart):
    output = {}
    for frame, (skip, carry) in FRAMES.items():
        for setting, words in MENU.items():
            texts = decode_packet(bodies, words, chart, skip, carry)
            assert encode_packet(texts, words, chart, skip, carry) == bodies, (frame, setting)
            output[f"{frame}/{setting}"] = texts
    return output


def histograms(texts):
    return {name: Counter(body) for name, body in texts.items()}


def main():
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("## Follow-up 1 —", 1)[1]
    protocol = protocol.split("\n## ", 1)[0].strip()
    plants = controls()
    _, bodies, chart = read_bodies(CSV_PATH.read_bytes())
    eye = run_menu(bodies, chart)
    saved_primary = json.loads((OUTPUT / "eye.json").read_text())
    for setting, texts in saved_primary.items():
        assert eye[f"include_reset/{setting}"] == texts
    eye_counts = {setting: summaries(texts) for setting, texts in eye.items()}
    eye_hist = {setting: histograms(texts) for setting, texts in eye.items()}
    rng = random.Random(SEED)
    for _ in range(NULL_COUNT):
        rng.getrandbits(64)
    nulls, null_counts, metadata = [], [], []
    for replicate in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        packet, attempts = shuffle_packet(bodies, seed)
        output = run_menu(packet, chart)
        assert {setting: histograms(texts) for setting, texts in output.items()} == eye_hist
        nulls.append(output)
        null_counts.append({setting: summaries(texts) for setting, texts in output.items()})
        metadata.append({
            "replicate": replicate, "seed": seed, "attempts": attempts,
            "changed_suffix_cells": sum(a != b for name, row in packet.items()
                                        for a, b in zip(row, bodies[name])),
        })
    receipt = {
        "command": "python3 -B scripts/work/W073/framing.py",
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "fixed_prefix": PREFIX,
        "fixed_residue_counts_modulo": PERIOD,
        "controls": plants,
        "eye_replays": len(eye) * len(bodies),
        "null_replays": NULL_COUNT * len(eye) * len(bodies),
        "eye_diagnostics": eye_counts,
        "null_diagnostic_min_median_max": null_ranges(null_counts, eye_counts),
        "seed": SEED,
        "discarded_draws": NULL_COUNT,
        "null_packets": metadata,
        "eye_output": write_json(OUTPUT / "frame_eye.json", eye),
        "null_output": write_json(OUTPUT / "frame_null.json", nulls),
    }
    receipt["elapsed_seconds"] = time.perf_counter() - begin
    write_json(RESULT / "framing.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "null_packets"},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
