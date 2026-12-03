"""Exhaust single-action crib substitutions with fixed slopes and shared charts."""

import json
from hashlib import sha256
from pathlib import Path
import signal
from time import perf_counter

from affine_join import BOOKS, GENERATED_DIR, MOVES, RESULT_DIR, dump, read_book, start_pool, without_overlaps
from exact_replay import (
    P, Key, Trace, exact_common, exact_local, explicit_replay, extensions, key_id, walk,
)
from single_bridge import prior_stages, remove_prior
from window_ladder import PRIMARY, assert_same_keys, direct_keys, draw_fresh, forecast, known_key, traces_for


PAST = (RESULT_DIR / "single_bridge.json",)
CASE_IDS = range(12, 18)


def substitute(trace, index, move):
    return Trace((*trace.actions[:index], move, *trace.actions[index + 1:]), trace.glyphs)


def audit_local(trace, slopes):
    local, _ = exact_local(trace, slopes)
    assert_same_keys(local, direct_keys((trace,), slopes))
    return local


def review(plant):
    traces = traces_for(plant.windows, PRIMARY)
    slopes = plant.slopes
    locals_clean = [audit_local(trace, slopes) for trace in traces]
    clean, _ = exact_common(locals_clean[0], traces[1], slopes)
    assert_same_keys(clean, direct_keys(traces, slopes))
    assert key_id(known_key(plant, traces)) in {key_id(key) for key in clean}
    clean_forecast = [forecast(clean, trace, slopes) for trace in traces]
    trials = []
    witnesses = []
    for side in range(2):
        fixed_trace = traces[side]
        for index, old in enumerate(fixed_trace.training):
            for new in MOVES:
                if new == old:
                    continue
                altered = substitute(fixed_trace, index, new)
                paired = list(traces)
                paired[side] = altered
                local = audit_local(altered, slopes)
                left_local = local if side == 0 else locals_clean[0]
                common = []
                if local:
                    common, _ = exact_common(left_local, paired[1], slopes)
                elif side == 1:
                    # Preserve the zero-local certificate even if the unaltered left trace fits.
                    assert not exact_common(left_local, paired[1], slopes)[0]
                assert_same_keys(common, direct_keys(paired, slopes))
                forecasts = [forecast(common, trace, slopes) for trace in paired]
                trials.append({"side": side, "index": index, "old": old, "new": new,
                               "local": len(local), "joint": len(common), "predictions": forecasts})
                witnesses.append(common)
    assert len(trials) == 64
    result = {"edition": plant.edition, "case": plant.case, "proposals": plant.proposals,
              "clean_charts": len(clean), "clean_predictions": clean_forecast, "trials": trials}
    return result, witnesses


def assess(predictions, target):
    comparisons = [(y, goal) for row, truth in zip(predictions, target) for y, goal in zip(row, truth)]
    return {"correct": sum(y == goal for y, goal in comparisons),
            "errors": sum(y is not None and y != goal for y, goal in comparisons)}


def complete_extension(key, traces, slopes):
    for offsets in extensions(key.offsets, {move for trace in traces for move in trace.training}):
        current = key
        for trace in traces:
            current = walk(trace, slopes, offsets, key.coords[trace.glyphs[0]], current.coords)
            if current is None:
                break
        if current is not None:
            for trace in traces:
                explicit_replay(current, trace, slopes)
            return True
    return False


