"""Check the effect of slot-specific and whole-unit chart entries."""

from collections import Counter
import random
from time import perf_counter

import replay
import screen


SEEDS = range(824001, 824129)
RUNGS = (6, 16, 24, 48, 96)
SHARING = {"pooled": (1, 1), "ordinary_slots": (2, 1), "all_slots": (2, 4)}


def chart_slot(pos, boundary, duration, sharing):
    ordinary, switched = sharing
    within_switch = pos - boundary
    if 0 <= within_switch < duration:
        return 2 + within_switch % switched
    return pos % ordinary


def sliced_slots(boundary, duration, sharing):
    ordinary, switched = sharing
    stop = min(40, boundary + duration)
    slots = [slot for _ in range(40 // ordinary) for slot in range(ordinary)]
    sequence = [slot + 2 for _ in range(40 // switched) for slot in range(switched)]
    slots[boundary:stop] = sequence[:stop - boundary]
    return slots


def encode(text, charts, recipe, duration, sharing):
    boundary, interior = (recipe[k] for k in ("boundary", "interior"))
    real = [charts[chart_slot(pos, boundary, duration, sharing)][letter] for pos, letter in enumerate(text)]
    separate = [charts[slot][letter] for slot, letter in zip(sliced_slots(boundary, duration, sharing), text)]
    assert real == separate
    real[interior] = screen.MARKER
    real.insert(boundary, screen.MARKER)
    return real


def fit(records, duration, sharing):
    forward = [{} for _ in range(6)]
    reverse = [{} for _ in range(6)]
    consistent = True
    for row in records:
        glyphs, boundary, _ = screen.parse(row)
        for pos, (letter, glyph) in enumerate(zip(row["plain"], glyphs)):
            if letter == "?":
                continue
            which = chart_slot(pos, boundary, duration, sharing)
            if forward[which].get(letter, glyph) != glyph or reverse[which].get(glyph, letter) != letter:
                consistent = False
            forward[which][letter] = glyph
            reverse[which][glyph] = letter
    return forward if consistent else None


def independent_fit(records, duration, sharing):
    relations = [set() for _ in range(6)]
    for row in records:
        aligned, interior, boundary = replay.alignment(row)
        slots = sliced_slots(boundary, duration, sharing)
        for pos, (slot, letter, glyph) in enumerate(zip(slots, row["plain"], aligned)):
            if pos != interior:
                relations[slot].add((letter, glyph))
    for pairs in relations:
        if len(pairs) != len({item[0] for item in pairs}) or len(pairs) != len({item[1] for item in pairs}):
            return None
    return [dict(pairs) for pairs in relations]


def predict(held, model, duration, sharing):
    _, boundary, _ = screen.parse(held)
    if model is None:
        return [None] * 40
    return [model[chart_slot(pos, boundary, duration, sharing)].get(letter) for pos, letter in enumerate(held["plain"])]


def grade(train, withheld, answers, duration, sharing, totals, work):
    charts = fit(train, duration, sharing)
    alternate = independent_fit(train, duration, sharing)
    assert alternate == charts
    predicted = [predict(row, charts, duration, sharing) for row in withheld]
    for row, prediction in zip(withheld, predicted):
        _, boundary = replay.geometry(row)
        if alternate is None:
            assert prediction == [None] * 40
        else:
            assert prediction == [
                alternate[slot].get(letter) for slot, letter in zip(sliced_slots(boundary, duration, sharing), row["plain"])
            ]
    example_grades = [
        screen.grade_preds({"plain": row["plain"], "printed": printed}, pred)
        for row, printed, pred in zip(withheld, answers, predicted)
    ]
    result = screen.tally(example_grades, charts is not None)
    assert result == replay.window_grading(withheld, predicted, answers, alternate)
    totals.update(result["boundary_outcomes"])
    totals.update({"consistent": result["fit"], "qualifying": result["hits"] >= 4})
    work.update({"fits": 1, "prediction_cells": len(withheld) * 40})


def build_records(texts, recipes, maps, duration, sharing, work):
    shown, hidden, answers = [], [], []
    for i, (text, recipe) in enumerate(zip(texts, recipes)):
        printed = encode(text, maps, recipe, duration, sharing)
        record = screen.expose(text, recipe, printed, train=i >= 6)
        assert replay.geometry(record) == (recipe["interior"], recipe["boundary"])
        if i >= 6:
            shown.append(record)
        else:
            hidden.append(record)
            answers.append(printed)
        work["physical_glyphs"] += len(printed)
    return shown, hidden, answers


def whole_block_key(word, seed):
    index = 0
    for letter in word:
        index = 26 * index + screen.LETTERS.index(letter)
    # Multiplication by 13 permutes the four-glyph space (82**4).
    return (13 * index + seed) % 82 ** 4


def to_glyphs(value):
    digits = []
    for _ in range(4):
        value, remainder = divmod(value, 82)
        digits.append(remainder)
    return digits[::-1]


def whole_unit(seed, texts, recipes, table, work, control):
    units = [text[r["boundary"]:r["boundary"] + 4] for text, r in zip(texts, recipes)]
    for count in RUNGS:
        training = units[6:6 + count]
        table[count]["training_distinct_units"] += len(set(training))
        observed_values = {whole_block_key(word, seed) for word in training}
        assert len(observed_values) == len(set(training))
        declared_availability = [any(word == found for found in training) for word in units[:6]]
        observed_availability = [whole_block_key(word, seed) in observed_values for word in units[:6]]
        assert declared_availability == observed_availability
        hits = sum(declared_availability)
        table[count].update({"available_windows": hits, "qualifying": hits >= 4})
        work["whole_unit_availability_checks"] += 6
        if not control and hits < 6:
            absent = units[declared_availability.index(False)]
            first = whole_block_key(absent, seed)
            second = next(value for value in range(82 ** 4) if value != first and value not in observed_values)
            assert {first, second}.isdisjoint(observed_values)
            # Composing with an output-space transposition preserves a full injective chart.
            control.update({
                "seed": seed, "training_count": count, "missing_unit": absent,
                "two_legal_glyph_outputs": [to_glyphs(first), to_glyphs(second)],
                "observed_unit_images_unchanged_under_swap": len(observed_values),
            })


def run():
    started = perf_counter()
    source = screen.verse()
    work = Counter()
    matrix = {
        model: {count: {law: {candidate: Counter() for candidate in screen.LAWS} for law in screen.LAWS} for count in RUNGS}
        for model in SHARING
    }
    misspecified = {count: Counter() for count in RUNGS}
    whole_results = {count: Counter() for count in RUNGS}
    whole_control = {}
    for seed in SEEDS:
        base, recipes = screen.draw(source, seed, 102)
        rng = random.Random(seed ^ 0x24B04)
        others = [dict(zip(screen.LETTERS, rng.sample(range(screen.MARKER), 26))) for _ in range(4)]
        maps = [base[0], others[0], base[1], *others[1:]]
        texts = [source[row["start"]:row["start"] + 40] for row in recipes]
        whole_unit(seed, texts, recipes, whole_results, work, whole_control)
        for model, shape in SHARING.items():
            for planted, duration in screen.LAWS.items():
                train, withheld, answers = build_records(texts, recipes, maps, duration, shape, work)
                for count in RUNGS:
                    for target, predicted_duration in screen.LAWS.items():
                        totals = matrix[model][count][planted][target]
                        grade(train[:count], withheld, answers, predicted_duration, shape, totals, work)
                    if model == "all_slots" and planted == "four":
                        grade(train[:count], withheld, answers, 4, SHARING["pooled"], misspecified[count], work)

    four_fits = {
        model: {count: {law: m["four"]["qualifying"] for law, m in arms.items()} for count, arms in rungs.items()}
        for model, rungs in matrix.items()
    }
    qualifiers = {
        model: [count for count, rates in rungs.items() if rates["four"] >= 96 and rates["one"] <= 16 and rates["persistent"] <= 16]
        for model, rungs in four_fits.items()
    }
    assert whole_control
    screen.write(screen.RESULTS / "unit_models.json", {
        "qualifying_four_by_sharing": four_fits, "target_rungs": qualifiers, "matrix": matrix,
        "whole_unit": whole_results, "whole_unit_legal_completion_witness": whole_control,
        "pooled_fitter_on_all_slot_plants": misspecified, "work_replayed": work,
        "seeds": [SEEDS.start, SEEDS.stop - 1], "training_rungs": RUNGS,
        "runtime_seconds": round(perf_counter() - started, 6), "recipe": "python3 -B scripts/work/W082/unit_models.py",
    })
    print({"four_fit_qualifying": four_fits, "target_rungs": qualifiers, "whole_unit": whole_results, "audited": dict(work)})


if __name__ == "__main__":
    run()
