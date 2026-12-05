"""Diagnose held-out gains in matched charts with no equal shifts."""

from replay import (deck_rows, graded_rows, independent_books, log_value, origins, phase_counts,
                    rng, sum_counters)
from calibrate import MENU, choices, replay_folds, selection_folds, weighted_factors

from collections import Counter
from itertools import combinations
from math import fsum, log
from statistics import mean, median
import sys
from time import perf_counter

from dose350 import Fold, partners
from predictor import histograms
from protocol import BULK, LABELS, LENGTHS, OFFSET, PHASES, PREFIX, RESULTS, cut, read, sha, store

NAMESPACE = "W376|shape"
ARMS = ("paired", "neighbor", "distinct")


def original_choices():
    seal = read(RESULTS / "distinct_selection_seal.json")
    training = BULK / "distinct_training.json"
    choice_path = BULK / "distinct_selection.json"
    assert sha(training) == seal["training_sha256"]
    assert sha(choice_path) == seal["selection_sha256"]
    return ({row["id"]: row["panels"] for row in read(training)},
            {row["id"]: row for row in read(choice_path)})


def select():
    began = perf_counter()
    training, selected = original_choices()
    choices_by_packet = {}
    for token, fit in training.items():
        decision = selected[token]
        if decision["status"] != "complete":
            continue
        coordinates = origins(decision["start_mask"], OFFSET)
        paired = partners(decision["matching"])
        folds = selection_folds(zip(fit, coordinates))
        scores = [fsum(fold.evaluate(paired, w, a) for fold in folds) for w, a in MENU]
        choices_by_packet[token] = {"training": scores, "chosen": choices(scores)}
    out = BULK / "shape_selection.json"
    store(out, choices_by_packet)
    store(RESULTS / "shape_selection_seal.json",
          {"sha256": sha(out), "primary_choice_sha256": sha(BULK / "distinct_selection.json"),
           "training_sha256": sha(BULK / "distinct_training.json"), "seconds": perf_counter() - began})


def score():
    began = perf_counter()
    training, picked = original_choices()
    path = BULK / "shape_selection.json"
    secret = BULK / "distinct_holdout.json"
    seal = read(RESULTS / "shape_selection_seal.json")
    assert sha(path) == seal["sha256"]
    assert sha(secret) == read(RESULTS / "distinct_score_seal.json")["holdout_sha256"]
    menu = read(path)
    answer = {}
    for row in read(secret):
        token = row["id"]
        if token not in menu:
            continue
        decision = picked[token]
        phases = origins(decision["start_mask"], OFFSET)
        counts = histograms(training[token], phases, [PREFIX] * len(phases))
        untouched = histograms(row["panels"], phases, list(map(cut, LENGTHS)))
        fold = Fold(counts, untouched)
        companion = partners(decision["matching"])
        answer[token] = {method: fold.evaluate(companion, *MENU[index])
                         for method, index in menu[token]["chosen"].items()}
    assert answer.keys() == menu.keys()
    destination = RESULTS / "shape_scores.json"
    store(destination, answer)
    store(RESULTS / "shape_score_seal.json", {"scores_sha256": sha(destination),
          "selection_sha256": sha(path), "holdout_sha256": sha(secret), "seconds": perf_counter() - began})


def projected(frequencies, shifts, glyph_order, real_origins, fitted_origins, bounds):
    matrices = [[0] * LABELS for _ in range(PHASES)]
    for phase in range(PHASES):
        exposures = Counter()
        for (lower, upper), true_start, inferred_start in zip(bounds, real_origins, fitted_origins):
            first = lower + (phase + 1 - inferred_start - lower) % PHASES
            if first < upper:
                exposed = (upper - 1 - first) // PHASES + 1
                exposures[(first - 1 + true_start) % PHASES] += exposed
        for true_phase, count in exposures.items():
            shift = shifts[true_phase]
            row = matrices[phase]
            for rank, hits in frequencies.items():
                row[glyph_order[(rank + shift) % LABELS]] += count * hits
    return matrices


def projection_replay(ranks, turns, naming, starts, guesses, bounds):
    decks = deck_rows(turns, naming)
    rows = [Counter() for _ in range(PHASES)]
    amount = [0] * PHASES
    for (lo, hi), normal, fitted in zip(bounds, starts, guesses):
        for position in range(lo, hi):
            r = (position - 1 + fitted) % PHASES
            true_row = decks[(position - 1 + normal) % PHASES]
            for symbol, count in ranks.items():
                rows[r][true_row[symbol]] += count
            amount[r] += 1
    return [[row[c] for c in range(LABELS)] for row in rows], amount


def js_direct(p, q):
    mixture = [(a + b) / 2 for a, b in zip(p, q)]
    return fsum(x * log(x / m) / 2 for distribution in (p, q)
                for x, m in zip(distribution, mixture) if x)


def entropy(values):
    return -fsum(p * log(p) for p in values if p)


def js_replay(p, q):
    return entropy((x + y) / 2 for x, y in zip(p, q)) - (entropy(p) + entropy(q)) / 2


def frequency_check(frequencies, bounds, case, arm, fitted_mask):
    args = (frequencies, case["shifts"][arm], case["glyph_order"], origins(case["mask"], OFFSET),
            origins(fitted_mask, OFFSET), bounds)
    sample = projected(*args)
    alternate, amounts = projection_replay(*args)
    assert sample == alternate
    totals = [sum(row) for row in sample]
    assert [n * sum(frequencies.values()) for n in amounts] == totals
    assert all(totals)
    return [[count / total for count in row] for row, total in zip(sample, totals)], amounts


