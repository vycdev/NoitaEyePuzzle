"""Independent physical parse and literal count-table replay for W195."""

import argparse
import csv
import json
import math
import time
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np


OUT = Path("results/work/W195")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
EDGES = (0, 28, 56, 83)
LOG = tuple(math.log(i) for i in range(1, 2001))
TERM = tuple(i * log for i, log in enumerate(LOG))
LOG_FACTORIAL = tuple(math.lgamma(i + 1) for i in range(len(LOG)))
TOL = 1e-10
AUDIT_NULLS = (0, 17, 53, 97, 131, 173, 211, 263, 317, 398)


def rotation(start):
    return tuple(range(start, 28)) + tuple(range(start))


def third_ranks(start, omit):
    return tuple(rank for rank in rotation(start) if rank != omit)


def literal_mapping(setting):
    second, third, omit = setting
    return rotation(0) + rotation(second) + third_ranks(third, omit)


FULL_THIRD = {(start, omit): third_ranks(start, omit) for start, omit in product(range(28), repeat=2)}


def physical_words():
    messages = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    with Path("data/derived/trigrams.csv").open(newline="") as handle:
        rows_csv = list(csv.DictReader(handle))
    words = []
    seen = 0
    for name in NAMES:
        rows = messages[name]["rows"]
        consumed = []
        raw = []
        for r in range(0, len(rows), 2):
            top, bottom = rows[r:r + 2]
            for c in range(0, len(top), 3):
                coordinates = [[(r, c), (r, c + 1), (r + 1, c)],
                               [(r + 1, c + 2), (r + 1, c + 1), (r, c + 2)]]
                for direction, sites in zip(("up", "down"), coordinates, strict=True):
                    if all(j >= len(rows[i]) for i, j in sites):
                        continue
                    digits = "".join(str(rows[i][j]) for i, j in sites)
                    value = int(digits, 5)
                    entry = rows_csv[seen]
                    assert entry["message"] == name and int(entry["index"]) == len(raw)
                    assert entry["digits_base5"] == digits and int(entry["value"]) == value
                    assert entry["type"] == direction and int(entry["row_pair"]) == r // 2
                    raw.append(value)
                    consumed.extend(sites)
                    seen += 1
        assert len(set(consumed)) == len(consumed) == sum(map(len, rows))
        assert raw == messages[name]["values"]
        words.append(raw)
    assert seen == len(rows_csv)
    return words


def count_tables(words):
    return [[histogram[glyph] for glyph in range(83)] for histogram in map(Counter, words)]


def training_counts(panels):
    return [sum(counts) for counts in zip(*panels[:6], strict=True)]


def literal_score_pair(counts, second):
    pairs = counts[:28].copy()
    for rank, count in zip(rotation(second), counts[28:56], strict=True):
        pairs[rank] += count
    return pairs


def literal_full_scores(counts, posterior=False):
    total = sum(counts) + 28
    last_n = sum(counts[56:])
    if posterior:
        terms = LOG_FACTORIAL
        first_two_penalty = LOG_FACTORIAL[total - 1 - last_n] - LOG_FACTORIAL[27]
        last_penalty = [LOG_FACTORIAL[total - 2 - c] - LOG_FACTORIAL[total - 2 - c - last_n]
                        for c in range(max(counts[:28]) + max(counts[28:56]) + 1)]
    else:
        terms = TERM
        first_two_penalty = (total - 28 - last_n) * LOG[total - 1]
        last_penalty = [last_n * LOG[total - 2 - c] for c in range(max(counts) * 2 + 1)]
    scores = {}
    for second in range(28):
        pairs = literal_score_pair(counts, second)
        for (start, omit), ranks in FULL_THIRD.items():
            likelihood = math.fsum(terms[pairs[r] + c] for r, c in zip(ranks, counts[56:]))
            likelihood += terms[pairs[omit]]
            scores[second, start, omit] = likelihood - first_two_penalty - last_penalty[pairs[omit]]
    return scores


def literal_weights(counts, mapping):
    weights = [1] * 28
    for glyph, rank in enumerate(mapping):
        weights[rank] += counts[glyph]
    return weights


