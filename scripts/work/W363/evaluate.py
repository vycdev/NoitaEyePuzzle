"""Reveal sealed synthetic labels and evaluate the frozen decision rules."""

import gzip
import math
import time

from corpus import CELLS, SECTIONS, digest, read_json, rng
from model import METHODS, predict
from run import BULK, N_SHUFFLES, RESULTS, cell_name, pin, save, unpack, utc, verify_freeze


N_BOOT = 10_000
N_LABEL = 999
CELLS_NAMED = tuple(cell_name(*cell) for cell in CELLS)
ARMS = {"epic": "FI", "kivi": "KIVI"}


def quantile(values, p):
    values = sorted(values)
    at = p * (len(values) - 1)
    lo, hi = math.floor(at), math.ceil(at)
    return values[lo] + (at - lo) * (values[hi] - values[lo])


def three_quantiles(values):
    return [quantile(values, p) for p in (0.025, 0.5, 0.975)]


def lookup_rows(tickets, predictions):
    by_source = {source: {} for source in ("EN", "FI", "KIVI")}
    for ticket, answer in tickets.items():
        by_source[answer["source"]][answer["index"]] = (answer["position"][0], predictions[ticket])
    assert all(set(rows) == set(range(96)) for rows in by_source.values())
    return by_source


def success_units(call, source):
    true_value = -1 if source == "EN" else 1
    return 1 + true_value * call


def paired_rows(rows, target):
    return [(rows["EN"][i], rows[target][i]) for i in range(96)]


def outcome(calls, source):
    hit = sum(success_units(call, source) == 2 for call in calls)
    tie = calls.count(0)
    return {"hits": hit, "ties": tie, "n": len(calls), "accuracy": (hit + tie / 2) / len(calls)}


def bootstrap(epic_pairs):
    groups = {number: [] for number in SECTIONS}
    for (en_rune, en), (fi_rune, fi) in epic_pairs:
        assert en_rune == fi_rune
        groups[en_rune].append((en, fi))
    tables = {}
    endpoints = [(cell, method) for cell in CELLS_NAMED for method in METHODS]
    for cell, method in endpoints:
        tables[cell, method] = [
            sum(2 + fi[cell]["call"][method] - en[cell]["call"][method] for en, fi in group)
            for group in groups.values()
        ]
    sizes = [4 * len(group) for group in groups.values()]
    n_groups = len(sizes)
    bootstrap_rng = rng("bootstrap")
    series = {endpoint: [] for endpoint in endpoints}
    for _ in range(N_BOOT):
        weights = [0] * n_groups
        for _ in range(n_groups):
            weights[bootstrap_rng.randrange(n_groups)] += 1
        divisor = sum(w * n for w, n in zip(weights, sizes))
        for endpoint, table in tables.items():
            series[endpoint].append(sum(w * n for w, n in zip(weights, table)) / divisor)
    return {cell: {method: three_quantiles(series[cell, method]) for method in METHODS}
            for cell in CELLS_NAMED}


def report_arm(pairs):
    results = {}
    for cell in CELLS_NAMED:
        en = [left[1][cell] for left, _ in pairs]
        fi = [right[1][cell] for _, right in pairs]
        natural = {}
        for method in METHODS:
            english = outcome([row["call"][method] for row in en], "EN")
            finnish = outcome([row["call"][method] for row in fi], "FI")
            natural[method] = {"EN": english, "FI": finnish,
                               "balanced": (english["accuracy"] + finnish["accuracy"]) / 2}
        histogram = {}
        filename_rows = {"EN": en, "FI": fi}
        for source, rows in filename_rows.items():
            histogram[source] = {
                "unchanged_shape": sum(shuffle[2] for row in rows for shuffle in row["histogram"]),
                "n": len(rows) * N_SHUFFLES,
                "repeat_mean": sum(success_units(predict(shuffle[0]), source)
                                   for row in rows for shuffle in row["histogram"])
                / (2 * len(rows) * N_SHUFFLES),
                "predictions_unchanged": sum(
                    predict(shuffle[0]) == row["call"]["repeat"]
                    for row in rows for shuffle in row["histogram"]),
                "distinct_mean": natural["distinct"][source]["accuracy"],
            }
        repeats = []
        for i in range(N_SHUFFLES):
            units = sum(success_units(predict(row["histogram"][i][0]), source)
                        for source, rows in filename_rows.items() for row in rows)
            repeats.append(units / (2 * (len(en) + len(fi))))
        histogram["repeat_balanced"] = three_quantiles(repeats)
        histogram["repeat_balanced_range"] = [min(repeats), max(repeats)]
        results[cell] = {"natural": natural, "histogram": histogram}
    return results


