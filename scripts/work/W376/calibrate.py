"""Calibrate histogram shrinkage and rank the selected phase links."""

from replay import graded_rows, literal_weights, log_value, origins, phase_counts

from collections import Counter, defaultdict
from itertools import product
from math import fsum, log
from statistics import mean
import sys
from time import perf_counter

from dose350 import Fold, combine, partners
from predictor import cpu, histograms, matrices
from protocol import BULK, LABELS, LENGTHS, OFFSET, PHASES, PREFIX, RESULTS, cut, read, sha, store

PRIORS = [1, 2, 4, 8, 16, 32, 64]
WEIGHTS = [0, 2, 4, 6, 8]
MENU = list(product(WEIGHTS, PRIORS))


def exchanges(weights, pairs):
    ranked = []
    for a, b in pairs:
        loss = min(weights[a][b] + weights[c][d] -
                   max(weights[a][c] + weights[b][d], weights[a][d] + weights[b][c])
                   for c, d in pairs if (a, b) != (c, d))
        assert loss >= 0
        ranked.append([loss, [a, b]])
    return sorted(ranked, key=lambda row: (-row[0], row[1]))


def choices(values):
    independent = max(range(len(PRIORS)), key=values.__getitem__)
    adaptive = max(range(len(MENU)), key=values.__getitem__)
    return {"separate": independent, "adaptive": adaptive}


def selection_folds(panel_rows):
    rows = [histograms([row], [phase], [PREFIX]) for row, phase in panel_rows]
    return [Fold(combine([row for n, row in enumerate(rows) if n != hold]), row)
            for hold, row in enumerate(rows)]


def select():
    began = perf_counter()
    seal = read(RESULTS / "primary_selection_seal.json")
    pick_path, train_path = (BULK / f"primary_{name}.json" for name in ("selection", "training"))
    assert sha(pick_path) == seal["selection_sha256"] and sha(train_path) == seal["training_sha256"]
    selected = {row["id"]: row for row in read(pick_path)}
    selections = {}
    for packet in read(train_path):
        token, training = packet["id"], packet["panels"]
        pick = selected[token]
        if pick["status"] != "complete":
            continue
        mask, pairs = pick["start_mask"], pick["matching"]
        phase = origins(mask, OFFSET)
        fitted = selection_folds(zip(training, phase))
        paired = partners(pairs)
        scores = [fsum(fold.evaluate(paired, weight, prior) for fold in fitted) for weight, prior in MENU]
        weights, digest = matrices(training, PHASES, LABELS, PREFIX, OFFSET, cpu() + 75)
        assert digest == pick["weights_sha256"]
        selections[token] = {"training": scores, "choices": choices(scores),
                             "ranking": exchanges(weights[mask], pairs)}
    path = BULK / "calibration_selection.json"
    store(path, selections)
    store(RESULTS / "calibration_selection_seal.json",
          {"selection_sha256": sha(path), "primary_train_sha256": sha(train_path),
           "primary_pick_sha256": sha(pick_path), "tickets": len(selections), "seconds": perf_counter() - began})


def score():
    began = perf_counter()
    local = read(RESULTS / "calibration_selection_seal.json")
    primary = read(RESULTS / "primary_score_seal.json")
    choices_path = BULK / "calibration_selection.json"
    train_path, test_path, pick_path = (BULK / f"primary_{name}.json"
                                       for name in ("training", "holdout", "selection"))
    assert sha(choices_path) == local["selection_sha256"]
    assert sha(train_path) == local["primary_train_sha256"]
    assert sha(test_path) == primary["holdout_sha256"]
    assert sha(pick_path) == local["primary_pick_sha256"] == primary["selection_sha256"]
    train = {r["id"]: r["panels"] for r in read(train_path)}
    test = {r["id"]: r["panels"] for r in read(test_path)}
    picks = {r["id"]: r for r in read(pick_path)}
    rows = {}
    for token, fit in read(choices_path).items():
        decision = picks[token]
        phases = origins(decision["start_mask"], OFFSET)
        training = histograms(train[token], phases, [PREFIX] * len(phases))
        held = histograms(test[token], phases, list(map(cut, LENGTHS)))
        fold = Fold(training, held)
        paired = partners(decision["matching"])
        rows[token] = {method: fold.evaluate(paired, *MENU[index]) for method, index in fit["choices"].items()}
    path = RESULTS / "calibration_scores.json"
    store(path, rows)
    store(RESULTS / "calibration_score_seal.json", {"scores_sha256": sha(path),
          "selection_sha256": sha(choices_path), "heldout_sha256": sha(test_path), "seconds": perf_counter() - began})


def weighted_factors(train, test, pairs, w, a):
    factors = Counter()
    for pair in pairs:
        for r, p in (pair, pair[::-1]):
            n = sum(train[r].values()) * 8 + w * sum(train[p].values()) + LABELS * a
            for glyph, count in test[r].items():
                factors[train[r][glyph] * 8 + w * train[p][glyph] + a] += count
                factors[n] -= count
    return factors


def replay_folds(train, origins_by_panel):
    panels = [phase_counts([row], [phase], [PREFIX], PHASES) for row, phase in zip(train, origins_by_panel)]
    for held in range(len(panels)):
        bank = [Counter() for _ in range(PHASES)]
        for idx, stored in enumerate(panels):
            if idx != held:
                for phase, counts in enumerate(stored):
                    bank[phase].update(counts)
        yield bank, panels[held]