def exact_likelihood(counts, setting, posterior=False):
    weights = literal_weights(counts, literal_mapping(setting))
    total = sum(weights)
    last_n = sum(counts[56:])
    if posterior:
        free = [weight for r, weight in enumerate(weights) if r != setting[2]]
        h = weights[setting[2]] - 1
        n12 = sum(counts[:56])
        beta_ratio = Fraction(math.factorial(h) * math.factorial(n12 - h + 26) * 27,
                              math.factorial(n12 + 27))
        dirichlet_ratio = Fraction(math.factorial(26) * math.prod(math.factorial(w - 1) for w in free),
                                   math.factorial(sum(free) - 1))
        return beta_ratio * dirichlet_ratio
    numerator = math.prod(weight ** (weight - 1) for weight in weights)
    denominator = total ** (sum(counts) - last_n) * (total - weights[setting[2]]) ** last_n
    return Fraction(numerator, denominator)


def literal_winners(counts, scores, posterior=False):
    biggest = max(scores.values())
    near = [setting for setting, ll in scores.items() if ll >= biggest - 1e-8]
    exacts = {setting: exact_likelihood(counts, setting, posterior) for setting in near}
    largest = max(exacts.values())
    exact_winners = sorted(setting for setting, score in exacts.items() if score == largest)
    assert exact_winners == sorted(setting for setting, ll in scores.items() if ll >= biggest - TOL)
    return exact_winners


def literal_predictive_gains(panels, setting, posterior=False):
    counts = training_counts(panels)
    mapping = literal_mapping(setting)
    weights = literal_weights(counts, mapping)
    result = []
    for observed in panels[6:]:
        contributions = []
        for left, right in zip(EDGES[:-1], EDGES[1:], strict=True):
            normal_pooled = sum(weights[mapping[glyph]] for glyph in range(left, right))
            normal_separate = (right - left) + sum(counts[left:right])
            if posterior and left < 56:
                w = weights[setting[2]]
                omitted = Fraction(w, sum(counts[:56]) + 28)
                others = normal_pooled - w
            for glyph in range(left, right):
                rank = mapping[glyph]
                if posterior and left < 56:
                    probability = (omitted if rank == setting[2]
                                   else (1 - omitted) * Fraction(weights[rank], others))
                else:
                    probability = Fraction(weights[rank], normal_pooled)
                ratio = probability * Fraction(normal_separate, counts[glyph] + 1)
                contributions.append(observed[glyph] * math.log(ratio))
        result.append(math.fsum(contributions))
    return result


def inverse_permutations(global_charts=False, stage=1, case=0):
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([19520261203, stage, case])))
    chart_count = 1 if global_charts else 9
    banks = []
    for low, high in zip(EDGES[:-1], EDGES[1:], strict=True):
        size = high - low
        indices = np.broadcast_to(np.arange(size), (399, chart_count, size))
        banks.append(np.argsort(rng.permuted(indices, axis=-1), axis=-1) + low)
    return np.concatenate(banks, axis=-1).tolist()


def assert_gains(panels, receipt, posterior=False):
    gains = literal_predictive_gains(panels, receipt["setting"], posterior)
    differences = [abs(a - b) for a, b in zip(gains, receipt["panel_gains"], strict=True)]
    biggest = max(*differences, abs(math.fsum(gains) - receipt["gain"]))
    assert biggest < TOL
    return biggest, gains


