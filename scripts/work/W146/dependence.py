"""Stationary dependence controls and high-precision sparse-power profiles for W146."""

import argparse
import hashlib
import itertools
import math
import time
from datetime import timedelta
from fractions import Fraction

import numpy as np

import audit
import frequency as main
from power_grid import wilson


COHORT = 192
SPARSE_COHORT = 8192
LIMIT = 1200
TRIPLES = ((0, 2, 4), (1, 3, 5), (6, 7, 8))
SPANS = ((4, 30), (44, 70))
SUPPORT = (1, 2, 4, 8)
MASS = (.015, .030, .045, .060, .075, .090)


def cross_body(sizes, predecessors, stage, case, fixed_count):
    base_rng = main.rng_for(510, case)
    innovations = [base_rng.integers(main.K - 1, size=n) for n in sizes]
    if fixed_count is None:
        charts = [np.arange(main.K)] * len(sizes)
    else:
        rng = main.rng_for(stage, case)
        free = rng.permutation(main.K)[fixed_count:]
        charts = []
        for _ in sizes:
            chart = np.arange(main.K)
            chart[free] = rng.permutation(free)
            charts.append(chart)
        for group in TRIPLES:
            for a, b in SPANS:
                common = rng.integers(main.K - 1, size=b - a)
                for i in group:
                    innovations[i][a:b] = common
    output = []
    for jumps, chart, previous in zip(innovations, charts, predecessors, strict=True):
        canonical_previous = int(np.flatnonzero(chart == previous)[0])
        trajectory = []
        for rank in jumps:
            canonical_previous = int(rank + (rank >= canonical_previous))
            trajectory.append(canonical_previous)
        word = chart[trajectory]
        # Independent rank-of-the-chosen-label route, including the prefix join.
        predecessor_path = np.r_[previous, word[:-1]]
        inverse = np.argsort(chart)
        back = inverse[word] - (inverse[word] > inverse[predecessor_path])
        assert np.array_equal(back, jumps)
        assert np.all(word != predecessor_path)
        output.append(word.astype(np.uint8))
    return tuple(output)


def lag_two(sizes, predecessors, stage, case, q):
    rng = main.rng_for(stage, case)
    output = []
    for n, previous in zip(sizes, predecessors, strict=True):
        word = np.empty(n, dtype=np.uint8)
        first = int(rng.integers(main.K - 1))
        word[0] = first + (first >= previous)
        ranks = rng.integers(main.K - 2, size=n - 1)
        copies = rng.random(n - 1) < q
        for t, (rank, repeat) in enumerate(zip(ranks, copies, strict=True), 1):
            older = previous if t == 1 else int(word[t-2])
            recent = int(word[t-1])
            bottom, top = sorted((older, recent))
            candidate = rank + (rank >= bottom)
            candidate += candidate >= top
            word[t] = older if repeat else candidate
        assert audit.allowed(word.tolist(), previous)
        old = np.r_[previous, word[:-2]]
        recent = word[:-1]
        assert np.array_equal(old == word[1:], copies)
        implied = word[1:] - (word[1:] > old) - (word[1:] > recent)
        assert np.array_equal(implied[~copies], ranks[~copies])
        output.append(word)
    return tuple(output)


def exact_second_order_checks():
    count = 0
    for alphabet in range(3, 9):
        for q in (Fraction(1, alphabet-1), Fraction(1, 20), Fraction(3, 20), Fraction(3, 10)):
            incoming = {}
            for older, recent in itertools.permutations(range(alphabet), 2):
                allowed = set(range(alphabet)) - {older, recent}
                assert len(allowed) == alphabet - 2
                for out in allowed | {older}:
                    transition = q if out == older else (1 - q) / (alphabet - 2)
                    incoming[recent, out] = incoming.get((recent, out), 0) + transition
                    count += 1
            assert len(incoming) == alphabet * (alphabet - 1)
            assert set(incoming.values()) == {Fraction(1)}
    return count


