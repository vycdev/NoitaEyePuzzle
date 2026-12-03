"""Apply sealed training charts to ciphertext without opening answer profiles."""

import argparse
from collections import Counter
from time import perf_counter

import common as c


def profile(bodies, phase, chart):
    return [[(start, *(counts[k] for k in range(3)))
             for start in range(phase, len(body) - 2, 3)
             for counts in [Counter(chart[label] for label in body[start:start + 3])]]
            for body in bodies]


def witness_rows(selection):
    return [(row["phase"], chart) for row in selection["phases"] for chart in row["legal"]]


def agreement(witnesses, bodies):
    """Intersect complete-triplet start cells across all certified witnesses."""
    if not witnesses:
        return [[] for _ in bodies]
    agreed = [set(rows) for rows in witnesses[0]]
    for witness in witnesses[1:]:
        for current, rows in zip(agreed, witness):
            current.intersection_update(rows)
    return [sorted(rows) for rows in agreed]


def predict(cohort):
    began, wall = c.utc(), perf_counter()
    seal = c.load(c.receipt(cohort, "selection_seal"))
    selector = c.receipt(cohort, "selection")
    c.verify(selector, seal["selection"])
    training_selections = c.load(selector)["packets"]
    holdout = c.datafile(cohort, "holdout")
    c.verify(holdout, c.load(c.receipt(cohort, "inputs"))["files"]["holdout"])
    blinded = c.load(holdout)
    predictions = {}
    for packet, selection in training_selections.items():
        if selection["status"] == "unknown":
            predictions[packet] = {"status": "unknown"}
            continue
        witnesses = witness_rows(selection)
        best = selection["selected"]
        predictions[packet] = {}
        for arm, bodies in blinded[packet].items():
            forecasts = [profile(bodies, phase, tuple(map(int, chart))) for phase, chart in witnesses]
            predictions[packet][arm] = {
                "selected_profiles": profile(bodies, best["phase"], tuple(map(int, best["chart"]))) if best else None,
                "agreement_profiles": agreement(forecasts, bodies),
            }
    prediction_path = c.receipt(cohort, "predictions")
    c.save(prediction_path, {
        "began_utc": began, "sealed_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "selection": c.record(selector), "holdout": c.record(holdout), "packets": predictions,
    })
    c.save(c.receipt(cohort, "prediction_seal"), {"predictions": c.record(prediction_path), "utc": c.utc()})
    print(f"Sealed predictions for {len(predictions)} packets before answer access", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", choices=("main",))
    predict(parser.parse_args().cohort)
