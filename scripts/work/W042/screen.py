"""Test the W042 literal crib on its frozen menu of body starts."""

import csv
import json
import random
from pathlib import Path
from string import ascii_uppercase
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "data/derived/trigrams.csv"
RESULT = ROOT / "results/work/W042/screen.json"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
STARTS = (0, 9, 24)
PREFIX = "HEREIMSAFEIAMSAFEILEFTTHEOTHERSBEHIND"
SUFFIX = "ANDIHAVELOCKEDMYRESEARCHSOTHATONLYTHOSEWITHREALUNDERSTANDINGCANREACHIT"
QUOTE = PREFIX + SUFFIX
MENU = [(name, start) for name, length in zip(NAMES, LENGTHS)
        for start in STARTS if start + len(QUOTE) <= length]
PLANT_CELL = ("E3", 9)
PLANT_SEED = 42001
NULL_SEED = 42002
NULL_DRAWS = 199


def load_eyes():
    raw = {name: [] for name in NAMES}
    with INPUT.open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            side = {"east": "E", "west": "W"}[row["message"][:-1]]
            message = raw[side + row["message"][-1]]
            assert int(row["index"]) == len(message)
            assert int(row["digits_base5"], 5) == int(row["value"])
            message.append(int(row["value"]))
    assert all(message[1] == 66 for message in raw.values())
    bodies = {name: message[1:] for name, message in raw.items()}
    assert tuple(map(len, bodies.values())) == LENGTHS
    return bodies


def first_conflict(quote, glyphs):
    assert len(quote) == len(glyphs)
    first_letter, first_glyph = {}, {}
    for right, (letter, glyph) in enumerate(zip(quote, glyphs)):
        same_letter = first_letter.setdefault(letter, right)
        same_glyph = first_glyph.setdefault(glyph, right)
        candidates = []
        if glyphs[same_letter] != glyph:
            candidates.append((same_letter, "equal letters have different glyphs"))
        if quote[same_glyph] != letter:
            candidates.append((same_glyph, "different letters have equal glyphs"))
        if candidates:
            left, kind = min(candidates)
            return {"indices": [left, right], "letters": quote[left] + letter,
                    "glyphs": [glyphs[left], glyph], "kind": kind}
    return None


def check(quote, glyphs):
    split = len(PREFIX)
    conflict = first_conflict(quote[:split], glyphs[:split])
    if conflict is not None:
        return {"prefix_exact": False, "predictions": 0, "correct": 0,
                "full_exact": False, "qualifies": False, "first_conflict": conflict}

    mapping = dict(zip(quote[:split], glyphs[:split]))
    predictions = [(i, mapping[quote[i]]) for i in range(split, len(quote))
                   if quote[i] in mapping]
    correct = sum(glyphs[i] == expected for i, expected in predictions)
    conflict = first_conflict(quote, glyphs)
    full_exact = conflict is None
    qualifies = len(predictions) >= 6 and correct == len(predictions) and full_exact
    if qualifies:
        full_key = dict(zip(quote, glyphs))
        assert [full_key[letter] for letter in quote] == glyphs
    return {"prefix_exact": True, "predictions": len(predictions), "correct": correct,
            "full_exact": full_exact, "qualifies": qualifies, "first_conflict": conflict}


def scan(quote, bodies):
    return [{"body": name, "start": start, **check(quote, bodies[name][start:start + len(quote)])}
            for name, start in MENU]


def plant():
    rng = random.Random(PLANT_SEED)
    key = dict(zip(ascii_uppercase, rng.sample(range(83), len(ascii_uppercase))))
    encoded = [key[letter] for letter in QUOTE]
    bodies = {}
    for name, length in zip(NAMES, LENGTHS):
        body = []
        for i in range(length):
            relative = i - PLANT_CELL[1]
            if name == PLANT_CELL[0] and 0 <= relative < len(QUOTE):
                body.append(encoded[relative])
                continue
            forbidden = set(body[-1:])
            if name == PLANT_CELL[0] and relative == -1:
                forbidden.add(encoded[0])
            body.append(rng.choice([glyph for glyph in range(83) if glyph not in forbidden]))
        bodies[name] = body

    quote_index = max(i for i in range(len(PREFIX), len(QUOTE)) if QUOTE[i] in PREFIX)
    index = PLANT_CELL[1] + quote_index
    planted_body = bodies[PLANT_CELL[0]]
    forbidden = set(encoded) | {planted_body[index - 1], planted_body[index + 1]}
    changed = min(set(range(83)) - forbidden)
    return bodies, {"body": PLANT_CELL[0], "index": index, "quote_index": quote_index,
                    "old_glyph": planted_body[index], "new_glyph": changed}


def counts(rows):
    return {field: sum(row[field] for row in rows)
            for field in ("prefix_exact", "full_exact", "qualifies")}


def main():
    started = perf_counter()
    assert len(MENU) == 12 and len(PREFIX) == 37 and len(QUOTE) == 107
    planted, patch = plant()
    control = scan(QUOTE, planted)
    altered = {**planted, patch["body"]: planted[patch["body"]].copy()}
    altered[patch["body"]][patch["index"]] = patch["new_glyph"]
    fault = scan(QUOTE, altered)
    true_cell = MENU.index(PLANT_CELL)
    assert control[true_cell]["qualifies"]
    assert fault[true_cell]["prefix_exact"] and not fault[true_cell]["full_exact"]
    assert fault[true_cell]["correct"] == fault[true_cell]["predictions"] - 1

    eyes = load_eyes()
    eye = scan(QUOTE, eyes)
    for row in eye:
        index = row["start"] + 21
        row["left_the_glyphs"] = eyes[row["body"]][index:index + 2]

    rng = random.Random(NULL_SEED)
    null = []
    for _ in range(NULL_DRAWS):
        prefix, suffix = list(PREFIX), list(SUFFIX)
        rng.shuffle(prefix)
        rng.shuffle(suffix)
        rows = scan("".join(prefix + suffix), eyes)
        scores = counts(rows)
        null.append({**scores, "max": int(scores["qualifies"] > 0)})
    observed = int(any(row["qualifies"] for row in eye))
    ge = sum(draw["max"] >= observed for draw in null)
    result = {"starts": STARTS, "lengths": dict(zip(NAMES, LENGTHS)),
              "prefix": PREFIX, "suffix": SUFFIX, "plant_seed": PLANT_SEED,
              "plant_bodies": planted, "patch": patch, "plant": control, "fault": fault,
              "eye": eye, "eye_counts": counts(eye), "observed_max": observed,
              "null_seed": NULL_SEED, "null": null, "null_ge": ge,
              "inclusive_tail": (1 + ge) / (1 + NULL_DRAWS),
              "seconds": perf_counter() - started}
    RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("eye_counts", "null_ge", "inclusive_tail", "seconds")}))


if __name__ == "__main__":
    main()
