"""Test whether pooled training charts predict their physical column indices."""

import json
import random
from fractions import Fraction
from time import perf_counter

from overlap import EAST, INPUT, NAMES, RESULT, SCALE, build_bins, extract, scaled_jaccard
from replay import bins, histogram, load_layout, overlap


TRAINING_BANDS = (2, 4, 6)
OUT = RESULT.parent / "column_projection.json"
TARGET_WIDTH = 15
FALLBACKS = ("low", "disjoint")


def pack(bands):
    rows = [row for band in TRAINING_BANDS for row in bands[band]]
    physical = bands[8]
    return list(zip(*rows)), [[tuple(row[col] for i, row in enumerate(physical) if row and (i in EAST) == label)
                             for label in (True, False)] for col in range(TARGET_WIDTH)]


def table(training, held_out, independent=False):
    charts = []
    for cell in training:
        if independent:
            ranking = bins(histogram(list(cell), 25), 2)
            charts.append({v: ranking[v] for v in cell})
        else:
            charts.append(build_bins(cell, 2))
    result = []
    for fallback in FALLBACKS:
        scores = []
        for e, w in held_out:
            line = []
            for chart in charts:
                bins_e = [chart.get(v, 0 if fallback == "low" else 3 + v) for v in e]
                bins_w = [chart.get(v, 0 if fallback == "low" else 28 + v) for v in w]
                result_at_chart = SCALE * overlap(bins_e, bins_w) if independent else scaled_jaccard(bins_e, bins_w)
                assert result_at_chart == int(result_at_chart)
                line.append(int(result_at_chart))
            scores.append(line)
        result.append(scores)
    return result


def aggregate(scores, chart_positions):
    return [sum(c[col][p] for col, p in enumerate(chart_positions)) for c in scores]


def check_controls(width):
    rng = random.Random(18710)
    leaders = [rng.sample(range(25), 5) for _ in range(width)]
    result = {}
    for label, marks in (("positive", leaders), ("pooled", [leaders[0]] * width)):
        training = [(a,) * 12 + (b,) * 12 + (c, d, e) for a, b, c, d, e in marks]
        held_out = [((a,) * 4, (b,) * 2) for a, b, *_ in marks[:TARGET_WIDTH]]
        scores = table(training, held_out)
        assert scores == table(training, held_out, independent=True)
        shifted = [aggregate(scores, [(col + k) % width for col in range(TARGET_WIDTH)]) for k in range(width)]
        observed = shifted[0]
        tails = [sum(score[i] >= observed[i] for score in shifted) for i in range(len(FALLBACKS))]
        expected = 1 if label == "positive" else width
        assert tails == [expected] * len(FALLBACKS)
        result[label] = {"physical_in_units": observed, "inclusive_shift_ranks": tails}
    return result


def main():
    started = perf_counter()
    all_bands = (*TRAINING_BANDS, 8)
    messages = json.loads(INPUT.read_text())["messages"]
    _, data, _ = extract(messages, all_bands)
    _, rebuilt, _, _, _, _ = load_layout(all_bands)
    independent = {band: [rebuilt[name][band] for name in NAMES] for band in all_bands}
    training, held_out = pack(data)
    width = len(training)
    assert width >= TARGET_WIDTH and all(len(cell) == 27 for cell in training)
    scores = table(training, held_out)
    exact_scores = table(*pack(independent), independent=True)
    assert scores == exact_scores

    identity = list(range(TARGET_WIDTH))
    observed = aggregate(scores, identity)
    shifted_scores = []
    for shift in range(width):
        order = [(shift + j) % width for j in identity]
        totals = aggregate(scores, order)
        assert totals == aggregate(exact_scores, order)
        shifted_scores.append(totals)
    rng = random.Random(18709)
    shuffled_scores = []
    for _ in range(2047):
        order = rng.sample(range(width), TARGET_WIDTH)
        totals = aggregate(scores, order)
        assert totals == aggregate(exact_scores, order)
        shuffled_scores.append(totals)

    results = {}
    tests = []
    for i, fallback in enumerate(FALLBACKS):
        shift_tail = sum(values[i] >= observed[i] for values in shifted_scores)
        shuffle_tail = sum(values[i] >= observed[i] for values in shuffled_scores)
        tests.extend([(Fraction(shift_tail, width), fallback, "shift"),
                      (Fraction(shuffle_tail + 1, 2048), fallback, "shuffle")])
        results[fallback] = {"observed": str(Fraction(observed[i], SCALE * TARGET_WIDTH)),
                             "shift_hits": shift_tail, "shuffle_hits": shuffle_tail}
    running = Fraction()
    for i, (p, fallback, arm) in enumerate(sorted(tests)):
        running = min(1, max(running, (len(tests) - i) * p))
        results[fallback][arm + "_p_holm"] = str(running)
    output = {"training_columns": width, "results": results, "controls": check_controls(width),
              "runtime_seconds": perf_counter() - started}
    OUT.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, separators=(",", ":")))


if __name__ == "__main__":
    main()
