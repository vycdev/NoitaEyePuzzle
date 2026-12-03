"""Measure prediction coverage at fixed nested counts of training examples."""

from collections import Counter
from time import perf_counter

import replay
import screen


SEEDS = range(821001, 821129)
RUNGS = (6, 8, 12, 16, 24)


def letter_support(records, duration):
    observed = [set(), set()]
    for row in records:
        lo, hi = replay.lengths(row, duration)
        text = row["plain"]
        observed[0].update(text[:lo] + text[hi:])
        observed[1].update(text[lo:hi])
    observed[0].discard("?")
    return observed


def prepare(source, recipes, charts, duration):
    train, withheld, answers = [], [], []
    for index, recipe in enumerate(recipes):
        start, boundary, interior = (recipe[k] for k in ("start", "boundary", "interior"))
        text = source[start:start + screen.WIDTH]
        full = screen.encode(text, charts, boundary, interior, duration)
        assert replay.replay_cipher(text, charts, interior, boundary, duration) == full
        if index < 6:
            answers.append(full)
            withheld.append(screen.expose(text, recipe, full, train=False))
        else:
            train.append(screen.expose(text, recipe, full, train=True))
    return train, withheld, answers


def compare(name, planted, train, withheld, answers, metrics, offset_missing, work):
    duration = screen.LAWS[name]
    charts = screen.fit(train, duration)
    reference = replay.relation_fit(train, duration)
    assert charts == reference
    predictions = [screen.predict(record, charts, duration) for record in withheld]
    assert predictions == [replay.replay_prediction(row, duration, reference) for row in withheld]
    work.update({"fit_pairs": 1, "prediction_cells": len(withheld) * screen.WIDTH})
    oracle = letter_support(train, duration) if name == planted else None
    grades = []
    for row, observed, pred in zip(withheld, answers, predictions):
        grades.append(screen.grade_preds({"plain": row["plain"], "printed": observed}, pred))
        if oracle is None:
            continue
        lo, hi = replay.lengths(row, duration)
        assert [p is not None for p in pred] == [
            letter in oracle[lo <= x < hi] for x, letter in enumerate(row["plain"])
        ]
        assert all(glyph is None or glyph == observed[x + (x >= lo)] for x, glyph in enumerate(pred))
        offset_missing.update(index + 1 for index, value in enumerate(pred[lo:lo + 5]) if value is None)
        work["true_law_letter_support_cells"] += screen.WIDTH
    grade = screen.tally(grades, charts is not None)
    assert grade == replay.window_grading(withheld, predictions, answers, reference)
    metrics.update({"consistent": grade["fit"], "qualifying": grade["hits"] >= 4, "hits": grade["hits"]})
    metrics.update(grade["boundary_outcomes"])
    return grade["hits"]


def run():
    started = perf_counter()
    source = screen.verse()
    names = tuple(screen.LAWS)
    matrix = {
        count: {planted: {name: Counter() for name in names} for planted in names}
        for count in RUNGS
    }
    missing = {count: {law: Counter() for law in names} for count in RUNGS}
    seed_hits = {}
    work = Counter()
    for seed in SEEDS:
        charts, recipes = screen.draw(source, seed, 30)
        seed_hits[seed] = {}
        for planted, duration in screen.LAWS.items():
            train, withheld, answers = prepare(source, recipes, charts, duration)
            seed_hits[seed][planted] = []
            hits_by_model = {name: [] for name in names}
            for count in RUNGS:
                for name in names:
                    hits = compare(
                        name, planted, train[:count], withheld, answers, matrix[count][planted][name],
                        missing[count][planted], work,
                    )
                    hits_by_model[name].append(hits)
            seed_hits[seed][planted] = hits_by_model["four"]
            correct_hits = hits_by_model[planted]
            assert correct_hits == sorted(correct_hits)

    qualifying = {
        count: {law: matrix[count][law]["four"]["qualifying"] for law in names} for count in RUNGS
    }
    qualified = [count for count, m in qualifying.items() if m["four"] >= 96 and m["one"] <= 16 and m["persistent"] <= 16]
    receipt = {
        "qualifying_four_by_rung": qualifying, "target_rungs": qualified, "matrix": matrix,
        "true_law_boundary_missing_by_offset": missing, "four_fit_hits_by_seed_arm_rung": seed_hits,
        "seeds": [SEEDS.start, SEEDS.stop - 1], "training_rungs": RUNGS, "work_replayed": work,
        "runtime_seconds": round(perf_counter() - started, 6),
        "recipe": "python3 -B scripts/work/W082/coverage.py",
    }
    screen.write(screen.RESULTS / "coverage.json", receipt)
    print({"qualifying_four": qualifying, "target_rungs": qualified, "replayed": dict(work)})


if __name__ == "__main__":
    run()
