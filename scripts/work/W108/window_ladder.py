"""W108 follow-up: fresh shorter disclosures and locally legal offset drift."""

import json
from hashlib import sha256
import random
import signal
from pathlib import Path
from time import perf_counter

from affine_join import (
    BOOKS, GENERATED_DIR, LENGTH, MOVES, PROPOSAL_CAP, RESULT_DIR, Plant,
    dump, encode_source, model_vectors, read_book, rref, seed, start_pool, without_overlaps,
)
from exact_replay import (
    P, Key, Trace, alias, exact_common, exact_local, explicit_replay, key_id, perm_join,
    rigorous_consensus,
)


CUTS = (12, 16, 20, 24)
PRIMARY = 16
BASELINE = RESULT_DIR / "baseline.json"


def traces_for(windows, cut):
    return tuple(Trace(window.moves, window.path[:cut + 1]) for window in windows)


def draw_fresh(edition, index, runes, pool):
    seeds = {label: seed("ladder", edition, index, label) for label in ("source", "chart", "moves", "reset", "drift")}
    source, chart_rng, move_rng, reset = (random.Random(seeds[k]) for k in ("source", "chart", "moves", "reset"))
    for proposal in range(1, PROPOSAL_CAP + 1):
        first = source.choice(pool)
        second = source.choice(without_overlaps(pool, *first))
        chart = list(range(P))
        chart_rng.shuffle(chart)
        slopes = tuple(move_rng.sample(range(1, P), len(MOVES)))
        offsets = tuple(move_rng.randrange(P) for _ in MOVES)
        windows = tuple(encode_source(runes, pos, reset.randrange(P), chart, slopes, offsets)
                        for pos in (first, second))
        if (len(set(windows[0].path[:13]) & set(windows[1].path[:13])) >= 2
                and len(set(windows[0].path[:17]) & set(windows[1].path[:17])) >= 3):
            return Plant(edition, index, proposal, seeds, tuple(chart), slopes, offsets, windows)
    return None


def draw_drift(runes, plant):
    left, right = plant.windows
    traces = traces_for(plant.windows, PRIMARY)
    overlap = set(traces[0].training) & set(traces[1].training)
    if not overlap:
        return None
    changed = min(overlap)
    shifts = list(range(1, P))
    random.Random(plant.seeds["drift"]).shuffle(shifts)
    for attempt, delta in enumerate(shifts[:PROPOSAL_CAP], 1):
        offsets = list(plant.offsets)
        offsets[changed] = (offsets[changed] + delta) % P
        drift = encode_source(runes, (right.rune, right.start), plant.chart.index(right.path[0]),
                              plant.chart, plant.slopes, offsets)
        if len(set(left.path[:PRIMARY + 1]) & set(drift.path[:PRIMARY + 1])) >= 3:
            return drift, offsets, changed, delta, attempt
    return None


def direct_keys(traces, slopes):
    """Solve both traces as one glyph system, independently of exact_common."""
    labels = list(dict.fromkeys(glyph for trace in traces for glyph in trace.glyphs))
    moves = sorted({move for trace in traces for move in trace.training})
    glyph_col = {label: i for i, label in enumerate(labels)}
    offset_col = {move: len(labels) + i for i, move in enumerate(moves)}
    width = len(labels) + len(moves)
    rows = []
    for trace in traces:
        for action, source, target in zip(trace.training, trace.glyphs, trace.glyphs[1:]):
            row = [0] * (width + 1)
            row[glyph_col[target]] = 1
            row[glyph_col[source]] = (row[glyph_col[source]] - slopes[action]) % P
            row[offset_col[action]] = P - 1
            rows.append(row)
    for column in range(2):
        row = [0] * (width + 1)
        row[column], row[-1] = 1, column
        rows.append(row)
    reduced = rref(rows, width)
    if reduced is None:
        return []
    point, basis = reduced
    assert len(basis) <= 2, (traces, slopes, len(basis))
    keys = []
    for _, vector in model_vectors(point, basis):
        chart = dict(zip(labels, vector[:len(labels)]))
        if len(set(chart.values())) != len(chart):
            continue
        keys.append(Key(chart, dict(zip(moves, vector[len(labels):]))))
    return keys


def assert_same_keys(keys, other):
    assert len(keys) == len(other)
    assert {key_id(key) for key in keys} == {key_id(key) for key in other}


