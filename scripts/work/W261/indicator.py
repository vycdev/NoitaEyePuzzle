"""Replay the literal W261 menu with both exterior markers restored."""

import json
from pathlib import Path
from random import Random
import signal
from time import perf_counter

import replay
from trial import (
    BULK, NULL_COUNT, RESULT, RUN_CAP, SEED, allowed_count, menu, pin,
    protocol_digest, qualify, read_eye, shuffle_packet, utc, write, decode_packet,
)


def decode_with_indicator(raw, chart):
    assert all(row[1] == 66 for row in raw)
    texts = decode_packet([row[1:] for row in raw], chart)
    for setting, packet in zip(menu(), texts):
        for row, plain in zip(raw, packet):
            rebuilt = replay.encrypt(plain, chart, setting.key, setting.mixed,
                                     setting.passes, setting.arm, 66)
            assert [row[0]] + rebuilt == row
    return texts


def indicator_null(raw, seed):
    shorter, attempts = shuffle_packet([row[1:] for row in raw], seed)
    return [[row[0]] + new_row for row, new_row in zip(raw, shorter)], attempts


def main():
    signal.alarm(RUN_CAP)
    started_utc, started = utc(), perf_counter()
    protocol = protocol_digest("### Follow-up 4 — W004 indicator framing", "## Results")
    _, plants = qualify()
    plant_chart = tuple(rank for rank in range(125) if rank % 3 != 1)[:83]
    for plant in plants:
        raw = [[row[0], 66] + row[1:] for row in plant["framed"]]
        texts = decode_with_indicator(raw, plant_chart)
        assert texts[[setting.label for setting in menu()].index(plant["setting"])] == plant["plain"]

    raw, chart = read_eye()
    eyes = decode_with_indicator(raw, chart)
    nulls, details, scores = [], [], []
    rng = Random(SEED)
    for number in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        packet, attempts = indicator_null(raw, seed)
        texts = decode_with_indicator(packet, chart)
        nulls.append({"replicate": number, "texts": texts})
        scores.append(list(map(allowed_count, texts)))
        details.append({
            "replicate": number, "seed": seed, "attempts": attempts,
            "changed_cells": sum(a != b for row, new in zip(raw, packet) for a, b in zip(row, new)),
        })

    selected = [max(range(NULL_COUNT), key=lambda index: scores[index][setting])
                for setting in range(len(menu()))]
    output = write(BULK / "indicator_outputs.json", {
        "labels": [setting.label for setting in menu()], "eyes": eyes, "nulls": nulls,
    })
    receipt = write(RESULT / "indicator.json", {
        "start_utc": started_utc, "end_utc": utc(), "wall_seconds": perf_counter() - started,
        "protocol_sha256": protocol, "script": pin(Path(__file__)),
        "command": "python3 -B scripts/work/W261/indicator.py",
        "frames": [row[:2] for row in raw], "payload_lengths": [len(row) - 2 for row in raw],
        "eye_replays": len(menu()) * len(raw), "null_replays": len(menu()) * len(raw) * NULL_COUNT,
        "plant_replays": len(menu()) * len(raw) * len(plants), "exact_plants": len(raw) * len(plants),
        "settings": [
            {"id": setting.label, "eye_prose_cells": allowed_count(eyes[index]),
             "null_prose_counts": [score[index] for score in scores],
             "selected_null_replicate": chosen + 1, "selected_null_seed": details[chosen]["seed"]}
            for index, (setting, chosen) in enumerate(zip(menu(), selected))
        ],
        "null_packets": details, "outputs": output,
    })
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
