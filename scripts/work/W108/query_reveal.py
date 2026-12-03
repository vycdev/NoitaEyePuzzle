"""Choose one sparse reveal, then verify every actual query against direct equations."""

import json
from hashlib import sha256
from pathlib import Path
import signal
from time import perf_counter

from affine_join import GENERATED_DIR, MOVES, RESULT_DIR, dump, model_vectors, rref
from exact_replay import P, Key, Trace
from window_ladder import PRIMARY, assert_same_keys, fit, forecast


INPUT = RESULT_DIR / "single_bridge.json"
UNNAMED = P
QUERIES = tuple((side, time) for side in range(2) for time in range(8))


def trajectory(key, trace, slopes):
    coord = key.coords[trace.glyphs[-1]]
    states = []
    for action in trace.holdout:
        coord = (slopes[action] * coord + key.offsets[action]) % P
        states.append(coord)
    return tuple(states)


def make_model(key, traces, slopes):
    by_slot = {coord: label for label, coord in key.coords.items()}
    return key, by_slot, [trajectory(key, trace, slopes) for trace in traces]


def forecast_options(models, name_for_query, query=None):
    possibilities = [set() for _ in range(16)]
    for _, names, tapes in models:
        resolved = names
        if query is not None:
            side, time = query
            resolved = {**names, tapes[side][time]: name_for_query}
        states = tapes[0][-8:] + tapes[1][-8:]
        for choices, state in zip(possibilities, states):
            choices.add(resolved.get(state))
    return [min(choices) if len(choices) == 1 and None not in choices else None for choices in possibilities]


def split(models, query):
    side, time = query
    groups = {}
    for model in models:
        _, names, trajectories = model
        category = names.get(trajectories[side][time], UNNAMED)
        groups.setdefault(category, []).append(model)
    return groups


def expected_stats(models, query):
    groups = split(models, query)
    expected_forecasts = expected_left = 0
    for category, group in groups.items():
        missing_name = query if category == UNNAMED else None
        predicted = forecast_options(group, UNNAMED, missing_name)
        expected_forecasts += len(group) * sum(y is not None for y in predicted)
        expected_left += len(group) ** 2
    return expected_forecasts, expected_left


def direct_conditional(traces, slopes, query, label):
    names = list(dict.fromkeys(glyph for trace in traces for glyph in trace.glyphs))
    if label not in names:
        names.append(label)
    glyph_col = {name: index for index, name in enumerate(names)}
    offset_col = {m: len(names) + m for m in MOVES}
    width = len(names) + len(MOVES)
    rows = []
    for trace in traces:
        for move, source, target in zip(trace.training, trace.glyphs, trace.glyphs[1:]):
            row = [0] * (width + 1)
            row[glyph_col[target]] = 1
            row[glyph_col[source]] = (row[glyph_col[source]] - slopes[move]) % P
            row[offset_col[move]] = P - 1
            rows.append(row)
    for gauge in (0, 1):
        row = [0] * (width + 1)
        row[gauge], row[-1] = 1, gauge
        rows.append(row)

    side, time = query
    slope = 1
    offset_weights = [0, 0, 0]
    for move in traces[side].holdout[:time + 1]:
        multiplier = slopes[move]
        slope = slope * multiplier % P
        offset_weights = [(multiplier * weight + int(action == move)) % P
                          for action, weight in enumerate(offset_weights)]
    row = [0] * (width + 1)
    row[glyph_col[label]] = 1
    last = glyph_col[traces[side].glyphs[-1]]
    row[last] = (row[last] - slope) % P
    for move in MOVES:
        row[offset_col[move]] = -offset_weights[move] % P
    rows.append(row)
    space = rref(rows, width)
    assert space is not None
    keys = []
    for _, vector in model_vectors(*space):
        named = vector[:len(names)]
        if len(set(named)) == len(named):
            keys.append(Key(dict(zip(names, named)), dict(zip(MOVES, vector[len(names):]))))
    return keys


def read_training(case):
    return tuple(Trace(tuple(w["actions"]), tuple(w["path"][:PRIMARY + 1])) for w in case["windows"])