def sparse_packet(sizes, predecessors, mass, support, rng, draws):
    charts = rng.permuted(np.broadcast_to(np.arange(main.K, dtype=np.uint8), (draws, main.K)), axis=1)
    theta = np.full(main.K, (1 - mass) / main.K)
    theta[:support] += mass / support
    draws_index = np.arange(draws)[:, None]
    output = []
    for n, predecessor in zip(sizes, predecessors, strict=True):
        previous = np.argmax(charts == predecessor, axis=1)
        canonical = main.emission_words(np.broadcast_to(theta, (n, main.K)), previous, draws, rng)
        word = charts[draws_index, canonical]
        assert np.all(main.legal(word, predecessor))
        output.append(word)
    return tuple(output)


def mean_dispersion(sizes, predecessors):
    """E[sum (counts-n/K)^2/(n/K)] under the exact uniform no-double chain."""
    mean = np.zeros(main.K)
    variance = np.zeros(main.K)
    alpha = -1 / (main.K - 1)
    targets = np.arange(main.K)
    for n, predecessor in zip(sizes, predecessors, strict=True):
        for t in range(1, n+1):
            p = 1 / main.K + ((targets == predecessor) - 1 / main.K) * alpha ** t
            mean += p
            tau = alpha * (1 - alpha ** (n - t)) / (1 - alpha)
            variance += p * (1 - p) * (1 + 2 * tau)
    n = sum(sizes)
    expected = n / main.K
    return float((variance + (mean - expected) ** 2).sum() / expected)


def test_moment():
    # Exhaustive 4-label, 2+3 suffixes with different boundaries.
    alphabet = 4
    starts = (0, 1)
    lengths = (2, 3)
    words = [[word for word in itertools.product(range(alphabet), repeat=n) if audit.allowed(word, start)]
             for n, start in zip(lengths, starts)]
    raw = []
    target = Fraction(sum(lengths), alphabet)
    for pair in itertools.product(*words):
        counts = np.bincount(np.concatenate(pair), minlength=alphabet).tolist()
        raw.append(sum((c - target) ** 2 / target for c in counts))
    alpha = Fraction(-1, alphabet - 1)
    target_probability = Fraction(1, alphabet)
    expectation = 0
    for label in range(alphabet):
        mu = 0
        var = 0
        for start, n in zip(starts, lengths):
            for t in range(1, n+1):
                p = target_probability + (int(label == start) - target_probability) * alpha ** t
                mu += p
                var += p * (1 - p) * (1 + 2 * sum(alpha ** h for h in range(1, n-t+1)))
        expectation += (var + (mu - target) ** 2) / target
    assert expectation == sum(raw) / len(raw)
    return {"enumerated_packets": len(raw), "exact_mean": str(expectation)}


def test_sparse_chart():
    # Demanding unequal weights, all charts and fixed physical predecessors.
    exact_prob = [Fraction(1, 2), Fraction(5, 18), Fraction(1, 6), Fraction(1, 18)]
    entries = 0
    maximum = 0
    for chart in itertools.permutations(range(4)):
        physical = [exact_prob[chart.index(g)] for g in range(4)]
        for p in range(4):
            previous = chart.index(p)
            law = audit.exhaustive_word_law([physical] * 4, p)
            canonical = audit.exhaustive_word_law([exact_prob] * 4, previous)
            for word, mass in canonical.items():
                assert law[tuple(chart[k] for k in word)] == mass
            rng = main.rng_for(580, entries)
            output = main.emission_words(np.array([exact_prob] * 4, dtype=float),
                                         np.array([previous] * 8), 8, rng)
            observed = [tuple(chart[k] for k in w) for w in output]
            assert all(w in law for w in observed)
            entries += len(law)
            weights = main.continuation_weights(np.array([exact_prob] * 4, dtype=float))
            for word, mass in canonical.items():
                implied = 1.0
                state = previous
                for t, glyph in enumerate(word):
                    implied *= weights[t, glyph] / (1 - weights[t, state])
                    state = glyph
                maximum = max(maximum, abs(implied - float(mass)))
    assert maximum < 1e-12
    return {"mapped_exact_path_probabilities": entries, "most_error": maximum}


