"""Extend the same unrestricted-slope packets by eight training observations."""

import json
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import signal
from time import perf_counter
from types import SimpleNamespace

from affine_join import GENERATED_DIR, RESULT_DIR, dump
from exact_replay import P, Trace, explicit_replay, key_id
from free_slopes import PACKET_SECONDS, TOTAL_TRIPLES, audit_position, fast_common
from slope_ladder import common_keys, fixed_offsets, offset_forms
from window_ladder import assert_same_keys, direct_keys, known_key


INPUT = RESULT_DIR / "free_slopes.json"
CUT = 24


def build_traces(case):
    left, right = case["windows"]
    first = Trace(tuple(left["actions"]), tuple(left["path"][:CUT + 1]))
    second = Trace(tuple(right["actions"]), tuple(right["path"][:CUT + 1]))
    drift = case["drift"]
    if drift is None:
        return (first, second), None
    names = case["chart"]
    state = names.index(right["path"][0])
    moved = [names[state]]
    for action in second.training:
        state = (case["slopes"][action] * state + drift["offsets"][action]) % P
        moved.append(names[state])
    assert moved[:len(drift["training"])] == drift["training"]
    return (first, second), (first, Trace(second.actions, tuple(moved)))


def extend(case, traces, name, require_truth):
    started = perf_counter()
    left, right = traces
    forms, n_free = offset_forms(fixed_offsets(left), left.training + right.training)
    names = left.support
    anchor = next(index for index, glyph in enumerate(right.glyphs) if glyph in names)
    plant = SimpleNamespace(chart=case["chart"], offsets=case["offsets"], slopes=case["slopes"])
    truth = key_id(known_key(plant, traces)) if require_truth else None
    prefix = f"W108/free-audit/{case['edition']}/{case['case']}/{name}"
    rows = [[set() for _ in range(8)] for _ in traces]
    matches = [0] * 4
    checked = audited = old_audits = charts = 0
    found = False
    for slopes in permutations(range(1, P), 3):
        if checked % 256 == 0 and perf_counter() - started >= PACKET_SECONDS:
            break
        checked += 1
        witnesses = fast_common(traces, slopes, forms, n_free, anchor)
        sampled = audit_position(prefix, slopes)
        if sampled and old_audits < 32:
            assert_same_keys(witnesses, common_keys(traces, slopes, (forms, n_free), anchor))
            old_audits += 1
        if witnesses or sampled:
            assert_same_keys(witnesses, direct_keys(traces, slopes))
            audited += 1
        if not witnesses:
            continue
        equality = sum(a == b for a, b in zip(slopes, plant.slopes))
        matches[equality] += 1
        charts += len(witnesses)
        if equality == 3 and require_truth:
            found = truth in {key_id(key) for key in witnesses}
        for key in witnesses:
            for trace, options in zip(traces, rows):
                projected = explicit_replay(key, trace, slopes)
                if require_truth:
                    for choices, value in zip(options, projected):
                        choices.add(value)
    complete = checked == TOTAL_TRIPLES
    if complete and require_truth:
        assert found
    forecasts = [[min(choices) if len(choices) == 1 and None not in choices else None
                  for choices in options] for options in rows] if complete and require_truth else None
    return {"complete": complete, "checked": checked, "audit_vectors": audited, "projection_audits": old_audits,
            "vectors_by_matching_slopes": matches, "joined_charts": charts, "truth_found": found,
            "predictions": forecasts, "runtime_seconds": perf_counter() - started}


def grade(record, case):
    for name in ("positive", "drift"):
        previous, current = case[name], record[name]
        if previous is not None and current is not None and previous["complete"] and current["complete"]:
            if len({action for window in case["windows"] for action in window["actions"][:16]}) == 3:
                assert current["joined_charts"] <= previous["joined_charts"]
            assert all(y <= x for x, y in zip(previous["vectors_by_matching_slopes"], current["vectors_by_matching_slopes"]))
    if record["positive"]["complete"]:
        actual = [window["path"][-8:] for window in case["windows"]]
        predictions = record["positive"]["predictions"]
        rows = [(value, goal) for pred, truth in zip(predictions, actual) for value, goal in zip(pred, truth)]
        record["correct"] = sum(y == goal for y, goal in rows)
        record["errors"] = sum(y is not None and y != goal for y, goal in rows)
        if case["positive"]["complete"]:
            assert all(older is None or older == newer for old, new in zip(case["positive"]["predictions"], predictions)
                       for older, newer in zip(old, new))
    record["earlier"] = {name: case[name] for name in ("positive", "drift")}


def main():
    signal.alarm(1000)
    started = perf_counter()
    raw = INPUT.read_bytes()
    original = json.loads(raw)["cases"]
    selected = []
    for case in original:
        positive, drift = build_traces(case)
        real = extend(case, positive, "positive-24", True)
        print(case["edition"], case["case"], "positive-24", real["checked"], real["joined_charts"], flush=True)
        counter = extend(case, drift, "drift-24", False) if drift is not None else None
        if counter is not None:
            print(case["edition"], case["case"], "drift-24", counter["checked"], counter["joined_charts"], flush=True)
        selected.append({"edition": case["edition"], "case": case["case"], "positive": real, "drift": counter})
    sealed = GENERATED_DIR / "free_slope_24_predictions.json"
    dump(sealed, selected)
    for row, case in zip(selected, original):
        grade(row, case)
    positives = [row for row in selected if row["positive"]["complete"]]
    drifts = [row["drift"] for row in selected if row["drift"] is not None and row["drift"]["complete"]]
    hits = sum(row["correct"] >= 4 and row["errors"] == 0 for row in positives)
    errors = sum(row["errors"] for row in positives)
    rejected = sum(drift["joined_charts"] == 0 for drift in drifts)
    complete = len(positives) == len(drifts) == 4
    verdict = "UNCLEAR" if not complete else "QUALIFIED" if hits >= 3 and rejected >= 3 and errors == 0 else "MISSED"
    summary = {"complete_positive": len(positives), "complete_drift": len(drifts), "forecast_passes": hits,
               "errors": errors, "drift_rejected": rejected, "verdict": verdict}
    receipt = {"script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
               "input_sha256": sha256(raw).hexdigest(),
               "prediction_sha256": sha256(sealed.read_bytes()).hexdigest(),
               "runtime_seconds": perf_counter() - started, "summary": summary, "cases": selected}
    dump(RESULT_DIR / "free_slopes_more_training.json", receipt)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