def fit(traces, slopes, audit_locals=False):
    local, local_examined = zip(*(exact_local(trace, slopes) for trace in traces))
    common, joint_examined = exact_common(local[0], traces[1], slopes)
    assert_same_keys(common, direct_keys(traces, slopes))
    if audit_locals:
        for trace, keys in zip(traces, local):
            assert_same_keys(keys, direct_keys((trace,), slopes))
    return local, common, [*local_examined, joint_examined]


def forecast(keys, trace, slopes):
    return rigorous_consensus(keys, trace, slopes)[-8:]


def known_key(plant, traces):
    slotted = dict(zip(plant.chart, range(P)))
    anchors = tuple(dict.fromkeys(traces[0].glyphs))[:2]
    zero, one = (slotted[g] for g in anchors)
    scale = pow((one - zero) % P, -1, P)
    shift = -scale * zero
    observed = set().union(*(trace.support for trace in traces))
    moves = {m for trace in traces for m in trace.training}
    return Key({g: (slotted[g] * scale + shift) % P for g in observed},
               {m: (scale * plant.offsets[m] + (1 - plant.slopes[m]) * shift) % P for m in moves})


def positive_profile(plant, cut):
    traces = traces_for(plant.windows, cut)
    slopes = plant.slopes
    local, common, examined = fit(traces, slopes, cut == PRIMARY)
    assert key_id(known_key(plant, traces)) in {key_id(key) for key in common}
    joint = [forecast(common, trace, slopes) for trace in traces]
    separate = [forecast(keys, trace, slopes) for keys, trace in zip(local, traces)]
    assert all(own is None or own == union for left, right in zip(separate, joint) for own, union in zip(left, right))
    named_oracle = known_key(plant, traces)
    ordinary = [explicit_replay(named_oracle, trace, slopes)[-8:] for trace in traces]
    assert all(y is None or y == goal for predicted, truth in zip(joint, ordinary)
               for y, goal in zip(predicted, truth))
    return {
        "cut": cut, "support": [len(trace.support) for trace in traces],
        "shared": len(traces[0].support & traces[1].support),
        "locals": list(map(len, local)), "joint": len(common), "examined": examined,
        "wrong_total": len(local[0]) * len(local[1]) - 1,
        "wrong_pruned": len(local[0]) * len(local[1]) - len(common),
        "joint_predictions": joint, "separate_predictions": separate, "named_oracle": ordinary,
    }


def control_result(traces, slopes):
    local, common, examined = fit(traces, slopes, audit_locals=True)
    assert all(local)
    return {"shared": len(traces[0].support & traces[1].support),
            "locals": list(map(len, local)), "joint": len(common), "examined": examined}


def controls(plant, runes):
    left, right = traces_for(plant.windows, PRIMARY)
    chronological_shared = [g for g in dict.fromkeys(left.glyphs) if g in right.support]
    victim = chronological_shared[-1]
    name = min(set(range(P)) - (left.support | right.support))
    renamed = alias(right, victim, name)
    alias_result = {**control_result((left, renamed), plant.slopes), "alias": [victim, name]}
    drift = draw_drift(runes, plant)
    if drift is None:
        return alias_result, None
    drift_window, offsets, changed, delta, attempt = drift
    drift_trace = traces_for((drift_window,), PRIMARY)[0]
    drift_plant = Plant(plant.edition, plant.case, plant.proposals, plant.seeds,
                        plant.chart, plant.slopes, offsets, (drift_window,))
    planted_left = known_key(plant, (left,))
    planted_right = known_key(drift_plant, (drift_trace,))
    status, _ = perm_join(planted_left, planted_right, (left, drift_trace), plant.slopes)
    assert status == "offset"
    result = control_result((left, drift_trace), plant.slopes)
    return alias_result, {
        **result, "rejection_stage": status, "move": changed, "delta": delta, "attempt": attempt,
        "drift_training_glyphs": drift_trace.glyphs,
    }


def grade(plant, profiles):
    truth = [w.path[-8:] for w in plant.windows]
    full = Key(dict(zip(plant.chart, range(P))), dict(enumerate(plant.offsets)))
    for trace, window in zip(traces_for(plant.windows, PRIMARY), plant.windows):
        assert explicit_replay(full, trace, plant.slopes) == window.path[PRIMARY + 1:]
    for row in profiles:
        for field in ("joint_predictions", "separate_predictions", "named_oracle"):
            pairs = [(value, target) for guess, actual in zip(row[field], truth)
                     for value, target in zip(guess, actual)]
            row[field.removesuffix("_predictions") + "_correct"] = sum(y == goal for y, goal in pairs)
            row[field.removesuffix("_predictions") + "_errors"] = sum(
                y is not None and y != goal for y, goal in pairs
            )
        traces = traces_for(plant.windows, row["cut"])
        row["cross_named"] = sum(
            name in traces[1 - i].support and name not in traces[i].support
            for i, predictions in enumerate(row["joint_predictions"]) for name in predictions
        )
    return truth


