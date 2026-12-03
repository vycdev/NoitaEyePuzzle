"""Finite two-form literal crib check and its conditional closing controls."""

import argparse
from collections import Counter
import csv
from itertools import groupby, permutations
import json
from pathlib import Path
from random import Random
from time import perf_counter

import replay


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W083"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
STARTS = (0, 2)
NULLS = 199
NULL_SEED = 83226671
SOURCE_HEADS = ("SIR MY BROTHER", "MY GREAT AND GOOD FRIEND")
SOURCE_TAILS = ("YOUR GOOD BROTHER", "YOUR GOOD FRIEND")


def normalize(text):
    return " ".join("".join(letter for letter, _ in groupby(word)) for word in text.split(" "))


HEADS = tuple(map(normalize, SOURCE_HEADS))
TAILS = tuple(map(normalize, SOURCE_TAILS))
ARMS = {"matched": TAILS, "crossed": TAILS[::-1]}


def csv_messages():
    messages = {name: [] for name in NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            message = messages[row["message"]]
            assert int(row["index"]) == len(message)
            value = int(row["value"])
            assert value == int(row["digits_base5"], 5)
            message.append(value)
    return tuple(tuple(message) for message in messages.values())


def bind(fields, chart=None):
    """Return the injective chart implied by all given cells or a contradiction."""
    forward = {} if chart is None else chart.copy()
    reverse = {value: letter for letter, value in forward.items()}
    for text, glyphs in fields:
        assert len(text) == len(glyphs)
        for letter, glyph in zip(text, glyphs):
            if (letter in forward and forward[letter] != glyph) or (
                glyph in reverse and reverse[glyph] != letter
            ):
                return None
            forward[letter] = glyph
            reverse[glyph] = letter
    return forward


def fields(packet, start, i, j, tails):
    h = tuple((text, packet[k][start : start + len(text)]) for k, text in zip((i, j), HEADS))
    t = tuple((text, packet[k][-len(text) :]) for k, text in zip((i, j), tails))
    return h, t


def grade(head, tail):
    if any(bind((field,)) is None for field in head):
        return "local_head", (), ()
    chart = bind(head)
    if chart is None:
        return "shared_head", (), ()
    predictions = tuple(
        tuple((i, chart[letter]) for i, letter in enumerate(text) if letter in chart)
        for text, _ in tail
    )
    correct = tuple(
        sum(glyphs[i] == expected for i, expected in predicted)
        for (_, glyphs), predicted in zip(tail, predictions)
    )
    if any(len(p) < 5 or c != len(p) for p, c in zip(predictions, correct)):
        return "prediction", predictions, correct
    if bind(tail, chart) is None:
        return "full_pair", predictions, correct
    return "witness", predictions, correct


def scan(packet):
    outcomes = {}
    for arm, tails in ARMS.items():
        rows = {
            (start, i, j): grade(*fields(packet, start, i, j, tails))
            for start in STARTS
            for i, j in permutations(range(len(packet)), 2)
        }
        independent = replay.scan(packet, HEADS, tails, STARTS)
        assert rows == independent, f"Independent replay disagrees in {arm}"
        outcomes[arm] = rows
    return outcomes


def witnesses(packet, outcomes):
    hits = {}
    for arm, rows in outcomes.items():
        hits[arm] = []
        for (start, i, j), (stage, predictions, _) in rows.items():
            if stage != "witness":
                continue
            head, tail = fields(packet, start, i, j, ARMS[arm])
            head_chart = bind(head)
            full_chart = bind(tail, head_chart)
            for letters, glyphs in head + tail:
                assert tuple(full_chart[letter] for letter in letters) == glyphs
            hits[arm].append(
                {
                    "placement": [start, SHORT_NAMES[i], SHORT_NAMES[j]],
                    "literal_heads": HEADS,
                    "literal_closings": ARMS[arm],
                    "predicted_cells": predictions,
                    "own_head_prediction_counts": [
                        sum(letter in HEADS[k] for letter in text)
                        for k, (text, _) in enumerate(tail)
                    ],
                    "head_chart": head_chart,
                    "field_chart": full_chart,
                }
            )
    return hits


def random_body(rng, length, fixed, alphabet):
    values = []
    for position in range(length):
        if position in fixed:
            values.append(fixed[position])
            continue
        previous = values[-1] if values else None
        next_fixed = fixed.get(position + 1)
        values.append(rng.choice([x for x in alphabet if x not in (previous, next_fixed)]))
    assert all(x != y for x, y in zip(values, values[1:]))
    return tuple(values)


def plant(seed, start, i, j, tails=TAILS):
    rng = Random(seed)
    alphabet = range(83)
    chart = dict(zip(" ABCDEFGHIJKLMNOPQRSTUVWXYZ", rng.sample(alphabet, 83)))
    packet = []
    for k, length in enumerate(LENGTHS):
        fixed = {}
        if k in (i, j):
            form = (i, j).index(k)
            fixed.update((start + n, chart[c]) for n, c in enumerate(HEADS[form]))
            tail = tails[form]
            fixed.update((length - len(tail) + n, chart[c]) for n, c in enumerate(tail))
        packet.append(random_body(rng, length, fixed, alphabet))
    return tuple(packet), chart


def validate_plant(seed, start, i, j):
    packet, chart = plant(seed, start, i, j)
    outcomes = scan(packet)
    expected = (start, i, j)
    assert outcomes["matched"][expected][0] == "witness"
    head, tail = fields(packet, *expected, TAILS)
    for letters, glyphs in head + tail:
        assert tuple(chart[letter] for letter in letters) == glyphs
    return {
        "seed": seed,
        "expected": [start, SHORT_NAMES[i], SHORT_NAMES[j]],
        "literal_cells_replayed": sum(len(letters) for letters, _ in head + tail),
        "witnesses": witnesses(packet, outcomes),
    }


def shuffle_closings(packet, rng):
    shorter, longer = sorted(map(len, TAILS))
    shuffled_packet = []
    for body in packet:
        end = list(body[-shorter:])
        rng.shuffle(end)
        shuffled = body[:-shorter] + tuple(end)
        assert Counter(shuffled[-shorter:]) == Counter(body[-shorter:])
        assert Counter(shuffled[-longer:]) == Counter(body[-longer:])
        shuffled_packet.append(shuffled)
    return tuple(shuffled_packet)


def local_counts(packet):
    return {
        str(start): {
            form: {
                "heads": [
                    SHORT_NAMES[k]
                    for k, body in enumerate(packet)
                    if bind(((head, body[start : start + len(head)]),)) is not None
                ],
                "closings": [
                    SHORT_NAMES[k]
                    for k, body in enumerate(packet)
                    if bind(((tail, body[-len(tail) :]),)) is not None
                ],
                "self_consistent_pairs": [
                    SHORT_NAMES[k]
                    for k, body in enumerate(packet)
                    if bind(((head, body[start : start + len(head)]), (tail, body[-len(tail) :])))
                    is not None
                ],
            }
            for form, head, tail in zip(("royal", "republican"), HEADS, TAILS)
        }
        for start in STARTS
    }


def arm_counts(outcomes):
    return [
        sum(stage == "witness" for stage, _, _ in outcomes[arm].values())
        for arm in ARMS
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="Run time recorded by date -u")
    args = parser.parse_args()
    clock = perf_counter()
    assert HEADS == tuple(map(replay.normalize_literal, SOURCE_HEADS))
    assert TAILS == tuple(map(replay.normalize_literal, SOURCE_TAILS))
    plants = [validate_plant(8322, 0, 0, 1), validate_plant(8323, 2, 6, 8)]
    raw = csv_messages()
    assert raw == replay.physical_packets(ROOT)
    eye = tuple(body[1:] for body in raw)
    assert tuple(map(len, eye)) == LENGTHS
    rng = Random(NULL_SEED)
    eye_outcomes = scan(eye)
    counts = arm_counts(eye_outcomes)
    null_counts = [arm_counts(scan(shuffle_closings(eye, rng))) for _ in range(NULLS)]
    exceedances = sum(max(row) >= counts[0] for row in null_counts)

    result = {
        "run_started_utc": args.utc,
        "python_source": "scripts/work/W083/screen.py",
        "heads": HEADS,
        "closings": TAILS,
        "common_starts": STARTS,
        "body_lengths": dict(zip(SHORT_NAMES, LENGTHS)),
        "raw_trigrams_replayed": sum(map(len, raw)),
        "menu_placements_per_arm": len(eye_outcomes["matched"]),
        "stages": {
            name: dict(Counter(row[0] for row in outcomes.values()))
            for name, outcomes in eye_outcomes.items()
        },
        "local_checks": local_counts(eye),
        "eye_witnesses": witnesses(eye, eye_outcomes),
        "plants": plants,
        "arm_count_order": list(ARMS),
        "eye_arm_counts": counts,
        "null_seed": NULL_SEED,
        "null_arm_counts": null_counts,
        "null_exceedances": exceedances,
        "inclusive_tail": (1 + exceedances) / (1 + NULLS),
        "placements_independently_replayed": (1 + len(plants) + NULLS) * 2 * len(eye_outcomes["matched"]),
        "elapsed_seconds": perf_counter() - clock,
    }
    (RESULTS / "screen.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "null_arm_counts"}, indent=2))


if __name__ == "__main__":
    main()
