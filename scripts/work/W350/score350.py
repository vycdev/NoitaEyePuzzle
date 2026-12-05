"""Score only public glyphs and groupings. This module has no answer-file route."""

import hashlib
import json
from math import fsum, log
from pathlib import Path
import sys
from time import perf_counter

PERIOD = 34
LABELS = 83
PREFIX = 24


def score_groups(train, held, groups):
    logs = [None] * PERIOD
    for group in groups:
        counts = [sum(train[phase][glyph] for phase in group) for glyph in range(LABELS)]
        denominator = sum(counts) + LABELS
        row = tuple(log((count + 1) / denominator) for count in counts)
        for phase in group:
            logs[phase] = row
    return fsum(logs[phase][glyph] for phase, glyph in held)


def cells(packet, body_indices, prefix=PREFIX):
    return [((position - 1) % PERIOD, glyph) for body in body_indices
            for position, glyph in enumerate(packet[body]) if position >= prefix]


def score_packet(packet):
    assert sorted(packet) == ["id", "matchings", "panels"]
    assert len(packet["panels"]) == 9 and len(packet["matchings"]) == 40
    train = [[0] * LABELS for _ in range(PERIOD)]
    test = [[0] * LABELS for _ in range(PERIOD)]
    for phase, glyph in cells(packet["panels"], range(6)):
        train[phase][glyph] += 1
    held = cells(packet["panels"], range(6, 9))
    for phase, glyph in held:
        test[phase][glyph] += 1
    for matching in packet["matchings"]:
        assert all(len(pair) == 2 for pair in matching)
        assert sorted(phase for pair in matching for phase in pair) == list(range(PERIOD))
    groups = [[[phase] for phase in range(PERIOD)], *packet["matchings"]]
    digest = hashlib.sha256(bytes(count for table in (train, test) for row in table for count in row))
    return {
        "id": packet["id"], "heldout": len(held), "histograms_sha256": digest.hexdigest(),
        "log_probabilities": [score_groups(train, held, grouping) for grouping in groups],
    }


def run(public_path, score_path, seal_path):
    start = perf_counter()
    payload = public_path.read_bytes()
    scores = [score_packet(packet) for packet in json.loads(payload)]
    score_bytes = (json.dumps(scores, separators=(",", ":"), allow_nan=False) + "\n").encode()
    with score_path.open("xb") as handle:
        handle.write(score_bytes)
    seal = {
        "packets_sha256": hashlib.sha256(payload).hexdigest(),
        "scores_sha256": hashlib.sha256(score_bytes).hexdigest(),
        "scorer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "tickets": len(scores), "scoring_seconds": perf_counter() - start,
    }
    with seal_path.open("x", encoding="utf-8") as handle:
        json.dump(seal, handle, indent=2)
        handle.write("\n")
    print(f"Sealed {len(scores)} score rows in {seal['scoring_seconds']:.3f}s")


if __name__ == "__main__":
    run(*(Path(argument) for argument in sys.argv[1:]))