def choose(case):
    traces = read_training(case)
    if set(m for trace in traces for m in trace.training) != set(MOVES):
        return None, None
    slopes = case["slopes"]
    _, models, _ = fit(traces, slopes, audit_locals=True)
    assert models and len(models) == case["joint_charts"]
    simulations = [make_model(key, traces, slopes) for key in models]
    before = forecast_options(simulations, UNNAMED)
    assert before == [name for row in case["predictions"] for name in row]
    scores = [expected_stats(simulations, query) for query in QUERIES]
    picked = min(range(len(QUERIES)), key=lambda index: (-scores[index][0], scores[index][1], index))
    return {
        "edition": case["edition"], "case": case["case"], "selected": QUERIES[picked],
        "chart_count": len(models), "before": before, "menu_scores": scores,
    }, simulations


def conditional_result(traces, slopes, query, observed, models):
    side, time = query
    already_named = observed in traces[0].support or observed in traces[1].support
    chosen = split(models, query)[observed if already_named else UNNAMED]
    keys = [key if already_named else Key({**key.coords, observed: tapes[side][time]}, key.offsets)
            for key, _, tapes in chosen]
    assert_same_keys(keys, direct_conditional(traces, slopes, query, observed))
    predicted = forecast_options(chosen, observed, None if already_named else query)
    independent = [glyph for trace in traces for glyph in forecast(keys, trace, slopes)]
    assert predicted == independent
    return predicted, len(keys)


def grade(case, selected, models):
    traces = read_training(case)
    targets = [name for w in case["windows"] for name in w["path"][-8:]]
    correct_before = sum(y == goal for y, goal in zip(selected["before"], targets))
    candidates = []
    for side, time in QUERIES:
        observed = case["windows"][side]["path"][PRIMARY + 1 + time]
        predicted, chart_count = conditional_result(traces, case["slopes"], (side, time), observed, models)
        correct = sum(y == goal for y, goal in zip(predicted, targets))
        errors = sum(y is not None and y != goal for y, goal in zip(predicted, targets))
        assert correct >= correct_before
        candidates.append({"query": (side, time), "observed": observed, "correct": correct,
                           "errors": errors, "charts": chart_count, "predictions": predicted})
    chosen = next(row for row in candidates if row["query"] == selected["selected"])
    return {**selected, "correct_before": correct_before, "chosen": chosen, "control": candidates,
            "uniform_total": sum(row["correct"] for row in candidates)}


def main():
    signal.alarm(900)
    started = perf_counter()
    cases = json.loads(INPUT.read_text())["cases"]
    staged = [(case, *choose(case)) for case in cases]
    eligible = [(case, selected, models) for case, selected, models in staged if selected is not None]
    sealed = GENERATED_DIR / "query_choices.json"
    dump(sealed, [selected for _, selected, _ in eligible])
    results = [grade(case, selected, models) for case, selected, models in eligible]
    total_correct = sum(row["chosen"]["correct"] for row in results)
    uniform_total = sum(row["uniform_total"] for row in results)
    errors = sum(menu["errors"] for result in results for menu in result["control"])
    difference = len(QUERIES) * total_correct - uniform_total
    summary = {
        "eligible": len(results), "ineligible": len(cases) - len(results),
        "training_correct": sum(row["correct_before"] for row in results),
        "chosen_correct": total_correct, "uniform_correct_numerator": uniform_total,
        "uniform_denominator": len(QUERIES), "difference_numerator": difference, "errors": errors,
        "cases_improved_over_uniform": sum(len(QUERIES) * row["chosen"]["correct"] > row["uniform_total"]
                                           for row in results),
        "verdict": ("UNCLEAR" if len(results) < 12 else
                    "QUALIFIED" if difference >= 16 * len(QUERIES) and not errors else "MISSED"),
    }
    receipt = {"script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
               "choice_sha256": sha256(sealed.read_bytes()).hexdigest(),
               "runtime_seconds": perf_counter() - started, "summary": summary, "cases": results}
    dump(RESULT_DIR / "query_reveal.json", receipt)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