def cut_summary(records, index):
    profiles = [record["cuts"][index] for record in records]
    return {
        "cut": CUTS[index],
        "cases": len(profiles),
        "cases_with_wrong_pair": sum(row["wrong_total"] > 0 for row in profiles),
        "wrong_pruned": sum(row["wrong_pruned"] for row in profiles),
        "wrong_total": sum(row["wrong_total"] for row in profiles),
        "unique_joins": sum(row["joint"] == 1 for row in profiles),
        "four_correct": sum(row["joint_correct"] >= 4 and row["joint_errors"] == 0 for row in profiles),
        "joint_correct": sum(row["joint_correct"] for row in profiles),
        "joint_errors": sum(row["joint_errors"] for row in profiles),
        "separate_correct": sum(row["separate_correct"] for row in profiles),
        "named_oracle_correct": sum(row["named_oracle_correct"] for row in profiles),
        "cross_named": sum(row["cross_named"] for row in profiles),
        "full_oracle_correct": 16 * len(profiles),
    }


def summarize(records, missing):
    profiles = [cut_summary(records, i) for i in range(len(CUTS))]
    primary = profiles[CUTS.index(PRIMARY)]
    rejected_alias = sum(record["alias"]["joint"] == 0 for record in records)
    rejected_drift = sum(record["drift"] is not None and record["drift"]["joint"] == 0 for record in records)
    if missing or any(record["drift"] is None for record in records) or primary["cases_with_wrong_pair"] < 12:
        verdict = "UNCLEAR"
    elif (primary["wrong_pruned"] * 4 >= 3 * primary["wrong_total"] and primary["four_correct"] >= 12
          and primary["joint_errors"] == 0 and min(rejected_alias, rejected_drift) >= 12):
        verdict = "QUALIFIED"
    else:
        verdict = "MISSED"
    return {"cuts": profiles, "undrawn": missing, "alias_rejected": rejected_alias,
            "drift_rejected": rejected_drift, "verdict": verdict}


def main():
    signal.alarm(600)
    began = perf_counter()
    baseline = json.loads(BASELINE.read_text())
    staged = []
    missing = []
    for edition in BOOKS:
        runes = read_book(edition)
        pool = start_pool(runes)
        for case in baseline["cases"]:
            if case["edition"] == edition:
                for prior in case["plant"]["windows"]:
                    pool = without_overlaps(pool, prior["rune"], prior["start"])
        for case in range(8):
            plant = draw_fresh(edition, case, runes, pool)
            if plant is None:
                missing.append((edition, case))
                continue
            for window in plant.windows:
                pool = without_overlaps(pool, window.rune, window.start)
            staged.append((plant, runes))
    selected = []
    for plant, runes in staged:
        cuts = [positive_profile(plant, cut) for cut in CUTS]
        alias_result, drift_result = controls(plant, runes)
        selected.append({"edition": plant.edition, "case": plant.case, "cuts": cuts,
                         "alias": alias_result, "drift": drift_result})
    sealed = GENERATED_DIR / "ladder_predictions.json"
    dump(sealed, selected)
    for (plant, _), record in zip(staged, selected):
        record["final_glyphs"] = grade(plant, record["cuts"])
        record["proposals"], record["seeds"] = plant.proposals, plant.seeds
        record["chart"], record["slopes"], record["offsets"] = plant.chart, plant.slopes, plant.offsets
        record["windows"] = [{"rune": window.rune, "start": window.start, "line": window.line,
                              "moves": window.moves, "path": window.path} for window in plant.windows]
    summary = summarize(selected, missing)
    receipt = {"script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
               "baseline_sha256": sha256(BASELINE.read_bytes()).hexdigest(),
               "prediction_sha256": sha256(sealed.read_bytes()).hexdigest(),
               "runtime_seconds": perf_counter() - began, "summary": summary, "cases": selected}
    dump(RESULT_DIR / "window_ladder.json", receipt)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