def independent_exchange(weights, pairs):
    baseline = sum(weights[a][b] for a, b in pairs)
    pending = {}
    for a, b in pairs:
        highest = None
        for c, d in pairs:
            if [a, b] == [c, d]:
                continue
            others = [edge for edge in pairs if edge != [a, b] and edge != [c, d]]
            outcomes = [others + [[a, c], [b, d]], others + [[a, d], [b, c]]]
            best = max(sum(weights[i][j] for i, j in match) for match in outcomes)
            highest = best if highest is None else max(highest, best)
        pending[(a, b)] = baseline - highest
    return [[pending[edge], list(edge)] for edge in sorted(pending, key=lambda pair: (-pending[pair], pair))]


def predict_contributions(training, heldout, pairs, actual):
    bins = defaultdict(lambda: {"cells": 0, "gain": 0.0})
    for pair in pairs:
        is_right = tuple(pair) in actual
        for r, p in (pair, pair[::-1]):
            n = sum(training[r].values())
            m = sum(training[p].values())
            for glyph, count in heldout[r].items():
                here, there = training[r][glyph], training[p][glyph]
                code = f"{int(is_right)}{int(here > 0)}{int(there > 0)}"
                bins[code]["cells"] += count
                bins[code]["gain"] += count * log((1 + here + there) * (n + LABELS) /
                                                  ((1 + here) * (n + m + LABELS)))
    return bins


def audit():
    began = perf_counter()
    train, test, picks, primary = graded_rows("primary", OFFSET)
    seal = read(RESULTS / "calibration_score_seal.json")
    selection = BULK / "calibration_selection.json"
    score = RESULTS / "calibration_scores.json"
    assert sha(selection) == seal["selection_sha256"]
    assert sha(score) == seal["scores_sha256"]
    assert sha(BULK / "primary_holdout.json") == seal["heldout_sha256"]
    results = read(score)
    selections = read(selection)
    rows, seen = [], set()
    for case in read(BULK / "primary_answers.json"):
        if case["status"] != "complete":
            continue
        truth = set(map(tuple, case["pairing"]))
        for arm, token in case["tickets"].items():
            if token not in selections:
                continue
            seen.add(token)
            sealed = selections[token]
            pick = picks[token]
            origins_by_panel = origins(pick["start_mask"], OFFSET)
            pairs = pick["matching"]
            folds = list(replay_folds(train[token], origins_by_panel))
            fit_scores = [fsum(log_value(weighted_factors(fit, held, pairs, w, a)) for fit, held in folds)
                          for w, a in MENU]
            assert choices(fit_scores) == sealed["choices"]
            training_error = max(abs(a - b) for a, b in zip(fit_scores, sealed["training"]))
            assert training_error < 1e-10
            weights = literal_weights(train[token], origins_by_panel, [PREFIX] * len(LENGTHS), PHASES, LABELS)
            ranks = independent_exchange(weights, pairs)
            assert ranks == sealed["ranking"]
            fitted = phase_counts(train[token], origins_by_panel, [PREFIX] * len(LENGTHS), PHASES)
            heldout = phase_counts(test[token], origins_by_panel, list(map(cut, LENGTHS)), PHASES)
            oracle = {method: log_value(weighted_factors(fitted, heldout, pairs, *MENU[index]))
                      for method, index in sealed["choices"].items()}
            heldout_error = max(abs(value - results[token][name]) for name, value in oracle.items())
            assert heldout_error < 1e-10
            contributions = predict_contributions(fitted, heldout, pairs, truth)
            check = fsum(row["gain"] for row in contributions.values())
            assert abs(check - (primary[token]["log_probabilities"][1] - primary[token]["log_probabilities"][0])) < 1e-10
            cells = sum(map(len, test[token]))
            assert cells == sum(row["cells"] for row in contributions.values()) == primary[token]["heldout"]
            rows.append({"language": case["language"], "index": case["index"], "arm": arm, "heldout": cells,
                         "adapted": (oracle["adaptive"] - oracle["separate"]) / cells, "original": check / cells,
                         "top12_correct": sum(tuple(pair) in truth for _, pair in ranks[:12]),
                         "all_correct": sum(tuple(pair) in truth for pair in pairs), "bins": contributions,
                         "menu_error": training_error, "heldout_error": heldout_error,
                         "adaptive_w8_a8": MENU[sealed["choices"]["adaptive"]],
                         "separate_a8": MENU[sealed["choices"]["separate"]][1]})
    assert seen == results.keys() == selections.keys()
    summary = {}
    for lang in ("EN", "FI"):
        for arm in ("plant", "euler"):
            cohort = [r for r in rows if r["language"] == lang and r["arm"] == arm]
            bins = defaultdict(lambda: {"cells": 0, "gain": 0.0})
            for row in cohort:
                for key, measure in row["bins"].items():
                    bins[key]["cells"] += measure["cells"]
                    bins[key]["gain"] += measure["gain"]
            summary[f"{lang}_{arm}"] = {"tickets": len(cohort),
                "mean_adaptive_gain": mean(r["adapted"] for r in cohort),
                "mean_original_gain": mean(r["original"] for r in cohort),
                "top12_precision": mean(r["top12_correct"] / 12 for r in cohort),
                "all_precision": mean(r["all_correct"] / 17 for r in cohort),
                "nonzero_pooling_weight": sum(r["adaptive_w8_a8"][0] > 0 for r in cohort),
                "bins": dict(bins)}
    store(RESULTS / "calibration_audit.json",
          {"summary": summary, "rows": rows, "seconds": perf_counter() - began})
    print(summary)


if __name__ == "__main__":
    {"select": select, "score": score, "audit": audit}[sys.argv[1]]()
