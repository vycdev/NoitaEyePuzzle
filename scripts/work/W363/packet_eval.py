"""Evaluate calibrated increases in panel count under controlled dependence."""

import gzip
import math
import time

from corpus import MODES, digest, read_json
from evaluate import outcome, three_quantiles
from packet import DATA, METHODS, N_CASES, REGIMES, SIZES, check_frozen, stream
from run import RESULTS, pin, save, unpack, utc


NULL_REPEATS = 399
ALL_REGIMES = tuple(REGIMES) + ("three_oracle", "three_dedup_shape")
ENDPOINTS = tuple((mode, regime, i) for mode in MODES for regime in REGIMES for i in range(len(SIZES)))


def ordered_cases(evaluator, predictions):
    by_book = {source: {} for source in ("EN", "FI", "KIVI")}
    for ticket, answer in evaluator.items():
        by_book[answer["source"]][answer["index"]] = predictions[ticket]
    assert all(set(entries) == set(range(N_CASES)) for entries in by_book.values())
    return {source: [rows[i] for i in range(N_CASES)] for source, rows in by_book.items()}


def summaries(source, observations):
    return {mode: {
        regime: {str(size): {
            method: outcome([row[mode][regime][i][j] for row in observations], "EN" if source == "EN" else "FI")
            for j, method in enumerate(METHODS)
        } for i, size in enumerate(SIZES)} for regime in ALL_REGIMES
    } for mode in MODES}


def label_null(left, right, observed):
    lookup = {}
    deltas = (-2, -1, 0, 1, 2)
    for endpoint in ENDPOINTS:
        mode, regime, i = endpoint
        for model in range(len(METHODS)):
            diffs = [b[mode][regime][i][model] - a[mode][regime][i][model] for a, b in zip(left, right)]
            groups = {
                value: sum(1 << idx for idx, diff in enumerate(diffs) if diff == value)
                for value in deltas
            }
            lookup[endpoint, model] = (sum(diffs), groups, diffs)
    n = len(left)
    randomizer = stream("labels")
    trials = {key: [] for key in lookup}
    for run in range(NULL_REPEATS):
        positive = sum(randomizer.randrange(2) << i for i in range(n))
        for key, (total, groups, diffs) in lookup.items():
            kept = sum(value * bin(mask & positive).count("1") for value, mask in groups.items() if value)
            delta = 2 * kept - total
            if run in (0, NULL_REPEATS-1):
                assert delta == sum(diff if (positive >> i) & 1 else -diff for i, diff in enumerate(diffs))
            trials[key].append((2*n + delta) / (4*n))
    maxima = [[max(trials[e, model][r] for e in ENDPOINTS) for r in range(NULL_REPEATS)]
              for model in range(len(METHODS))]
    return {mode: {regime: {str(SIZES[i]): {
        method: {
            "quantiles": three_quantiles(trials[(mode, regime, i), j]),
            "menu_tail": (1 + sum(
                val >= observed[mode][regime][str(SIZES[i])][method] - 1e-14 for val in maxima[j]
            )) / (NULL_REPEATS+1),
        } for j, method in enumerate(METHODS)
    } for i in range(len(SIZES))} for regime in REGIMES} for mode in MODES}


def evaluate():
    began = time.monotonic()
    frozen = check_frozen()
    pre = read_json(DATA / "prepare.json")
    seal = read_json(DATA / "seal.json")
    replay = read_json(DATA / "replay.json")
    evaluator = DATA / "evaluator.json.gz"
    assert pin(evaluator) == pre["files"]["evaluator"]
    assert pin(DATA / "seal.json") == replay["seal"]
    assert digest(gzip.decompress(evaluator.read_bytes())) == replay["evaluator_payload_sha256"]
    assert pin(DATA / "predictions.json.gz") == seal["prediction"]
    rows = ordered_cases(unpack(evaluator), unpack(DATA / "predictions.json.gz"))
    metrics = {source: summaries(source, values) for source, values in rows.items()}
    contrast, controls = {}, {}
    for other in ("FI", "KIVI"):
        contrast[other] = {mode: {
            regime: {str(size): {
                method: (metrics["EN"][mode][regime][str(size)][method]["accuracy"]
                         + metrics[other][mode][regime][str(size)][method]["accuracy"]) / 2
                for method in METHODS
            } for size in SIZES} for regime in ALL_REGIMES
        } for mode in MODES}
        controls[other] = label_null(rows["EN"], rows[other], contrast[other])
    penalty = math.sqrt(math.log(10/.05)/(2*N_CASES))
    qualification = {}
    for mode in MODES:
        qualification[mode] = {}
        for size in SIZES:
            p = contrast["FI"][mode]["independent"][str(size)]
            lower = max(0, p["repeat"]-penalty)
            qualification[mode][size] = {
                "lower_bound": lower, "gain_over_distinct": p["repeat"]-p["distinct"],
                "qualifies": p["repeat"] >= .85 and lower > .75 and p["repeat"]-p["distinct"] >= .05,
            }
    save(RESULTS / "packets.json", dict(
        reveal_utc=utc(),
        seconds={"prepare": pre["seconds"], "score": seal["seconds"], "replay": replay["seconds"],
                 "evaluate": time.monotonic()-began},
        n_per_book=N_CASES, sizes=SIZES, roots=REGIMES, label_draws=NULL_REPEATS,
        metrics=metrics, contrasts=contrast, label_controls=controls, qualification=qualification,
        pre_reveal={"freeze": frozen, "seal": seal, "replay": replay},
        source_pins=pre["source_pins"], eligible_by_section=pre["eligible_by_section"],
    ))


if __name__ == "__main__":
    evaluate()
