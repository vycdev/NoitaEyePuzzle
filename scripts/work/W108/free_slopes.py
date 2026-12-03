"""Exhaust the unrestricted distinct-slope menu on two supervised windows."""

import json
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import signal
from time import perf_counter

from affine_join import BOOKS, GENERATED_DIR, RESULT_DIR, dump, read_book, start_pool, without_overlaps
from exact_replay import P, Key, explicit_replay, key_id
from single_bridge import prior_stages, remove_prior
from slope_ladder import INV, common_keys, evaluate, fixed_offsets, injective_charts, offset_forms, plus_scaled, replay_forms
from window_ladder import PRIMARY, assert_same_keys, direct_keys, draw_drift, draw_fresh, known_key, traces_for
from wrong_crib import PAST


PRIOR = (*PAST, RESULT_DIR / "wrong_crib.json")
CASE_IDS = range(18, 20)
PACKET_SECONDS = 120
TOTAL_TRIPLES = (P - 1) * (P - 2) * (P - 3)


def fast_common(traces, slopes, forms, n_free, anchor):
    left, right = traces
    chart, constraints = replay_forms(left, slopes, forms, (0, 0, 0))
    if len(set(chart.values())) != len(chart):
        return []
    start = chart[right.glyphs[anchor]]
    for move in reversed(right.actions[:anchor]):
        difference = plus_scaled(start, -1, forms[move])
        start = plus_scaled((0, 0, 0), INV[slopes[move]], difference)
    merged, rows = replay_forms(right, slopes, forms, start, chart, constraints)
    if len(set(merged.values())) != len(merged):
        return []
    return [Key(coords, {move: evaluate(form, point) for move, form in forms.items()})
            for point, coords in injective_charts(merged, rows, n_free)]


def audit_position(prefix, slopes):
    return sha256(f"{prefix}/{slopes[0]}/{slopes[1]}/{slopes[2]}".encode("ascii")).digest()[0] < 2


def solve(plant, traces, arm):
    started = perf_counter()
    left, right = traces
    forms, n_free = offset_forms(fixed_offsets(left), left.training + right.training)
    left_names = left.support
    anchor = next(index for index, glyph in enumerate(right.glyphs) if glyph in left_names)
    prefix = f"W108/free-audit/{plant.edition}/{plant.case}/{arm}"
    surviving_by_matches = [0] * 4
    checked = audited = chronological_audits = total_charts = 0
    example_other = None
    true_id = key_id(known_key(plant, traces)) if arm == "positive" else None
    true_chart_seen = False
    prediction_options = [[set() for _ in range(8)] for _ in range(2)]
    for slopes in permutations(range(1, P), 3):
        if checked % 256 == 0 and perf_counter() - started >= PACKET_SECONDS:
            break
        checked += 1
        models = fast_common(traces, slopes, forms, n_free, anchor)
        sampled = audit_position(prefix, slopes)
        if sampled and chronological_audits < 32:
            assert_same_keys(models, common_keys(traces, slopes, (forms, n_free), anchor))
            chronological_audits += 1
        if models or sampled:
            assert_same_keys(models, direct_keys(traces, slopes))
            audited += 1
        if not models:
            continue
        match = sum(a == b for a, b in zip(slopes, plant.slopes))
        surviving_by_matches[match] += 1
        total_charts += len(models)
        if match == 3 and true_id is not None:
            true_chart_seen = true_id in {key_id(key) for key in models}
        if not match and example_other is None:
            example_other = {"slopes": slopes, "chart": models[0].coords, "offsets": models[0].offsets}
        for key in models:
            for trace, options in zip(traces, prediction_options):
                projected = explicit_replay(key, trace, slopes)[-8:]
                if arm == "positive":
                    for choices, name in zip(options, projected):
                        choices.add(name)
    complete = checked == TOTAL_TRIPLES
    if complete and arm == "positive":
        assert true_chart_seen
    predictions = [[min(choices) if len(choices) == 1 and None not in choices else None
                    for choices in options] for options in prediction_options] if complete else None
    return {
        "complete": complete, "checked": checked, "audit_vectors": audited, "projection_audits": chronological_audits,
        "vectors_by_matching_slopes": surviving_by_matches, "joined_charts": total_charts,
        "true_chart_seen": true_chart_seen, "example_zero_matches": example_other, "predictions": predictions,
        "runtime_seconds": perf_counter() - started,
    }