def grade(record, witnesses, plant):
    targets = [window.path[-8:] for window in plant.windows]
    record["truth"] = targets
    record["clean_grade"] = assess(record["clean_predictions"], targets)
    full_traces = tuple(Trace(window.moves, window.path) for window in plant.windows)
    full = Key(dict(zip(plant.chart, range(P))), dict(enumerate(plant.offsets)))
    assert all(not explicit_replay(full, trace, plant.slopes) for trace in full_traces)
    training_truth = known_key(plant, traces_for(plant.windows, PRIMARY))
    slopes = plant.slopes
    full_tables = {move: [(slopes[move] * x + plant.offsets[move]) % P for x in range(P)] for move in MOVES}
    for row, keys in zip(record["trials"], witnesses):
        side, index, old, new = (row[field] for field in ("side", "index", "old", "new"))
        start = full.coords[plant.windows[side].path[index]]
        equivalent = full_tables[old][start] == full_tables[new][start]
        row["planted_action_tie"] = equivalent
        row["grade"] = assess(row["predictions"], targets)
        if keys:
            exact = list(full_traces)
            exact[side] = substitute(full_traces[side], index, new)
            row["matches_true_chart"] = any(key.coords == training_truth.coords for key in keys)
            row["full_extension"] = any(complete_extension(key, exact, slopes) for key in keys)
            row["witness"] = {"coordinates": keys[0].coords, "offsets": keys[0].offsets}
        if equivalent:
            assert row["joint"] and row["full_extension"]
    record["seeds"], record["chart"], record["offsets"], record["slopes"] = (
        plant.seeds, plant.chart, plant.offsets, plant.slopes,
    )
    record["windows"] = [{"rune": w.rune, "start": w.start, "line": w.line,
                          "actions": w.moves, "path": w.path} for w in plant.windows]


def summarize(records, missing):
    trials = [row for record in records for row in record["trials"]]
    wrong = [row for row in trials if not row["planted_action_tie"] and row["local"]]
    summary = {
        "packets": len(records), "missing": missing, "trials": len(trials),
        "local_survivors": sum(bool(row["local"]) for row in trials),
        "joint_survivors": sum(bool(row["joint"]) for row in trials),
        "planted_action_ties": sum(row["planted_action_tie"] for row in trials),
        "locally_legal_wrong": len(wrong),
        "wrong_joint_survivors": sum(bool(row["joint"]) for row in wrong),
        "wrong_full_extensions": sum(row.get("full_extension", False) for row in wrong),
        "wrong_cases": sum(any(row["local"] and not row["planted_action_tie"] for row in record["trials"])
                           for record in records),
        "clean_forecast_cases": sum(record["clean_grade"]["correct"] >= 4
                                    and record["clean_grade"]["errors"] == 0 for record in records),
        "clean_forecast_correct": sum(record["clean_grade"]["correct"] for record in records),
        "clean_errors": sum(record["clean_grade"]["errors"] for record in records),
    }
    if missing:
        summary["verdict"] = "UNCLEAR"
    elif (summary["wrong_cases"] >= 9 and summary["wrong_joint_survivors"] * 4 <= summary["locally_legal_wrong"]
          and summary["clean_forecast_cases"] >= 9 and not summary["clean_errors"]):
        summary["verdict"] = "QUALIFIED"
    else:
        summary["verdict"] = "MISSED"
    return summary


def main():
    signal.alarm(900)
    started = perf_counter()
    prior = [*prior_stages(), *(json.loads(path.read_text()) for path in PAST)]
    plants = []
    missing = []
    for edition in BOOKS:
        runes = read_book(edition)
        pool = remove_prior(start_pool(runes), prior, edition)
        for index in CASE_IDS:
            plant = draw_fresh(edition, index, runes, pool)
            if plant is None:
                missing.append((edition, index))
                continue
            for window in plant.windows:
                pool = without_overlaps(pool, window.rune, window.start)
            plants.append(plant)
    staged = [review(plant) for plant in plants]
    sealed = GENERATED_DIR / "wrong_crib_predictions.json"
    dump(sealed, [record for record, _ in staged])
    for (record, witnesses), plant in zip(staged, plants):
        grade(record, witnesses, plant)
    selected = [record for record, _ in staged]
    summary = summarize(selected, missing)
    receipt = {"script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
               "prediction_sha256": sha256(sealed.read_bytes()).hexdigest(),
               "runtime_seconds": perf_counter() - started, "summary": summary, "cases": selected}
    dump(RESULT_DIR / "wrong_crib.json", receipt)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
