"""Fixed W258 crib screen. Run from the repository root with python3 -B."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from itertools import product
from pathlib import Path
import random
import re
import string
import time


ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
NOTE = ROOT / "notes/work/WORK_W258.md"
MESSAGES = ROOT / "data/derived/messages.json"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"
RESULTS = ROOT / "results/work/W258"
GENERATED = ROOT / "generated/work_W258"
BODIES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = dict(zip(BODIES, (98, 102, 117, 101, 136, 123, 118, 119, 113)))
SHORT_WORDS = ("FUR", "MICH", "VND", "ALLE", "MIN", "ERBEN")
LONG_WORDS = SHORT_WORDS[:3] + ("FUR",) + SHORT_WORDS[3:]
MODES = ("occurrence", "event", "stationary")
LABELS = tuple(range(83))
WIDTHS = (22, 25)
TRAIN = tuple(range(14)) + tuple(range(22, 32)) + tuple(range(35, 39))
SUFFIX = tuple(range(14, 22)) + tuple(range(39, 47))
SLOT = tuple(range(32, 35))
ATLAS_RECORD = re.compile(
    r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|",
    re.M,
)


def atlas_rows():
    rows = ATLAS_RECORD.findall(ATLAS.read_text())
    assert [row[0] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    for id_, a, left, end_a, b, right, end_b in rows:
        start_a, start_b = int(left), int(right)
        assert int(end_a) - start_a == int(end_b) - start_b
        yield id_, (a, start_a), (b, start_b)


def placements():
    for id_, a, b in atlas_rows():
        for displacement, short_first in product(range(-2, 3), (True, False)):
            entries = (a, b) if short_first else (b, a)
            legs = tuple((name, start + displacement) for name, start in entries)
            yield (id_, displacement, short_first), legs


def load_csv():
    bodies = {body: [] for body in BODIES}
    with TRIGRAMS.open(newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            name = row["message"]
            body = name[0].upper() + name[-1]
            assert name == {"E": "east", "W": "west"}[body[0]] + body[-1]
            assert len(bodies[body]) == int(row["index"])
            bodies[body].append(int(row["value"]))
    trimmed = {body: tuple(values[1:]) for body, values in bodies.items()}
    assert {body: len(seq) for body, seq in trimmed.items()} == LENGTHS
    return trimmed


def word_pair(seed=None):
    if seed is None:
        words = dict(zip(SHORT_WORDS, SHORT_WORDS))
    else:
        randomizer = random.Random(seed)
        words = {word: "".join(randomizer.sample(word, len(word))) for word in SHORT_WORDS}
    return tuple("".join(words[word] for word in variant) for variant in (SHORT_WORDS, LONG_WORDS))


def tags_for(text, mode):
    counter = Counter()
    tags = []
    for index, letter in enumerate(text):
        if mode == "occurrence":
            parity = counter[letter] % 2
        elif mode == "event":
            parity = index % 2
        else:
            parity = 0
        tags.append((letter, parity))
        counter[letter] += 1
    return tuple(tags)


def model(texts, mode):
    tags = tags_for(texts[0], mode) + tags_for(texts[1], mode)
    training_tags = {tags[index] for index in TRAIN}
    forecasts = tuple(index for index in SUFFIX if tags[index] in training_tags)
    return tags, forecasts, len({tags[index] for index in forecasts})


def bind(tags, glyphs, positions, seen_tags, seen_glyphs):
    for index in positions:
        tag, glyph = tags[index], glyphs[index]
        if tag in seen_tags and glyphs[seen_tags[tag]] != glyph:
            return ["split", seen_tags[tag], index]
        if glyph in seen_glyphs and tags[seen_glyphs[glyph]] != tag:
            return ["collision", seen_glyphs[glyph], index]
        seen_tags.setdefault(tag, index)
        seen_glyphs.setdefault(glyph, index)
    return None


def evaluate(glyphs, spec):
    tags, forecasts, distinct = spec
    seen_tags, seen_glyphs = {}, {}
    training_conflict = bind(tags, glyphs, TRAIN, seen_tags, seen_glyphs)
    if training_conflict is not None:
        return {"stage": "training", "conflict": training_conflict, "score": 0}
    forecast_mismatches = [
        [seen_tags[tags[index]], index]
        for index in forecasts
        if glyphs[seen_tags[tags[index]]] != glyphs[index]
    ]
    if forecast_mismatches:
        return {"stage": "forecast", "mismatches": forecast_mismatches, "score": 0}
    late_conflict = bind(tags, glyphs, SUFFIX + SLOT, seen_tags, seen_glyphs)
    if late_conflict is not None:
        return {"stage": "residual", "conflict": late_conflict, "score": 0}
    score = len(forecasts) if len(forecasts) >= 4 and distinct >= 2 else 0
    return {"stage": "full", "forecast_cells": len(forecasts), "forecast_tags": distinct, "score": score}


def read_placement(bodies, legs):
    parts = []
    for (name, start), width in zip(legs, WIDTHS):
        if not 0 <= start <= len(bodies[name]) - width:
            return None
        parts.extend(bodies[name][start:start + width])
    return tuple(parts)


def menu_windows(bodies):
    return [(layout, legs, read_placement(bodies, legs)) for layout, legs in placements()]


def menu(windows, spec, retain_rows=False):
    rows = []
    counts = Counter()
    score = 0
    for layout, legs, glyphs in windows:
        outcome = {"stage": "boundary", "score": 0} if glyphs is None else evaluate(glyphs, spec)
        counts[outcome["stage"]] += 1
        score = max(score, outcome["score"])
        if retain_rows or outcome["stage"] == "full":
            rows.append({"layout": layout, "legs_short_long": legs, **outcome})
    return {"stage_counts": dict(counts), "score": score, "rows": rows}


def clean(sequence):
    return all(a != b for a, b in zip(sequence, sequence[1:]))


def fill_body(length, start, foreground, randomizer):
    body = list(foreground)
    for _ in range(start):
        body.insert(0, randomizer.choice([value for value in LABELS if value != body[0]]))
    while len(body) < length:
        body.append(randomizer.choice([value for value in LABELS if value != body[-1]]))
    assert clean(body)
    return body


def make_plant(case, layout, legs, spec):
    randomizer = random.Random(258100 + case)
    chart = dict(zip(product(string.ascii_uppercase, (0, 1)), randomizer.sample(LABELS, 52)))
    tags, forecasts, _ = spec
    encoded = tuple(chart[tag] for tag in tags)
    segments = (encoded[:22], encoded[22:])
    placements_by_body = {name: (start, segment) for (name, start), segment in zip(legs, segments)}
    bodies = {}
    for name in BODIES:
        if name in placements_by_body:
            start, foreground = placements_by_body[name]
        else:
            start, foreground = 0, (randomizer.choice(LABELS),)
        bodies[name] = fill_body(LENGTHS[name], start, foreground, randomizer)
    assert read_placement(bodies, legs) == encoded

    changed = {name: seq.copy() for name, seq in bodies.items()}
    training_glyphs = sorted({encoded[index] for index in TRAIN})
    if case < 8:
        indices = forecasts[:1]
        replacements = sorted(set(LABELS) - set(encoded))
    else:
        indices = [index for index in SUFFIX if index not in forecasts]
        replacements = training_glyphs

    def legal_changes():
        for index in indices:
            name, start = legs[index >= 22]
            offset = index if index < 22 else index - 22
            cell = start + offset
            for label in replacements:
                if label != changed[name][cell] and label != changed[name][cell - 1]:
                    if cell + 1 == len(changed[name]) or label != changed[name][cell + 1]:
                        yield name, cell, label

    body, cell, label = next(legal_changes())
    mutation = (body, cell, changed[body][cell], label)
    changed[body][cell] = label
    assert clean(changed[body])
    return {
        "case": case,
        "layout": layout,
        "legs_short_long": legs,
        "chart": {f"{letter}{phase}": value for (letter, phase), value in chart.items()},
        "bodies": bodies,
        "mutation": mutation,
        "control_bodies": changed,
    }


def run_plants(texts):
    started = time.monotonic()
    specs = {mode: model(texts, mode) for mode in MODES}
    options = list(placements())
    random.Random(258001).shuffle(options)
    plants, rows = [], []
    for case, (layout, legs) in enumerate(options[:16]):
        plant = make_plant(case, layout, legs, specs["occurrence"])
        positive = menu_windows(plant["bodies"])
        negative = menu_windows(plant["control_bodies"])
        experiments = {
            mode: {"positive": menu(positive, spec), "chart_break": menu(negative, spec)}
            for mode, spec in specs.items()
        }
        result = experiments["occurrence"]
        assert any(row["layout"] == layout and row["score"] > 0 for row in result["positive"]["rows"])
        assert not result["chart_break"]["rows"]
        intended_break = evaluate(read_placement(plant["control_bodies"], legs), specs["occurrence"])
        assert intended_break["stage"] == ("forecast" if case < 8 else "residual")
        plants.append(plant)
        rows.append({"case": case, "layout": layout, "intentional_break": intended_break, "models": experiments})
    dump(GENERATED / "plants.json", plants)
    dump(RESULTS / "plants.json", {"rows": rows, "seconds": time.monotonic() - started})


def run_eye(texts):
    started = time.monotonic()
    assert (RESULTS / "plants.json").is_file(), "Qualify the controls first"
    bodies = load_csv()
    windows = menu_windows(bodies)
    specs = {mode: model(texts, mode) for mode in MODES}
    observed = {mode: menu(windows, spec, True) for mode, spec in specs.items()}
    nulls = []
    for draw in range(199):
        shuffled = word_pair(258300 + draw)
        nulls.append({
            "seed": 258300 + draw,
            "clauses": shuffled,
            "models": {
                mode: menu(windows, model(shuffled, mode))
                for mode in MODES
            },
        })
    counts = {
        mode: sum(null["models"][mode]["score"] >= observed[mode]["score"] for null in nulls)
        for mode in MODES
    }
    dump(RESULTS / "eye.json", {
        "sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                   for path in (ATLAS, MESSAGES, TRIGRAMS)},
        "protocol_sha256": hashlib.sha256(protocol().encode()).hexdigest(),
        "clauses": texts,
        "model_forecasts": {mode: {"indices_short_then_long": spec[1], "distinct_tags": spec[2]}
                            for mode, spec in specs.items()},
        "observed": observed,
        "nulls": nulls,
        "tail_numerator": {mode: count + 1 for mode, count in counts.items()},
        "tail_denominator": 200,
        "seconds": time.monotonic() - started,
    })


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")


def protocol():
    fixed = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    return fixed.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0].strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "eye"))
    args = parser.parse_args()
    texts = word_pair()
    if args.stage == "plants":
        run_plants(texts)
    else:
        run_eye(texts)


if __name__ == "__main__":
    main()