def audit_eye(global_charts=False):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    prefix = "chart_" if global_charts else ""
    receipt = json.loads((OUT / f"{prefix}eye.json").read_text())
    full_words = physical_words()
    words = [raw[25:] for raw in full_words]
    panels = count_tables(words)
    assert panels == receipt["panels"]
    training = training_counts(panels)
    all_train = literal_full_scores(training)
    winners = literal_winners(training, all_train)
    observed = receipt["selected"]
    assert list(winners[0]) == observed["setting"]
    assert [list(tie) for tie in winners] == observed["ties"]
    assert abs(all_train[winners[0]] - observed["train_log_likelihood"]) < TOL

    unaligned = observed["unaligned"]
    zero_train = {setting: all_train[setting] for setting in product((0,), (0,), range(28))}
    zero_winners = literal_winners(training, zero_train)
    assert [tie[2] for tie in zero_winners] == unaligned["tied_omissions"]
    assert abs(zero_train[zero_winners[0]] - unaligned["train_log_likelihood"]) < TOL
    biggest_error, actual_gains = assert_gains(panels, observed)
    biggest_error = max(biggest_error, assert_gains(
        panels, {**unaligned, "setting": [0, 0, unaligned["omission"]]})[0])

    null_audits = []
    all_gains = []
    permutations_by_null = inverse_permutations(global_charts, stage=5 if global_charts else 1)
    for index, (permutations, reference) in enumerate(
        zip(permutations_by_null, receipt["references"], strict=True)
    ):
        remapped = []
        charts = permutations * 9 if global_charts else permutations
        for raw, mapping in zip(full_words, charts, strict=True):
            assert sorted(mapping) == list(range(83))
            protection = [mapping[glyph] for glyph in raw[24:]]
            assert all(a != b for a, b in zip(protection, protection[1:]))
            assert [sum(g >= edge for edge in (28, 56)) for g in protection] == [
                sum(g >= edge for edge in (28, 56)) for g in raw[24:]
            ]
            remapped.append(protection[1:])
        control = count_tables(remapped)
        error, gains = assert_gains(control, reference)
        biggest_error = max(biggest_error, error)
        all_gains.append(math.fsum(gains))
        if index in AUDIT_NULLS:
            train = training_counts(control)
            scores = literal_full_scores(train)
            tied = literal_winners(train, scores)
            assert list(tied[0]) == reference["setting"]
            err = abs(scores[tied[0]] - reference["train_log_likelihood"])
            assert err < TOL
            null_audits.append({"index": index, "setting": list(tied[0]), "training_error": err,
                                "exact_ties": [list(setting) for setting in tied]})

    hits = sum(gain >= math.fsum(actual_gains) - TOL for gain in all_gains)
    assert hits == receipt["decision"]["upper_hits"]
    assert (1 + hits) / 400 == receipt["decision"]["tail"]
    assert sum(gain > TOL for gain in actual_gains) == receipt["decision"]["positive_panels"]
    result = {
        "physical_trigrams": sum(map(len, full_words)), "physical_cells": 3 * sum(map(len, full_words)),
        "suffix_lengths": list(map(len, words)), "exact_eye_winners": winners,
        "exact_unaligned_winners": zero_winners, "null_maxima": null_audits,
        "literal_menu_entries": (1 + len(null_audits)) * 28 ** 3,
        "independent_predictive_scores": 3 * (2 + len(all_gains)), "upper_hits": hits,
        "maximum_heldout_abs_error": biggest_error, "wall_seconds": time.perf_counter() - wall0,
        "cpu_seconds": time.process_time() - cpu0,
    }
    (OUT / f"{prefix}audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result), flush=True)


def check_synthetic():
    import screen

    settings = list(product(range(28), repeat=3))
    expected = np.array([literal_mapping(setting) for setting in settings])
    assert np.array_equal(expected, screen.rank_map(np.array(settings)))
    assert len({tuple(row) for row in expected}) == 21168
    assert len(set(FULL_THIRD.values())) == 756
    for (start, omitted), shortened in FULL_THIRD.items():
        assert len(shortened) == 27 and set(shortened) == set(range(28)) - {omitted}
        assert len([r for r in range(28) if FULL_THIRD[r, omitted] == shortened]) == (
            2 if start in (omitted, (omitted + 1) % 28) else 1)

    rng = np.random.default_rng(19520261203)
    packets = rng.poisson(.9, (4, 9, 83)).astype(np.int16)
    packets[0, :6, 56:] = 0
    panels = screen.select(packets, capture_ties=True, unaligned=True)
    all_train = packets[:, :6].sum(axis=1, dtype=np.int16)
    vector_scores = screen.train_scores(all_train).reshape(4, -1)
    error = 0.
    for posterior in (False, True):
        if posterior:
            panels = screen.select(packets, capture_ties=True, posterior=True)
            vector_scores = screen.train_scores(all_train, posterior=True).reshape(4, -1)
        for i, (packet, observed) in enumerate(zip(packets, panels, strict=True)):
            packet = packet.tolist()
            train = training_counts(packet)
            scores = literal_full_scores(train, posterior)
            error = max(error, float(np.max(np.abs(vector_scores[i] - [scores[s] for s in settings]))))
            winners = literal_winners(train, scores, posterior)
            assert observed["ties"] == [list(winner) for winner in winners]
            assert_gains(packet, observed, posterior)
    assert error < TOL
    print(f"Compared 21,952 maps, 175,616 training scores and eight complete selections. Max error {error:.3g}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("synthetic", "eye", "chart-eye"))
    args = parser.parse_args()
    if args.stage == "synthetic":
        check_synthetic()
    else:
        audit_eye(global_charts=args.stage == "chart-eye")
