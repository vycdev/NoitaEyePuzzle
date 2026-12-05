"""Evaluate accuracy, two-sided prose transfer, and abstaining language calls."""

from collections import Counter
import gzip
import time

from corpus import digest, read_json
from decompose_run import EVAL_COUNT
from evaluate import N_BOOT, N_LABEL, outcome, success_units, three_quantiles
from local_run import DATA, MENU, METHODS, N_SHUFFLES, SOURCE_BOOKS, check_frozen, stream
from model import predict
from run import RESULTS, cell_name, pin, save, unpack, utc


CELLS = tuple(cell_name(*cell) for cell in MENU)
ARMS = {
    "epics": ("EN", "FI"),
    "epic_kivi": ("EN", "KIVI"),
    "tales_epic": ("TALES_EN", "FI"),
    "tales": ("TALES_EN", "TALES_FI"),
    "tales_kivi": ("TALES_EN", "KIVI"),
}
ENDPOINTS = tuple((cell, index) for cell in CELLS for index in range(len(METHODS)))


def bank(tickets, predictions):
    rows = {source: {} for source in SOURCE_BOOKS}
    for ticket, answer in tickets.items():
        rows[answer["source"]][answer["index"]] = (answer["position"][0], predictions[ticket])
    assert all(set(entries) == set(range(EVAL_COUNT)) for entries in rows.values())
    return {source: [entries[i] for i in range(EVAL_COUNT)] for source, entries in rows.items()}


def groups(rows, language):
    codes = sorted({group for group, _ in rows})
    members = [[r for group, r in rows if group == code] for code in codes]
    totals = {
        endpoint: [sum(success_units(r[endpoint[0]]["calls"][endpoint[1]], language)
                       for r in group) for group in members]
        for endpoint in ENDPOINTS
    }
    sizes = [len(g) for g in members]
    return sizes, totals


def draws(sizes, tables, namespace):
    randomizer = stream("bootstrap", namespace)
    results = {endpoint: [] for endpoint in ENDPOINTS}
    for _ in range(N_BOOT):
        tally = Counter(randomizer.randrange(len(sizes)) for _ in sizes)
        divisor = 2 * sum(weight * sizes[i] for i, weight in tally.items())
        for endpoint, counts in tables.items():
            results[endpoint].append(sum(weight * counts[i] for i, weight in tally.items()) / divisor)
    return results


def intervals(rows):
    by_book = {source: groups(tickets, "EN" if source in ("EN", "TALES_EN") else "FI")
               for source, tickets in rows.items()}
    paired = [draws(*by_book[s], "paired-epics") for s in ARMS["epics"]]
    bootstrap = {source: draws(*book, source) for source, book in by_book.items()}
    result = {}
    for arm, (s1, s2) in ARMS.items():
        left, right = paired if arm == "epics" else (bootstrap[s1], bootstrap[s2])
        result[arm] = {
            cell: {method: three_quantiles([
                (a+b)/2 for a, b in zip(left[cell, i], right[cell, i])
            ]) for i, method in enumerate(METHODS)}
            for cell in CELLS
        }
    return result


def source_scores(book, side):
    out = {}
    for cell in CELLS:
        observations = [ticket[cell] for _, ticket in book]
        expected = 1 if side == "FI" else -1
        prune = {
            "correct_n": sum(row["prune"] == expected for row in observations),
            "false_n": sum(row["prune"] == -expected for row in observations),
            "n": len(observations),
            "matched_correct_mean": sum(call == expected for row in observations for call in row["prune_controls"])
            / (N_SHUFFLES * len(observations)),
            "matched_false_mean": sum(call == -expected for row in observations for call in row["prune_controls"])
            / (N_SHUFFLES * len(observations)),
        }
        prune["correct"] = prune["correct_n"] / prune["n"]
        prune["false"] = prune["false_n"] / prune["n"]
        natural, shuffled = {}, {}
        for i, method in enumerate(METHODS):
            natural[method] = outcome([r["calls"][i] for r in observations], side)
            shuffled[method] = [
                sum(success_units(predict(row["controls"][j][i]), side) for row in observations) / (2 * len(observations))
                for j in range(N_SHUFFLES)
            ]
        assert all(p == natural["distinct"]["accuracy"] for p in shuffled["distinct"])
        out[cell] = dict(natural=natural, histograms=shuffled, prune=prune)
    return out