def sparse_profile(predecessors, sizes, uniform_scores, deadline):
    started = time.perf_counter()
    expectation = mean_dispersion(sizes, predecessors)
    simulated_mean = float(uniform_scores[:, 1, 0].mean())
    se = float(uniform_scores[:, 1, 0].std(ddof=1) / math.sqrt(len(uniform_scores)))
    assert abs(simulated_mean - expectation) < 4 * se
    cache = main.RESULTS / "sparse_profile.json"
    receipt = {"reference_stages": (1,), "cohort": SPARSE_COHORT, "cells": [],
               "uniform_mean_exact_and_sample": [expectation, simulated_mean], "uniform_mean_se": se,
               "moment_toy": test_moment(), "chart_toy": test_sparse_chart()}
    n_full = sum(sizes)
    n_even = sum(sizes[i] for i in main.GROUPS[2])
    n_odd = n_full - n_even
    count_denom = np.array([n_full, n_odd, n_even]) / main.K
    count_thresholds = np.arange(1, 1 + max(map(int, count_denom)) + 40)[:, None]
    z = (count_thresholds - count_denom) / np.sqrt(count_denom * (1 - 1 / main.K))
    medians = np.median(uniform_scores[:, :, 1:], axis=0)
    full_hits = main.upper_counts(uniform_scores[:, 0, 0][:, None], z[:, 0])
    receipt["max_label_count_threshold_full_odd_even"] = [
        int(count_thresholds[np.flatnonzero((1 + full_hits) / 1000 <= .0125)[0], 0]),
        *[int(count_thresholds[np.flatnonzero(z[:, i] > medians[0, i-1])[0], 0]) for i in (1, 2)],
    ]
    reference_sorted = np.sort(uniform_scores[:, :, 0], axis=0)
    for case, (support, mass) in enumerate(itertools.product(SUPPORT, MASS)):
        if time.perf_counter() >= deadline:
            break
        begin = time.perf_counter()
        packet = sparse_packet(sizes, predecessors, mass, support, main.rng_for(550 + case), SPARSE_COHORT)
        counts = main.body_counts(packet)
        stats = main.pooled_stats(counts)
        check_counts = counts.sum(axis=1).max(axis=1)
        group_peaks = np.stack((check_counts, *(counts[:, group].sum(axis=1).max(axis=1)
                               for group in main.GROUPS[1:])), axis=1)
        items = []
        for i in range(2):
            values = stats[:, i, 0]
            thresholds = values - 1e-10 * np.maximum(1, np.abs(values))
            hits = 999 - np.searchsorted(reference_sorted[:, i], thresholds, side="left")
            passes = ((1 + hits) / 1000 <= .0125) & np.all(stats[:, i, 1:] > medians[i], axis=1)
            if i == 0:
                assert np.array_equal(passes, np.all(
                    group_peaks >= receipt["max_label_count_threshold_full_odd_even"], axis=1))
            for j in range(4):
                counter = [audit.Counter(words[j].tolist()) for words in packet]
                independent = [audit.pooled_independent(counter, group) for group in main.GROUPS]
                assert np.allclose(stats[j], np.array(independent).T, rtol=0, atol=1e-10)
            count = int(passes.sum())
            items.append({"endpoint": main.ENDPOINTS[i], "passes": count, "wilson_95": wilson(count, SPARSE_COHORT)})
        receipt["cells"].append({"support": support, "mass": mass, "stage": 550 + case, "methods": items,
                                 "runtime_seconds": time.perf_counter() - begin})
        receipt["runtime_seconds"] = time.perf_counter() - started
        main.write_json(cache, receipt)