def grade(record, plant):
    truth = [w.path[-8:] for w in plant.windows]
    original = Key(dict(zip(plant.chart, range(P))), dict(enumerate(plant.offsets)))
    for trace, window in zip(traces_for(plant.windows, PRIMARY), plant.windows):
        assert explicit_replay(original, trace, plant.slopes) == window.path[PRIMARY + 1:]
    forecasts = record["positive"]["predictions"]
    if forecasts is not None:
        pairs = [(value, goal) for pred, actual in zip(forecasts, truth) for value, goal in zip(pred, actual)]
        record["correct"] = sum(y == goal for y, goal in pairs)
        record["errors"] = sum(y is not None and y != goal for y, goal in pairs)
    record["truth"] = truth
    record["proposals"], record["seeds"] = plant.proposals, plant.seeds
    record["chart"], record["offsets"], record["slopes"] = plant.chart, plant.offsets, plant.slopes
    record["windows"] = [{"rune": w.rune, "start": w.start, "line": w.line,
                          "actions": w.moves, "path": w.path} for w in plant.windows]


def summarize(records, missing):
    full_positive = [r for r in records if r["positive"]["complete"]]
    full_negative = [r for r in records if r["drift"] is not None and r["drift"]["complete"]]
    qualified_forecasts = sum(r["correct"] >= 4 and r["errors"] == 0 for r in full_positive)
    total_errors = sum(r["errors"] for r in full_positive)
    rejected = sum(not r["drift"]["joined_charts"] for r in full_negative)
    if missing or len(full_positive) != 4 or len(full_negative) != 4:
        verdict = "UNCLEAR"
    elif qualified_forecasts >= 3 and total_errors == 0 and rejected >= 3:
        verdict = "QUALIFIED"
    else:
        verdict = "MISSED"
    return {
        "missing_draws": missing, "complete_positive": len(full_positive), "complete_drift": len(full_negative),
        "forecast_passes": qualified_forecasts, "errors": total_errors, "drift_rejected": rejected, "verdict": verdict,
    }


def main():
    signal.alarm(1000)
    started = perf_counter()
    prior = [*prior_stages(), *(json.loads(path.read_text()) for path in PRIOR)]
    plants = []
    missing = []
    for edition in BOOKS:
        book = read_book(edition)
        pool = remove_prior(start_pool(book), prior, edition)
        for index in CASE_IDS:
            plant = draw_fresh(edition, index, book, pool)
            if plant is None:
                missing.append((edition, index))
                continue
            for window in plant.windows:
                pool = without_overlaps(pool, window.rune, window.start)
            plants.append((plant, book))
    records = []
    for plant, book in plants:
        positive = solve(plant, traces_for(plant.windows, PRIMARY), "positive")
        print(plant.edition, plant.case, "positive", positive["checked"], positive["joined_charts"], flush=True)
        drift_data = draw_drift(book, plant)
        drift = None
        if drift_data is not None:
            drift_window, offsets, action, delta, attempt = drift_data
            drift_traces = traces_for((plant.windows[0], drift_window), PRIMARY)
            drift = solve(plant, drift_traces, "drift")
            drift.update({"action": action, "delta": delta, "attempt": attempt, "offsets": offsets,
                          "training": drift_traces[1].glyphs})
            print(plant.edition, plant.case, "drift", drift["checked"], drift["joined_charts"], flush=True)
        records.append({"edition": plant.edition, "case": plant.case, "positive": positive, "drift": drift})
    sealed = GENERATED_DIR / "free_slope_predictions.json"
    dump(sealed, records)
    for (plant, _), record in zip(plants, records):
        grade(record, plant)
    result = summarize(records, missing)
    receipt = {"script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
               "prediction_sha256": sha256(sealed.read_bytes()).hexdigest(),
               "runtime_seconds": perf_counter() - started, "summary": result, "cases": records}
    dump(RESULT_DIR / "free_slopes.json", receipt)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
