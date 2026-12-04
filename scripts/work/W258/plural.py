"""Check the plural counterpart of the heirs clause with the same optional FUR."""

from collections import Counter
from itertools import product
import json
from random import Random
import string
import time

import coverage
import replay
import screen


SHORT = ("FUR", "VNS", "VND", "ALLE", "VNSER", "ERBEN")
LONG = SHORT[:3] + ("FUR",) + SHORT[3:]
WIDTHS = (23, 26)
TRAINING = (tuple(range(13)), tuple(range(9)) + tuple(range(12, 16)))
SUFFIX_STARTS = (13, 16)


def words(seed=None):
    if seed is None:
        return tuple("".join(text) for text in (SHORT, LONG))
    rng = Random(seed)
    mapping = {word: "".join(rng.sample(word, len(word))) for word in SHORT}
    return tuple("".join(mapping[word] for word in text) for text in (SHORT, LONG))


def model(texts):
    rows = [coverage.source_data(text, train, suffix) for text, train, suffix in zip(texts, TRAINING, SUFFIX_STARTS)]
    tags = rows[0]["tags"] + rows[1]["tags"]
    training = TRAINING[0] + tuple(WIDTHS[0] + index for index in TRAINING[1])
    suffix = tuple(range(SUFFIX_STARTS[0], WIDTHS[0])) + tuple(range(WIDTHS[0] + SUFFIX_STARTS[1], sum(WIDTHS)))
    trained = tuple(tags[index] for index in training)
    forecasts = [(training[trained.index(tags[index])], index) for index in suffix if tags[index] in trained]
    return tags, training, forecasts


def compare(glyphs, spec):
    tags, training, forecasts = spec
    training_tags = [tags[i] for i in training]
    training_symbols = [glyphs[i] for i in training]
    trained = coverage.repeat_pairs(training_tags) == coverage.repeat_pairs(training_symbols)
    exact = coverage.repeat_pairs(tags) == coverage.repeat_pairs(glyphs)
    assert trained == (coverage.blocks(training_tags) == coverage.blocks(training_symbols))
    assert exact == (coverage.blocks(tags) == coverage.blocks(glyphs))
    predict = trained and all(glyphs[first] == glyphs[second] for first, second in forecasts)
    enough = len(forecasts) >= 4 and len({tags[second] for _, second in forecasts}) >= 2
    assert not exact or predict
    return {"training": trained, "forecasts_match": predict, "exact": exact,
            "score": len(forecasts) if exact and enough else 0}


def extract(bodies, legs):
    return tuple(tuple(bodies[body][start:start + width]) for (body, start), width in zip(legs, WIDTHS))


def shared_windows(bodies, positions):
    for key, legs in positions:
        slices = extract(bodies, legs)
        glyphs = slices[0] + slices[1] if tuple(map(len, slices)) == WIDTHS else None
        yield key, legs, glyphs


def shared_summary(windows, spec):
    counts = Counter({"layouts": len(windows)})
    score = 0
    rows = []
    for key, legs, glyphs in windows:
        if glyphs is None:
            counts["boundary"] += 1
            continue
        result = compare(glyphs, spec)
        counts.update({flag: int(result[flag]) for flag in ("training", "forecasts_match", "exact")})
        score = max(score, result["score"])
        if result["exact"]:
            rows.append({"layout": key, "legs_short_long": legs, **result})
    return {"counts": dict(counts), "score": score, "matches": rows}


def replace_foregrounds(bodies, legs, encoded):
    for (name, start), new_leg in zip(legs, encoded):
        body = bodies[name]
        stop = start + len(new_leg)
        assert 0 < start < stop < len(body)
        body[start:stop] = new_leg
        for index in (start - 1, stop):
            a = body[index - 1] if index else None
            b = body[index + 1] if index + 1 < len(body) else None
            if body[index] in (a, b):
                body[index] = next(value for value in screen.LABELS if value not in (a, b))
        assert screen.clean(body)


def plant_audit(texts, spec):
    plants = json.loads((screen.GENERATED / "plants.json").read_text())
    tags, _, forecasts = spec
    forecasts_cell = forecasts[0][1]
    fingerprints = []
    for plant in plants:
        case = plant["case"]
        rng = Random(259100 + case)
        chart = dict(zip(product(string.ascii_uppercase, (0, 1)), rng.sample(screen.LABELS, 52)))
        foreground = tuple(chart[tag] for tag in tags)
        independent = tuple(chart[(letter, text[:pos].count(letter) % 2)]
                            for text in texts for pos, letter in enumerate(text))
        assert foreground == independent
        bodies = plant["bodies"]
        legs = plant["legs_short_long"]
        replace_foregrounds(bodies, legs, (foreground[:WIDTHS[0]], foreground[WIDTHS[0]:]))
        pos = list(replay.atlas_placements())
        positive = shared_summary(list(shared_windows(bodies, pos)), spec)
        assert any(row["layout"] == plant["layout"] and row["score"] > 0 for row in positive["matches"])
        name, start = legs[forecasts_cell >= WIDTHS[0]]
        body = bodies[name]
        index = start + forecasts_cell - (WIDTHS[0] if forecasts_cell >= WIDTHS[0] else 0)
        body[index] = next(value for value in screen.LABELS
                           if value not in foreground and value not in (body[index - 1], body[index + 1]))
        assert screen.clean(body)
        control = shared_summary(list(shared_windows(bodies, pos)), spec)
        assert not any(row["layout"] == plant["layout"] for row in control["matches"])
        fingerprints.append({"case": case, "positive": positive, "mutated": control})
    assert len(fingerprints) == 16
    return fingerprints


def main():
    started = time.monotonic()
    texts = words()
    model_spec = model(texts)
    plants = plant_audit(texts, model_spec)
    bodies = replay.physical()
    joint_windows = list(shared_windows(bodies, replay.atlas_placements()))
    independent = list(replay.atlas_placements(independent=True))
    banks = [coverage.body_windows(bodies, width, train) for width, train in zip(WIDTHS, TRAINING)]
    assert [len(joint_windows), len(independent)] == [180, 900]
    assert list(map(len, banks)) == [829, 802]
    shared = shared_summary(joint_windows, model_spec)
    local = coverage.examine(banks, independent, texts, True, TRAINING, SUFFIX_STARTS)
    nulls = []
    for draw in range(199):
        seed = 259200 + draw
        variants = words(seed)
        nulls.append({"seed": seed, "shared": shared_summary(joint_windows, model(variants)),
                      "independent": coverage.examine(banks, independent, variants, False, TRAINING, SUFFIX_STARTS)})
    screen.dump(screen.RESULTS / "plural.json", {
        "clauses": texts,
        "forecast_cells": len(model_spec[2]),
        "forecast_tags": len({model_spec[0][i] for _, i in model_spec[2]}),
        "plants": plants,
        "eye_shared": shared,
        "eye_independent": local,
        "nulls": nulls,
        "tail_numerator": 1 + sum(null["shared"]["score"] >= shared["score"] for null in nulls),
        "tail_denominator": 200,
        "seconds": time.monotonic() - started,
    })


if __name__ == "__main__":
    main()
