"""Predict W124's held-out contexts from its disclosed packet alone."""

import time
from collections import Counter, defaultdict

from prepare import GENERATED, digest, read_json, utc, write_json


def learn(labelled, min_spans=2):
    support = defaultdict(set)
    tails = Counter()
    for span_number, span in enumerate(labelled):
        for cell in span:
            if cell is not None:
                glyph, pair = cell
                support[glyph].add((span_number, pair))
                tails[pair[1]] += 1
    bindings = {}
    for glyph, observations in support.items():
        spans = {number for number, _ in observations}
        values = {pair for _, pair in observations}
        if len(spans) >= min_spans and len(values) == 1:
            bindings[glyph] = next(iter(values))
    trailing = min(tails, key=lambda letter: (-tails[letter], letter)) if tails else None
    return bindings, trailing


def predict_body(cipher, bindings, trailing):
    paired = [bindings.get(label) for label in cipher]
    rows = []
    for start, triple in enumerate(zip(paired, paired[1:], paired[2:])):
        if None not in triple:
            rows.append([start, "".join(triple), "".join(pair[0] + trailing for pair in triple)])
    return rows


def predict_packet(given, min_spans=2):
    bindings, trailing = learn(given["labelled"], min_spans)
    return {
        "bindings": [[glyph, bindings[glyph]] for glyph in sorted(bindings)],
        "trailing_mode": trailing,
        "holdouts": [predict_body(body, bindings, trailing) for body in given["holdouts"]],
    }


def main():
    started, tick = utc(), time.monotonic()
    input_path = GENERATED / "primary_inputs.json"
    output_path = GENERATED / "primary_predictions.json"
    given = read_json(input_path)
    predictions = {
        language: [predict_packet(packet) for packet in cohort]
        for language, cohort in given.items()
    }
    write_json(output_path, predictions)
    write_json(GENERATED / "primary_prediction_seal.json", {
        "started_utc": started,
        "finished_utc": utc(),
        "elapsed_seconds": round(time.monotonic() - tick, 6),
        "inputs_sha256": digest(input_path),
        "predictions_sha256": digest(output_path),
    })
    print("Saved held-out starts and predictions for all 48 bodies")


if __name__ == "__main__":
    main()