def flip_control(en, fi, reference):
    group_ids = sorted({section for section, _ in en})
    differences = {endpoint: dict.fromkeys(group_ids, 0) for endpoint in ENDPOINTS}
    for (group, left), (_, right) in zip(en, fi):
        for cell, i in ENDPOINTS:
            differences[cell, i][group] += right[cell]["calls"][i] - left[cell]["calls"][i]
    randomizer = stream("labels", len(group_ids))
    trials = {endpoint: [] for endpoint in ENDPOINTS}
    for _ in range(N_LABEL):
        signs = [randomizer.choice((-1, 1)) for _ in group_ids]
        for endpoint, block in differences.items():
            delta = sum(w * v for w, v in zip(signs, block.values()))
            trials[endpoint].append((2 * EVAL_COUNT + delta) / (4 * EVAL_COUNT))
    maxima = [[max(trials[cell, i][t] for cell in CELLS) for t in range(N_LABEL)]
              for i in range(len(METHODS))]
    return {cell: {
        method: {
            "quantiles": three_quantiles(trials[cell, i]),
            "inclusive_max_tail": (1 + sum(p >= reference[cell][method] - 1e-14 for p in maxima[i]))
            / (1 + N_LABEL),
        } for i, method in enumerate(METHODS)
    } for cell in CELLS}


def evaluate():
    began = time.monotonic()
    frozen = check_frozen()
    pre = read_json(DATA / "prepare.json")
    seal = read_json(DATA / "seal.json")
    replay = read_json(DATA / "replay.json")
    assert pin(DATA / "seal.json") == replay["seal"]
    for path, metadata in seal["outputs"].items():
        assert pin(DATA / path) == metadata
    evaluator = DATA / "evaluator.json.gz"
    assert pin(evaluator) == pre["files"]["evaluator"]
    assert digest(gzip.decompress(evaluator.read_bytes())) == replay["evaluator_payload_sha256"]
    data = bank(unpack(evaluator), unpack(DATA / "predictions.json.gz"))
    uncertainty = intervals(data)
    scores = {
        source: source_scores(rows, "EN" if source in ("EN", "TALES_EN") else "FI")
        for source, rows in data.items()
    }
    pairs = {}
    for arm, (en, fi) in ARMS.items():
        point = {
            cell: {
                method: (scores[en][cell]["natural"][method]["accuracy"]
                         + scores[fi][cell]["natural"][method]["accuracy"]) / 2
                for method in METHODS
            } for cell in CELLS
        }
        histograms = {cell: {
            method: three_quantiles([
                (a+b)/2 for a, b in zip(scores[en][cell]["histograms"][method],
                                        scores[fi][cell]["histograms"][method])
            ]) for method in METHODS
        } for cell in CELLS}
        pairs[arm] = dict(accuracy=point, interval=uncertainty[arm], histograms=histograms,
                          label_control=flip_control(data[en], data[fi], point))
    qualification = {}
    for cell in CELLS:
        epic = pairs["epics"]["accuracy"][cell]
        qualifies = (epic["combined"] >= .85 and epic["combined"] - epic["distinct"] >= .05
                     and uncertainty["epics"][cell]["combined"][0] > .75)
        transfer = all(
            pairs[arm]["accuracy"][cell]["combined"] >= .85
            and pairs[arm]["accuracy"][cell]["combined"] - pairs[arm]["accuracy"][cell]["distinct"] >= .05
            and all(scores[s][cell]["natural"]["combined"]["accuracy"] >= .75 for s in ARMS[arm])
            for arm in ("tales", "tales_kivi")
        )
        prune_en = all(
            scores[a][cell]["prune"]["correct"] >= .30 and scores[b][cell]["prune"]["false"] <= .05
            for a, b in (ARMS["epics"], ARMS["tales"])
        )
        prune_fi = all(
            scores[b][cell]["prune"]["correct"] >= .30 and scores[a][cell]["prune"]["false"] <= .05
            for a, b in (ARMS["epics"], ARMS["tales"])
        )
        qualification[cell] = dict(epic=qualifies, transfers=qualifies and transfer,
                                   prose_thresholds_pass=transfer, prune_EN=prune_en, prune_FI=prune_fi)
    save(RESULTS / "local.json", dict(
        reveal_utc=utc(),
        seconds={"prepare": pre["seconds"], "score": seal["seconds"], "replay": replay["seconds"],
                 "evaluate": time.monotonic()-began},
        source_pins=pre["sources"], alphabets=pre["alphabets"], per_section=pre["test_sizes"],
        menu=CELLS, methods=METHODS, arms=ARMS,
        replicates=dict(bootstrap=N_BOOT, histogram=N_SHUFFLES, label=N_LABEL),
        pairs=pairs, sources=scores, qualification=qualification,
        pre_reveal={"freeze": frozen, "seal": seal, "replay": replay},
        thresholds=read_json(DATA / "calibration.json"),
    ))


if __name__ == "__main__":
    evaluate()
