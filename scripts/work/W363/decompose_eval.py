"""Evaluate the sealed decomposition and its matched controls."""

from collections import Counter
import gzip
import time

from corpus import CELLS, SECTIONS, digest, read_json
from decompose import METHODS
from decompose_run import DATA, EVAL_COUNT, REPLICATES, check_frozen, stream
from evaluate import N_BOOT, N_LABEL, outcome, quantile, success_units, three_quantiles
from model import predict
from run import RESULTS, cell_name, pin, save, unpack, utc


CELLS_NAMED = tuple(cell_name(*cell) for cell in CELLS)
ENDPOINTS = tuple((cell, method) for cell in CELLS_NAMED for method in METHODS)


def arm_pairs(tickets, scores):
    rows = {source: {} for source in ("EN", "FI", "KIVI")}
    for ticket, answer in tickets.items():
        rows[answer["source"]][answer["index"]] = (answer["position"][0], scores[ticket])
    assert all(set(entries) == set(range(EVAL_COUNT)) for entries in rows.values())
    return {source: [(rows["EN"][i], rows[source][i]) for i in range(EVAL_COUNT)]
            for source in ("FI", "KIVI")}


def bootstrap(pairs):
    group_cells = {endpoint: [0] * len(SECTIONS) for endpoint in ENDPOINTS}
    sizes = [0] * len(SECTIONS)
    for (number, english), (finnish_section, finnish) in pairs:
        assert number == finnish_section
        i = number - 26
        sizes[i] += 4
        for cell, method in ENDPOINTS:
            group_cells[cell, method][i] += 2 - english[cell]["calls"][method] + finnish[cell]["calls"][method]
    results = {endpoint: [] for endpoint in ENDPOINTS}
    randomizer = stream("bootstrap")
    for _ in range(N_BOOT):
        weights = Counter(randomizer.randrange(len(SECTIONS)) for _ in SECTIONS)
        denominator = sum(weight * sizes[i] for i, weight in weights.items())
        for endpoint, table in group_cells.items():
            results[endpoint].append(sum(weight * table[i] for i, weight in weights.items()) / denominator)
    bands = {cell: {method: three_quantiles(results[cell, method]) for method in METHODS}
             for cell in CELLS_NAMED}
    deltas = {}
    for cell in CELLS_NAMED:
        observed = [
            combo - original for combo, original in zip(results[cell, "combined"], results[cell, "repeat"])
        ]
        deltas[cell] = {"pointwise_95": three_quantiles(observed),
                        "adjusted_lower": quantile(observed, 0.05 / len(CELLS_NAMED))}
    return bands, deltas


def controls(pairs, point):
    groups = {endpoint: [0] * len(SECTIONS) for endpoint in ENDPOINTS}
    for (number, english), (_, finnish) in pairs:
        for cell, method in ENDPOINTS:
            groups[cell, method][number - 26] += finnish[cell]["calls"][method] - english[cell]["calls"][method]
    randomizer = stream("block-label-null")
    trials = {endpoint: [] for endpoint in ENDPOINTS}
    for _ in range(N_LABEL):
        signs = [randomizer.choice((-1, 1)) for _ in SECTIONS]
        for endpoint, cells in groups.items():
            delta = sum(w * n for w, n in zip(signs, cells))
            trials[endpoint].append((2 * EVAL_COUNT + delta) / (4 * EVAL_COUNT))
    maxima = {
        method: [max(trials[cell, method][i] for cell in CELLS_NAMED) for i in range(N_LABEL)]
        for method in METHODS
    }
    return {
        cell: {method: {
            "quantiles": three_quantiles(trials[cell, method]),
            "inclusive_max_tail": (1 + sum(
                val >= point[cell][method]["balanced"] - 1e-14 for val in maxima[method]
            )) / (N_LABEL + 1),
        } for method in METHODS} for cell in CELLS_NAMED
    }


def outcomes(pairs):
    natural, shuffles = {}, {}
    for cell in CELLS_NAMED:
        natural[cell], shuffles[cell] = {}, {}
        for m, method in enumerate(METHODS):
            english = [pair[0][1][cell] for pair in pairs]
            finnish = [pair[1][1][cell] for pair in pairs]
            rows = {"EN": english, "FI": finnish}
            row = {lang: outcome([entry["calls"][method] for entry in series], lang)
                   for lang, series in rows.items()}
            row["balanced"] = (row["EN"]["accuracy"] + row["FI"]["accuracy"]) / 2
            natural[cell][method] = row
            performances = {lang: [
                sum(success_units(predict(entry["controls"][i][m]), lang) for entry in series)
                / (2 * len(series)) for i in range(REPLICATES)
            ] for lang, series in rows.items()}
            combined = [(a + b) / 2 for a, b in zip(performances["EN"], performances["FI"])]
            if method in ("histogram", "distinct"):
                assert all(value == row["balanced"] for value in combined)
            shuffles[cell][method] = {
                "balanced_quantiles": three_quantiles(combined),
                "balanced_mean": sum(combined) / REPLICATES,
                "per_source_mean": {lang: sum(accuracy) / REPLICATES for lang, accuracy in performances.items()},
            }
    return natural, shuffles


def evaluate():
    began = time.monotonic()
    frozen = check_frozen()
    pre = read_json(DATA / "prepare.json")
    seal = read_json(DATA / "seal.json")
    replay = read_json(DATA / "replay.json")
    source = DATA / "evaluator.json.gz"
    assert pre["digests"]["evaluator"] == pin(source)
    assert replay["evaluator_payload_sha256"] == digest(gzip.decompress(source.read_bytes()))
    assert replay["sealed"] == pin(DATA / "seal.json")
    assert pin(DATA / "predictions.json.gz") == seal["predictions"]
    assert pin(DATA / "calibration.json") == seal["calibration"]
    arms = arm_pairs(unpack(source), unpack(DATA / "predictions.json.gz"))
    metrics = {}
    for arm, pairs in arms.items():
        points, matched = outcomes(pairs)
        metrics[arm] = {"natural": points, "histogram_controls": matched, "block_label_null": controls(pairs, points)}
    intervals, differences = bootstrap(arms["FI"])
    epic = metrics["FI"]["natural"]
    qualifications = {}
    for cell in CELLS_NAMED:
        p = epic[cell]["combined"]["balanced"]
        gain_repeat = p - epic[cell]["repeat"]["balanced"]
        gain_distinct = p - epic[cell]["distinct"]["balanced"]
        qualifications[cell] = {
            "qualifies": p >= .85 and gain_distinct >= .05 and intervals[cell]["combined"][0] > .75,
            "gain_over_repeat": gain_repeat,
            "gain_over_distinct": gain_distinct,
            "meaningful_gain_over_repeat": gain_repeat >= .05 and differences[cell]["adjusted_lower"] > 0,
        }
    save(RESULTS / "decomposition.json", {
        "reveal_utc": utc(),
        "seconds": {"prepare": pre["seconds"], "score": seal["seconds"], "replay": replay["seconds"],
                    "evaluate": time.monotonic() - began},
        "sources": pre["sources"], "test_chapters": pre["test_chapters"], "menu": CELLS_NAMED,
        "controlled_replicates": {"histogram": REPLICATES, "bootstrap": N_BOOT, "block_label": N_LABEL},
        "freeze": frozen, "seal": seal, "replay": replay,
        "calibration": read_json(DATA / "calibration.json"),
        "arms": metrics, "epic_bootstrap": intervals, "paired_gain": differences, "qualification": qualifications,
    })


if __name__ == "__main__":
    evaluate()