def comparison_menu(lang, index):
    for choice in range(39):
        order = list(range(PHASES))
        rng(NAMESPACE, lang, index, choice).shuffle(order)
        yield list(zip(order[::2], order[1::2]))


def predicted_gain(state, exposure, counts, pairs, labels):
    total = sum(exposure)
    expected = []
    for left, right in pairs:
        for r, p in ((left, right), (right, left)):
            before, additional = sum(counts[r].values()), sum(counts[p].values())
            expected.append(exposure[r] * fsum(prob * log(
                (counts[r][glyph] + counts[p][glyph] + 1) * (before + labels) /
                ((counts[r][glyph] + 1) * (before + additional + labels)))
                for glyph, prob in enumerate(state[r]) if prob))
    return fsum(expected) / total


def analyze_ticket(token, train, test, pick, actual, tuned, seal, case, arm, frequency):
    mask, pairs = pick["start_mask"], pick["matching"]
    coordinates = origins(mask, OFFSET)
    folds = list(replay_folds(train, coordinates))
    metrics = [fsum(log_value(weighted_factors(fit, held, pairs, w, a)) for fit, held in folds)
               for w, a in MENU]
    assert choices(metrics) == seal["chosen"]
    assert max(abs(a - b) for a, b in zip(metrics, seal["training"])) < 1e-10
    bank = phase_counts(train, coordinates, [PREFIX] * len(LENGTHS), PHASES)
    heldout = phase_counts(test, coordinates, list(map(cut, LENGTHS)), PHASES)
    independent = {kind: log_value(weighted_factors(bank, heldout, pairs, *MENU[index]))
                   for kind, index in seal["chosen"].items()}
    assert max(abs(number - tuned[kind]) for kind, number in independent.items()) < 1e-10

    before, _ = frequency_check(frequency, [(PREFIX, cut(n)) for n in LENGTHS], case, arm, mask)
    after, exposure = frequency_check(frequency, [(cut(n), n) for n in LENGTHS], case, arm, mask)
    edge = {}
    for a, b in combinations(range(PHASES), 2):
        divergence = js_direct(before[a], before[b])
        assert abs(divergence - js_replay(before[a], before[b])) < 1e-12
        edge[a, b] = divergence
    def grouping(matching):
        return mean(edge[min(a, b), max(a, b)] for a, b in matching)
    selected_shape = grouping(pairs)
    random_shapes = [grouping(m) for m in comparison_menu(case["language"], case["index"])]
    cells = sum(map(len, test))
    assert sum(exposure) == actual["heldout"] == cells
    expected = predicted_gain(after, exposure, bank, pairs, LABELS)
    actual_gain = (actual["log_probabilities"][1] - actual["log_probabilities"][0]) / cells
    return {"ticket": token, "original_gain": actual_gain,
            "tuned_gain": (independent["adaptive"] - independent["separate"]) / cells,
            "expected_gain": expected, "shape": selected_shape, "mean_random_shape": mean(random_shapes),
            "rank": 1 + sum(value <= selected_shape + 1e-12 for value in random_shapes),
            "tuned_pooling_w8": MENU[seal["chosen"]["adaptive"]][0]}


def audit():
    began = perf_counter()
    train, test, picks, actual = graded_rows("distinct", OFFSET)
    choices_path = BULK / "shape_selection.json"
    score_path = RESULTS / "shape_scores.json"
    seal = read(RESULTS / "shape_score_seal.json")
    assert sha(choices_path) == seal["selection_sha256"]
    assert sha(score_path) == seal["scores_sha256"]
    assert sha(BULK / "distinct_holdout.json") == seal["holdout_sha256"]
    sealed_choices, tuned = read(choices_path), read(score_path)
    frequencies = {lang: sum_counters(Counter(rune) for rune in independent_books(lang)[37:44])
                   for lang in ("EN", "FI")}
    outcomes = []
    used = set()
    for case in read(BULK / "distinct_answers.json"):
        if case["status"] != "complete":
            continue
        lang = case["language"]
        for arm, token in case["tickets"].items():
            if token not in sealed_choices:
                continue
            used.add(token)
            row = analyze_ticket(token, train[token], test[token], picks[token], actual[token],
                                 tuned[token], sealed_choices[token], case, arm, frequencies[lang])
            row.update(language=lang, arm=arm, index=case["index"])
            outcomes.append(row)
    assert used == sealed_choices.keys() == tuned.keys()
    summary = {}
    for arm in ARMS:
        for lang in frequencies:
            cohort = [row for row in outcomes if (row["arm"], row["language"]) == (arm, lang)]
            summary[f"{lang}_{arm}"] = {"complete": len(cohort),
                "original": mean(r["original_gain"] for r in cohort),
                "tuned": mean(r["tuned_gain"] for r in cohort),
                "projected": mean(r["expected_gain"] for r in cohort),
                "shape_mean": mean(r["shape"] for r in cohort),
                "random_shape_mean": mean(r["mean_random_shape"] for r in cohort),
                "ranks_top_two": sum(r["rank"] <= 2 for r in cohort),
                "median_rank": median(r["rank"] for r in cohort),
                "positive_pooling_weight": sum(r["tuned_pooling_w8"] > 0 for r in cohort)}
    store(RESULTS / "shape_audit.json",
          {"summary": summary, "rows": outcomes, "seconds": perf_counter() - began,
           "frequency_source_lengths": {lang: sum(f.values()) for lang, f in frequencies.items()}})
    print(summary)


if __name__ == "__main__":
    {"select": select, "score": score, "audit": audit}[sys.argv[1]]()
