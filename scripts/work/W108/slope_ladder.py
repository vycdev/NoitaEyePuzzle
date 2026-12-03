"""Exact one- and two-supplied-slope menus on fresh W108 windows."""

import json
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import signal
from time import perf_counter
from types import SimpleNamespace

from affine_join import (
    BOOKS, GENERATED_DIR, MOVES, RESULT_DIR, dump, local_space, model_vectors,
    read_book, start_pool, without_overlaps,
)
from exact_replay import P, Key, explicit_replay, key_id
from window_ladder import BASELINE, PRIMARY, direct_keys, draw_drift, draw_fresh, forecast, traces_for


LADDER = RESULT_DIR / "window_ladder.json"
INV = [0] + [pow(x, -1, P) for x in range(1, P)]
FORECAST_LENGTH = 8
AUDIT_THRESHOLD = 8
CASE_IDS = range(8, 12)


def fixed_offsets(trace):
    fixed = {}
    for move, name in zip(trace.training, trace.glyphs[1:]):
        wanted = int(name != trace.glyphs[0])
        assert move not in fixed or fixed[move] == wanted
        fixed[move] = wanted
        if wanted:
            return fixed
    raise ValueError("the left gauge requires a departure from the reset glyph")


def offset_forms(fixed, moves):
    free = sorted(set(moves) - fixed.keys())
    assert len(free) <= 2
    forms = {move: (value, 0, 0) for move, value in fixed.items()}
    for index, move in enumerate(free):
        forms[move] = (0, int(index == 0), int(index == 1))
    return forms, len(free)


def plus_scaled(form, factor, other):
    a, b, c = form
    x, y, z = other
    return (a + factor * x) % P, (b + factor * y) % P, (c + factor * z) % P


def replay_forms(trace, slopes, forms, start, known=None, rows=()):
    coordinates = dict(known or {})
    equations = list(rows)
    state = start
    transitions = len(trace.glyphs) - 1
    for index, glyph in enumerate(trace.glyphs):
        if glyph in coordinates:
            equation = plus_scaled(state, -1, coordinates[glyph])
            if equation != (0, 0, 0):
                equations.append(equation)
        else:
            coordinates[glyph] = state
        if index < transitions:
            move = trace.actions[index]
            state = plus_scaled(forms[move], slopes[move], state)
    return coordinates, equations


def points(equations, n_free):
    """Solve c + a*u + b*v = 0 by one substitution and scalar consistency checks."""
    pivot = next(((c, a, b) for c, a, b in equations if a or b), None)
    if pivot is None:
        if not any(c for c, _, _ in equations):
            for u in range(P if n_free else 1):
                for v in range(P if n_free == 2 else 1):
                    yield u, v
        return
    c, a, b = pivot
    swap = a == 0
    if swap:
        a, b = b, a
    intercept, slope = -c * INV[a] % P, -b * INV[a] % P
    fixed_free = 0 if n_free == 1 else None
    for c, a, b in equations:
        if swap:
            a, b = b, a
        constant = (c + a * intercept) % P
        coefficient = (b + a * slope) % P
        if coefficient == 0:
            if constant:
                return
            continue
        value = -constant * INV[coefficient] % P
        if fixed_free is not None and value != fixed_free:
            return
        fixed_free = value
    free_values = range(P) if fixed_free is None else (fixed_free,)
    for value in free_values:
        solved = (intercept + slope * value) % P
        yield (value, solved) if swap else (solved, value)


def evaluate(form, point):
    c, a, b = form
    return (c + a * point[0] + b * point[1]) % P


def injective_charts(coordinates, equations, n_free):
    for point in points(equations, n_free):
        chart = {glyph: evaluate(form, point) for glyph, form in coordinates.items()}
        if len(set(chart.values())) == len(chart):
            yield point, chart


def local_exists(trace, slopes, prepared):
    forms, n_free = prepared
    coordinates, rows = replay_forms(trace, slopes, forms, (0, 0, 0))
    return next(injective_charts(coordinates, rows, n_free), None) is not None


def common_keys(traces, slopes, prepared, anchor):
    left, right = traces
    forms, n_free = prepared
    coordinates, rows = replay_forms(left, slopes, forms, (0, 0, 0))
    right_start = coordinates[right.glyphs[anchor]]
    for move in reversed(right.actions[:anchor]):
        right_start = plus_scaled(right_start, -1, forms[move])
        right_start = plus_scaled((0, 0, 0), INV[slopes[move]], right_start)
    merged, equations = replay_forms(right, slopes, forms, right_start, coordinates, rows)
    return [Key(chart, {move: evaluate(form, point) for move, form in forms.items()})
            for point, chart in injective_charts(merged, equations, n_free)]