def dependence_cohorts(predecessors, sizes, uniform_scores, deadline, shard):
    started = time.perf_counter()
    receipt = {"cohort": COHORT, "cells": [], "stationary_transition_checks": exact_second_order_checks()}
    targets = [(510, "cross", None), (520, "lag_two", 1 / 82)]
    targets += [(511 + i, "cross", labels) for i, labels in enumerate((0, 21, 42, 83))]
    targets += [(521 + i, "lag_two", q) for i, q in enumerate((.05, .15, .30))]
    for stage, arm, parameter in targets[shard::2]:
        if time.perf_counter() >= deadline:
            break
        begin = time.perf_counter()
        decisions = []
        raw_holm = []
        split_indicators = []
        realized = []
        maximum_attempts = 0
        cap = None
        for case in range(COHORT):
            if time.perf_counter() >= deadline:
                break
            if arm == "cross":
                packet = cross_body(sizes, predecessors, stage, case, parameter)
                metrics = [np.count_nonzero(packet[i][a:b] == packet[j][a:b])
                           for g in TRIPLES for i, j in itertools.combinations(g, 2) for a, b in SPANS]
                exposure = sum(metrics) / (18 * 26)
            else:
                packet = lag_two(sizes, predecessors, stage, case, parameter)
                exposure = (sum(np.count_nonzero(w[2:] == w[:-2]) for w in packet)
                            / sum(n - 2 for n in sizes))
            try:
                trial = main.evaluate(packet, predecessors, uniform_scores,
                                      main.rng_for(stage + 100, case), main.rng_for(stage + 200, case))
            except TimeoutError:
                cap = case
                break
            realized.append(exposure)
            decisions.append(trial["survives"])
            raw_holm.append(trial["holm"])
            split_indicators.append(trial["both_splits_above"])
            maximum_attempts = max(maximum_attempts, max(trial["permutation_proposals"]))

        if not decisions:
            break
        n = len(decisions)
        passes = np.asarray(decisions).sum(axis=0).tolist()
        intervals = [wilson(p, n) for p in passes]
        bulk = main.GENERATED / f"dependence_{stage}.npz"
        np.savez_compressed(bulk, passes=decisions, holm=raw_holm, split_above=split_indicators, exposure=realized)
        details = {
            "stage": stage, "arm": arm, "parameter": parameter, "cases": n,
            "passes": passes, "wilson_95": intervals,
            "confound": [p / n >= .2 and interval[0] > .12 and n == COHORT
                         for p, interval in zip(passes, intervals, strict=True)],
            "mean_exposure": float(np.mean(realized)), "maximum_attempts": maximum_attempts,
            "permutation_cap_case": cap, "runtime_seconds": time.perf_counter() - begin,
            "cache": {"bytes": bulk.stat().st_size, "sha256": hashlib.sha256(bulk.read_bytes()).hexdigest()},
        }
        receipt["cells"].append(details)
        receipt["runtime_seconds"] = time.perf_counter() - started
        main.write_json(main.RESULTS / f"dependence_{shard}.json", receipt)
        print(f"stage {stage} {arm} {parameter}: {n} cases in {details['runtime_seconds']:.2f}s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shard", type=int, choices=(0, 1))
    args = parser.parse_args()
    start = time.perf_counter()
    predecessors, suffixes = main.read_csv()
    sizes = tuple(map(len, suffixes))
    uniform = np.full(main.K, 1 / main.K)
    packets = main.emission_packet((uniform,) * 9, sizes, predecessors, main.REPLICATES, main.rng_for(1))
    uniform_scores = main.pooled_stats(main.body_counts(packets))
    if args.shard == 0:
        sparse_profile(predecessors, sizes, uniform_scores, start + LIMIT)
    dependence_cohorts(predecessors, sizes, uniform_scores, start + LIMIT, args.shard)
    print(f"follow-up elapsed {timedelta(seconds=time.perf_counter() - start)}", flush=True)