def label_control(pairs, observed):
    endpoints = [(cell, method) for cell in CELLS_NAMED for method in METHODS]
    deltas = {endpoint: [0] * len(SECTIONS) for endpoint in endpoints}
    for (number, english), (_, finnish) in pairs:
        for cell, method in endpoints:
            deltas[cell, method][number - 26] += (
                finnish[cell]["call"][method] - english[cell]["call"][method]
            )
    label_rng = rng("block-label-null")
    values = {endpoint: [] for endpoint in endpoints}
    for _ in range(N_LABEL):
        signs = [label_rng.choice((-1, 1)) for _ in SECTIONS]
        for endpoint in endpoints:
            value = sum(sign * difference for sign, difference in zip(signs, deltas[endpoint]))
            values[endpoint].append((2 * len(pairs) + value) / (4 * len(pairs)))
    maxima = {method: [max(values[cell, method][i] for cell in CELLS_NAMED) for i in range(N_LABEL)]
              for method in METHODS}
    return {
        cell: {
            method: {
                "quantiles": three_quantiles(values[cell, method]),
                "inclusive_max_tail": (1 + sum(
                    val >= observed[cell]["natural"][method]["balanced"] - 1e-14
                    for val in maxima[method])) / (N_LABEL + 1),
            } for method in METHODS
        } for cell in CELLS_NAMED
    }


def evaluate():
    began = time.monotonic()
    frozen = verify_freeze()
    replay = read_json(BULK / "replay.json")
    seal = read_json(BULK / "seal.json")
    prepared = read_json(BULK / "prepared.json")
    assert pin(BULK / "seal.json") == replay["seal"]
    for name in ("counts", "predictions"):
        assert seal["outputs"][name] == pin(BULK / f"{name}.json.gz")
    evaluator = BULK / "evaluator.json.gz"
    assert pin(evaluator) == prepared["files"]["evaluator"]
    payload = gzip.decompress(evaluator.read_bytes())
    assert digest(payload) == replay["evaluator_payload_sha256"]
    rows = lookup_rows(unpack(evaluator), unpack(BULK / "predictions.json.gz"))
    packets = {arm: paired_rows(rows, source) for arm, source in ARMS.items()}
    results = {arm: report_arm(pairs) for arm, pairs in packets.items()}
    bootstrap_limits = bootstrap(packets["epic"])
    for arm, pairs in packets.items():
        controls = label_control(pairs, results[arm])
        for cell in CELLS_NAMED:
            results[arm][cell]["block_label_null"] = controls[cell]
    passes = []
    for cell, metric in results["epic"].items():
        metric["bootstrap"] = bootstrap_limits[cell]
        repeat = metric["natural"]["repeat"]["balanced"]
        gain = repeat - metric["natural"]["distinct"]["balanced"]
        metric["repeat_advantage_over_distinct"] = gain
        metric["qualifies"] = repeat >= 0.85 and metric["bootstrap"]["repeat"][0] > 0.75 and gain >= 0.05
        if metric["qualifies"]:
            passes.append(cell)
    save(RESULTS / "primary.json", {
        "reveal_utc": utc(),
        "seconds": {"prepare": prepared["seconds"], "score": seal["seconds"], "replay": replay["seconds"],
                    "evaluate": time.monotonic() - began},
        "menu": CELLS_NAMED,
        "replicates": {"histogram": N_SHUFFLES, "block_label": N_LABEL, "bootstrap": N_BOOT},
        "source_pins": prepared["sources"],
        "source_alphabets": {s: {k: "".join(v) for k, v in modes.items()}
                             for s, modes in prepared["alphabets"].items()},
        "evaluation_counts": prepared["evaluation_counts"],
        "qualification": passes, "results": results, "replay": replay,
        "freeze": frozen,
        "stages_utc": {"prepare": prepared["utc"], "seal": seal["utc"], "replay": replay["utc"]},
        "packet_digests": prepared["files"],
        "prediction_digests": seal["outputs"],
    })


if __name__ == "__main__":
    evaluate()