def audit_local_exists(trace, slopes):
    linear_training = SimpleNamespace(
        labels=list(dict.fromkeys(trace.glyphs)),
        moves=trace.training,
        edges=tuple(zip(trace.training, trace.glyphs, trace.glyphs[1:])),
    )
    labels, _, space = local_space(linear_training, slopes)
    if space is None:
        return False
    for _, vector in model_vectors(*space):
        if len(set(vector[:len(labels)])) == len(labels):
            return True
    return False


def trial_menu(truth):
    choices = set()
    for index in MOVES:
        remaining = tuple(move for move in MOVES if move != index)
        rest = [a for a in range(1, P) if a != truth[index]]
        for pair in permutations(rest, 2):
            slopes = list(truth)
            for action, value in zip(remaining, pair):
                slopes[action] = value
            choices.add(tuple(slopes))
    for slopes in sorted(choices):
        yield slopes, tuple(move for move in MOVES if slopes[move] == truth[move])


def audit_selected(edition, index, arm, slopes):
    material = "/".join(map(str, ("W108", "slope-audit", edition, index, arm, *slopes)))
    return sha256(material.encode("ascii")).digest()[0] < AUDIT_THRESHOLD


def menu_bucket():
    return {
        "trials": 0, "left": 0, "right": 0, "local": 0, "joint": 0,
        "joint_charts": 0, "true": 0, "wrong_local": 0, "wrong_joint": 0,
        "predictions": [[set() for _ in range(FORECAST_LENGTH)] for _ in range(2)],
    }


def accept(bucket, truth, local, joined, predictions):
    bucket["trials"] += 1
    bucket["left"] += local[0]
    bucket["right"] += local[1]
    bucket["local"] += all(local)
    bucket["joint"] += bool(joined)
    bucket["joint_charts"] += len(joined)
    bucket["true"] += truth and bool(joined)
    bucket["wrong_local"] += not truth and all(local)
    bucket["wrong_joint"] += not truth and bool(joined)
    if predictions is not None:
        for options, names in zip(bucket["predictions"], predictions):
            for choices, name in zip(options, names):
                choices.add(name)


def pack_bucket(bucket):
    return {
        **bucket,
        "predictions": [[min(options) if len(options) == 1 and None not in options else None
                         for options in positions] for positions in bucket["predictions"]],
    }


def solve_arm(traces, plant, arm):
    started = perf_counter()
    left, right = traces
    fixed_left, fixed_right = map(fixed_offsets, traces)
    local_forms = offset_forms(fixed_left, left.training), offset_forms(fixed_right, right.training)
    joint_forms = offset_forms(fixed_left, left.training + right.training)
    anchor = next(index for index, glyph in enumerate(right.glyphs) if glyph in left.support)
    two = [menu_bucket() for _ in MOVES]
    one = [menu_bucket() for _ in MOVES]
    unique_trials = audits = joined_vectors = joined_charts = 0
    example_other = None
    for slopes, matches in trial_menu(plant.slopes):
        unique_trials += 1
        local = [local_exists(trace, slopes, prepared) for trace, prepared in zip(traces, local_forms)]
        joined = common_keys(traces, slopes, joint_forms, anchor) if all(local) else []
        is_true = len(matches) == len(MOVES)
        if joined:
            joined_vectors += 1
            joined_charts += len(joined)
            if not is_true and example_other is None:
                example_other = {
                    "slopes": slopes, "chart": joined[0].coords, "offsets": joined[0].offsets,
                }
        if joined or len(matches) >= 2 or audit_selected(plant.edition, plant.case, arm, slopes):
            audits += 1
            assert local == [audit_local_exists(trace, slopes) for trace in traces]
            direct = direct_keys(traces, slopes)
            assert {key_id(key) for key in joined} == {key_id(key) for key in direct}
            for key in joined:
                for trace in traces:
                    explicit_replay(key, trace, slopes)
        predictions = [forecast(joined, trace, slopes) for trace in traces] if joined and arm == "positive" else None
        for move in matches:
            accept(one[move], is_true, local, joined, predictions)
        if is_true:
            for bucket in two:
                accept(bucket, True, local, joined, predictions)
        elif len(matches) == 2:
            hidden = next(move for move in MOVES if move not in matches)
            accept(two[hidden], False, local, joined, predictions)
    assert all(bucket["trials"] == P - 3 for bucket in two)
    assert all(bucket["trials"] == (P - 2) * (P - 3) for bucket in one)
    return {
        "two_supplied": [pack_bucket(bucket) for bucket in two],
        "one_supplied": [pack_bucket(bucket) for bucket in one],
        "unique_trials": unique_trials, "audited_trials": audits,
        "joined_vectors": joined_vectors, "joined_charts": joined_charts, "example_other": example_other,
        "runtime_seconds": perf_counter() - started,
    }


def grade(record, plant):
    truth = [window.path[-FORECAST_LENGTH:] for window in plant.windows]
    full = Key(dict(zip(plant.chart, range(P))), dict(enumerate(plant.offsets)))
    for trace, window in zip(traces_for(plant.windows, PRIMARY), plant.windows):
        assert explicit_replay(full, trace, plant.slopes) == window.path[PRIMARY + 1:]
    for rung in ("two_supplied", "one_supplied"):
        for menu in record["positive"][rung]:
            pairs = [(value, goal) for preds, targets in zip(menu["predictions"], truth)
                     for value, goal in zip(preds, targets)]
            menu["correct"] = sum(y == goal for y, goal in pairs)
            menu["errors"] = sum(y is not None and y != goal for y, goal in pairs)
    record["truth"] = truth


def summarize(records, missing):
    minima = {"packets": 8, "wrong_packets": 6, "forecast_packets": 6, "drift_rejected": 6}
    by_rung = {}
    for rung in ("two_supplied", "one_supplied"):
        by_rung[rung] = []
        for move in MOVES:
            rows = [r["positive"][rung][move] for r in records]
            drifts = [r["drift"][rung][move] for r in records if r["drift"] is not None]
            summary = {
                "move": move, "trials": sum(r["trials"] for r in rows),
                "true": sum(r["true"] for r in rows),
                "unique_true_vector": sum(r["true"] == r["joint"] == 1 for r in rows),
                "wrong_packets": sum(r["wrong_local"] > 0 for r in rows),
                "wrong_local": sum(r["wrong_local"] for r in rows),
                "wrong_joint": sum(r["wrong_joint"] for r in rows),
                "holdout_hits": sum(r["correct"] for r in rows),
                "holdout_errors": sum(r["errors"] for r in rows),
                "forecast_packets": sum(r["correct"] >= 4 and r["errors"] == 0 for r in rows),
                "drift_rejected": sum(r["joint"] == 0 for r in drifts),
                "drift_wrong_joint": sum(r["wrong_joint"] for r in drifts),
            }
            misses = []
            if summary["true"] != minima["packets"]:
                misses.append("truth")
            for measure in ("wrong_packets", "forecast_packets", "drift_rejected"):
                if summary[measure] < minima[measure]:
                    misses.append(measure)
            if summary["wrong_joint"] * 4 > summary["wrong_local"]:
                misses.append("pruning")
            if summary["holdout_errors"]:
                misses.append("errors")
            if missing or len(drifts) < minima["packets"]:
                misses.append("incomplete")
            by_rung[rung].append({**summary, "misses": misses})
    return by_rung


def main():
    signal.alarm(1200)
    started = perf_counter()
    baseline = json.loads(BASELINE.read_text())
    ladder = json.loads(LADDER.read_text())
    plants = []
    missing = []
    for edition in BOOKS:
        runes = read_book(edition)
        pool = start_pool(runes)
        for records in (baseline["cases"], ladder["cases"]):
            for record in records:
                if record["edition"] == edition:
                    for window in record.get("plant", record)["windows"]:
                        pool = without_overlaps(pool, window["rune"], window["start"])
        for index in CASE_IDS:
            plant = draw_fresh(edition, index, runes, pool)
            if plant is None:
                missing.append((edition, index))
                continue
            for window in plant.windows:
                pool = without_overlaps(pool, window.rune, window.start)
            plants.append((plant, runes))
    records = []
    for plant, runes in plants:
        positive = solve_arm(traces_for(plant.windows, PRIMARY), plant, "positive")
        drift_data = draw_drift(runes, plant)
        drift = None
        if drift_data is not None:
            drift_window, offsets, action, delta, attempt = drift_data
            drift_traces = traces_for((plant.windows[0], drift_window), PRIMARY)
            drift = solve_arm(drift_traces, plant, "drift")
            drift.update({"action": action, "delta": delta, "attempt": attempt, "offsets": offsets,
                          "training": drift_traces[1].glyphs})
        records.append({"edition": plant.edition, "case": plant.case, "positive": positive, "drift": drift})
        print(plant.edition, plant.case, positive["unique_trials"], positive["joined_vectors"], flush=True)
    sealed = GENERATED_DIR / "slope_predictions.json"
    dump(sealed, [{key: record[key] for key in ("edition", "case", "positive", "drift")} for record in records])
    for (plant, _), record in zip(plants, records):
        grade(record, plant)
        record["proposals"], record["seeds"] = plant.proposals, plant.seeds
        record["chart"], record["slopes"], record["offsets"] = plant.chart, plant.slopes, plant.offsets
        record["windows"] = [{"rune": w.rune, "start": w.start, "line": w.line,
                              "actions": w.moves, "path": w.path} for w in plant.windows]
    summary = summarize(records, missing)
    receipt = {"script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
               "prediction_sha256": sha256(sealed.read_bytes()).hexdigest(), "undrawn": missing,
               "runtime_seconds": perf_counter() - started, "summary": summary, "cases": records}
    dump(RESULT_DIR / "slope_ladder.json", receipt)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
