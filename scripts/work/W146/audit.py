"""Small-state exact checks and independent physical-route replay for W146."""

import argparse
import csv
import hashlib
import itertools
import json
import math
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import median

import numpy as np
from scipy.stats import kstest

import frequency as main


RESULTS = Path("results/work/W146")
GENERATED = Path("generated/work_W146")
GROUPS = (tuple(range(9)), tuple(range(0, 9, 2)), tuple(range(1, 9, 2)))
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
PAIRS = tuple(itertools.combinations(range(9), 2))


def allowed(word, previous):
    return not any(x == y for x, y in zip((previous, *word), word))


def pair_reallocations(left, right, starts, draws, rng, factor=512):
    """Uniform labeled-occurrence allocations, rejected at either illegal word."""
    n = len(left)
    combined = np.r_[left, right]
    total = len(combined)
    accepted = []
    accepted_count = 0
    proposed = 0
    while accepted_count < draws and proposed < factor * draws:
        batch = min(factor * draws - proposed, max(32, 2 * (draws - accepted_count)), 4096)
        seq = rng.permuted(np.broadcast_to(combined, (batch, total)), axis=1)
        legal_left = (seq[:, 0] != starts[0]) & np.all(seq[:, 1:n] != seq[:, :n-1], axis=1)
        legal_right = (seq[:, n] != starts[1]) & np.all(seq[:, n+1:] != seq[:, n:-1], axis=1)
        new = seq[legal_left & legal_right][:draws - accepted_count]
        accepted.append(new)
        accepted_count += len(new)
        proposed += batch
    if accepted_count != draws:
        raise TimeoutError(f"pair permutation cap: {accepted_count}/{draws} in {proposed}")
    packet = np.concatenate(accepted)
    return (packet[:, :n], packet[:, n:]), proposed


def exhaustive_word_law(probs, start):
    law = {}
    for word in itertools.product(range(len(probs[0])), repeat=len(probs)):
        if allowed(word, start):
            law[word] = math.prod(row[label] for row, label in zip(probs, word, strict=True))
    denominator = sum(law.values())
    return {word: mass / denominator for word, mass in law.items()}


def conditional_sets(left, right, starts):
    """Count exactly by choosing a set of indices before ordering each side."""
    pool = left + right
    n = len(left)
    all_masks = set(range(len(pool)))
    allocations = Counter()
    for chosen in itertools.combinations(range(len(pool)), n):
        other = all_masks.difference(chosen)
        allocations[tuple(sorted(pool[i] for i in chosen))] += 1
        assert len(other) == len(right)
    all_counts = Counter(pool)
    accepted = Counter()
    for sample, frequency in allocations.items():
        complement = tuple(sorted((all_counts - Counter(sample)).elements()))
        index_factor = math.prod(math.factorial(k) for k in Counter(sample).values())
        index_factor *= math.prod(math.factorial(k) for k in Counter(complement).values())
        left_words = [word for word in set(itertools.permutations(sample)) if allowed(word, starts[0])]
        right_words = [word for word in set(itertools.permutations(complement)) if allowed(word, starts[1])]
        for first, second in itertools.product(left_words, right_words):
            accepted[first, second] += frequency * index_factor
    assert len(set(accepted.values())) == 1
    assert np.prod([math.factorial(k) for k in all_counts.values()]) == next(iter(accepted.values()))
    return accepted


def pearson_pair(left, right, exact=False):
    """Direct observed-minus-expected two-row Pearson from Counter inputs."""
    a, b = sum(left.values()), sum(right.values())
    total = a + b
    if exact:
        return sum(
            (Fraction(left[k]) - Fraction(c * a, total)) ** 2 / Fraction(c * a, total)
            + (Fraction(right[k]) - Fraction(c * b, total)) ** 2 / Fraction(c * b, total)
            for k, c in (left + right).items()
        )
    return math.fsum(
        (left[k] - c * a / total) ** 2 / (c * a / total)
        + (right[k] - c * b / total) ** 2 / (c * b / total)
        for k, c in (left + right).items()
    )


def pit_scores(values, law, rng):
    """Randomized discrete uniform ranks for an exact finite reference law."""
    intervals = {}
    endpoint = 0
    for value, mass in sorted(law.items()):
        intervals[value] = (float(endpoint), float(mass))
        endpoint += mass
    assert endpoint == 1
    return [intervals[value][0] + u * intervals[value][1] for value, u in zip(values, rng.random(len(values)))]


def tiny_fixtures():
    started = time.perf_counter()
    score_distributions = []
    all_pit = [[], [], []]
    path_checks = [0, 0]
    pair_support = 0
    shuffle_support = 0
    max_error = 0
    same_multiset_weight_checks = 0
    proposals = [0, 0]
    for case in range(100):
        rng = main.rng_for(100, case)
        k = 2 + case % 3
        lengths = tuple(map(int, rng.integers(2, 5, size=2)))
        starts = tuple(map(int, rng.integers(k, size=2)))
        weights = rng.integers(1, 7, size=k).tolist()
        probabilities = [[Fraction(w, sum(weights)) for w in weights]]
        group = [exhaustive_word_law(probabilities * n, s) for n, s in zip(lengths, starts)]
        witnesses = tuple(tuple(words)[rng.integers(len(words))] for words in group)

        # Compare backward weights to an exact independent path measure for both
        # shared categorical weights and a varying law across the midpoint.
        for n, previous in zip(lengths, starts):
            row_sets = [probabilities * n, []]
            for t in range(n):
                weights_t = weights if t < n // 2 else weights[::-1]
                row_sets[1].append([Fraction(w, sum(weights_t)) for w in weights_t])
            for i, rows in enumerate(row_sets):
                exact = exhaustive_word_law(rows, previous)
                rows = np.array(rows, dtype=float)
                backward = main.continuation_weights(rows)
                for word, mass in exact.items():
                    implied = 1.0
                    pred = previous
                    for w, row in zip(word, backward):
                        implied *= row[w] / (1 - row[pred])
                        pred = w
                    max_error = max(max_error, abs(implied - float(mass)))
                    path_checks[i] += 1
                if i == 1:
                    sampled = main.emission_words(rows, previous, 128, rng)
                    all_pit[0].extend(pit_scores([tuple(map(int, word)) for word in sampled], exact, rng))

        pool = Counter(witnesses[0] + witnesses[1])
        brute = {}
        for left, right in itertools.product(*group):
            if Counter(left + right) == pool:
                brute[left, right] = group[0][left] * group[1][right]
        assert len(set(brute.values())) == 1
        same_multiset_weight_checks += len(brute)
        set_law = conditional_sets(*witnesses, starts)
        assert set(brute) == set(set_law)
        pair_support += len(set_law)

        def score(words):
            return pearson_pair(Counter(words[0]), Counter(words[1]), exact=True)

        distribution = Counter(map(score, set_law))
        assert distribution == Counter(map(score, brute))
        score_distributions.append({"fixture": case, "alphabet": k, "lengths": lengths,
                                    "score_support": len(distribution), "word_pair_support": len(set_law)})
        sample_pair, attempts = pair_reallocations(
            np.asarray(witnesses[0], dtype=np.uint8), np.asarray(witnesses[1], dtype=np.uint8), starts, 128, rng)
        proposals[0] += attempts
        observed = [score(tuple(tuple(map(int, row)) for row in pair)) for pair in zip(*sample_pair)]
        score_law = {value: Fraction(count, len(set_law)) for value, count in distribution.items()}
        all_pit[1].extend(pit_scores(observed, score_law, rng))

        for word, s, law in zip(witnesses, starts, group):
            legal_words = {candidate for candidate in law if Counter(candidate) == Counter(word)}
            enumerated = {p for p in set(itertools.permutations(word)) if allowed(p, s)}
            assert legal_words == enumerated
            shuffle_support += len(legal_words)
            distribution = dict.fromkeys(legal_words, Fraction(1, len(legal_words)))
            sampled, attempts = main.permutation_words(np.asarray(word, dtype=np.uint8), s, 128, rng)
            proposals[1] += attempts
            all_pit[2].extend(pit_scores([tuple(map(int, row)) for row in sampled], distribution, rng))

    assert max_error < 1e-12
    ks = [kstest(values, "uniform") for values in all_pit]
    assert all(result.pvalue >= .001 for result in ks)
    main.write_json(RESULTS / "tiny_audit.json", {
        "fixtures": score_distributions, "path_probability_checks_shared_and_midpoint": path_checks,
        "max_path_probability_error": max_error, "same_multiset_weight_checks": same_multiset_weight_checks,
        "exact_two_body_support_checks": pair_support, "fixed_body_word_support_checks": shuffle_support,
        "proposal_totals_pair_and_body": proposals,
        "sampler_randomized_rank_audits": dict(zip(
            ("midpoint", "pair_allocation", "fixed_body"),
            ({"ranks": len(values), "KS_d": ks[i].statistic, "KS_p": ks[i].pvalue}
             for i, values in enumerate(all_pit)), strict=True)),
        "runtime_seconds": time.perf_counter() - started,
    })


def physical_suffixes():
    sys.path.insert(0, str(Path("scripts").resolve()))
    import corpus

    raw = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    physical = {}
    for name in NAMES:
        body = raw[name]
        rows = body["rows"]
        cells = {(i, j): digit for i, row in enumerate(rows) for j, digit in enumerate(row)}
        decoded = []
        for r in range(0, len(rows), 2):
            for col in range(0, max(len(rows[r]), len(rows[r + 1])), 3):
                for offsets in (((0, 0), (0, 1), (1, 0)), ((1, 2), (1, 1), (0, 2))):
                    points = [(r + dy, col + dx) for dy, dx in offsets]
                    if any(point in cells for point in points):
                        decoded.append(int("".join(str(cells.pop(point)) for point in points), 5))
        assert not cells
        assert decoded == [int(tri["value"]) for tri in corpus.triangles(rows)] == body["values"]
        assert allowed(decoded[2:], decoded[1])
        physical[name] = decoded
    with Path("data/derived/trigrams.csv").open(newline="") as handle:
        csv_rows = list(csv.DictReader(handle))
    expected = [(name, i, value) for name, seq in physical.items() for i, value in enumerate(seq)]
    assert expected == [(row["message"], int(row["index"]), int(row["value"])) for row in csv_rows]
    return tuple(seq[24] for seq in physical.values()), tuple(tuple(seq[25:]) for seq in physical.values())


def dispersed(counts, n, exact=False):
    if exact:
        return sum(Fraction((83 * counts[g] - n) ** 2, 83 * n) for g in range(83))
    expected = n / 83
    return math.fsum((counts[g] - expected) ** 2 for g in range(83)) / expected


def pooled_independent(counts, group, exact=False):
    pool = sum((counts[i] for i in group), Counter())
    n = sum(pool.values())
    maximum = (max(pool.values()) - n / 83) / math.sqrt(n * 82 / 83 ** 2)
    return maximum, dispersed(pool, n, exact)


def body_bins(word, totals, exact=False):
    n = len(word)
    # Index formula inverse to bin edges, instead of contiguous slicing.
    cells = [Counter() for _ in range(10)]
    for i, label in enumerate(word):
        cells[((i + 1) * 10 - 1) // n][int(label)] += 1
    scores = []
    for observed in cells:
        width = sum(observed.values())
        if exact:
            mean = {k: Fraction(c * width, n) for k, c in totals.items()}
            scores.append(sum((observed[k] - value) ** 2 / value for k, value in mean.items()))
        else:
            mean = {k: c * width / n for k, c in totals.items()}
            scores.append(math.fsum((observed[k] - value) ** 2 / value for k, value in mean.items()))
    return scores


def group_peaks(pairs):
    return [max(score for (a, b), score in pairs.items() if a in group and b in group) for group in GROUPS]


def group_drift(drift):
    return [sum(sum(drift[i]) for i in group) for group in GROUPS]


def physical_audit():
    started = time.perf_counter()
    predecessors, suffixes = physical_suffixes()
    saved = json.loads((RESULTS / "primary.json").read_text())
    cache = GENERATED / "primary_nulls.npz"
    assert hashlib.sha256(cache.read_bytes()).hexdigest() == saved["null_cache"]["sha256"]
    assert list(predecessors) == saved["predecessors"]
    counts = [Counter(seq) for seq in suffixes]
    n = sum(map(len, suffixes))
    assert saved["counts"] == [[counter[k] for k in range(83)] for counter in counts]
    fit = sum(counts, Counter())
    assert np.max(np.abs(np.array([float(Fraction(2 * fit[k] + 1, 2 * n + 83)) for k in range(83)])
                         - saved["observed_pooled_fit"])) < 1e-15
    pairs = {(a, b): pearson_pair(counts[a], counts[b], exact=True) for a, b in PAIRS}
    bins = [body_bins(word, counter, exact=True) for word, counter in zip(suffixes, counts)]
    pooled = list(zip(*(pooled_independent(counts, group, exact=True) for group in GROUPS)))
    observed = np.asarray([*pooled, group_peaks(pairs), group_drift(bins)], dtype=float)
    assert np.max(np.abs(observed - saved["stats"])) < 1e-10
    assert np.max(np.abs(np.array(list(map(float, pairs.values()))) - list(saved["pair_scores"].values()))) < 1e-10
    assert np.max(np.abs(np.asarray(bins, dtype=float) - saved["drift_bins"])) < 1e-10
    refs = []
    max_fit_error = 0
    with np.load(cache) as data:
        uniform = [data[f"uniform_{i}"] for i in range(9)]
        fitted = [data[f"fitted_{i}"] for i in range(9)]
        shuffled = [data[f"shuffled_{i}"] for i in range(9)]
        estimates = data["fitted_refits"]
        for code, arrays in (("uniform", uniform), ("fitted", fitted), ("shuffled", shuffled)):
            for idx, batch in enumerate(arrays):
                assert batch.shape == (999, len(suffixes[idx])), code
                assert all(allowed(row.tolist(), predecessors[idx]) for row in batch), (code, idx)
                if code == "shuffled":
                    assert all(Counter(row) == counts[idx] for row in batch), (code, idx)

        for sample in range(999):
            u_counts = [Counter(words[sample]) for words in uniform]
            f_counts = [Counter(words[sample]) for words in fitted]
            pooled_columns = list(zip(*(pooled_independent(u_counts, group) for group in GROUPS)))
            f_pairs = {(a, b): pearson_pair(f_counts[a], f_counts[b]) for a, b in PAIRS}
            packet = sum(f_counts, Counter())
            expected_fit = [(2 * packet[k] + 1) / (2 * n + 83) for k in range(83)]
            max_fit_error = max(max_fit_error, max(abs(row - entry) for row, entry in zip(
                estimates[sample], expected_fit)))
            drift = [body_bins(words[sample], counter) for words, counter in zip(shuffled, counts)]
            refs.append([*pooled_columns, group_peaks(f_pairs), group_drift(drift)])
        max_ref_error = np.max(np.abs(np.array(refs) - data["references"]))
    assert max_ref_error < 1e-10 and max_fit_error < 1e-15

    audit_stats = np.asarray(refs).transpose(1, 2, 0)
    hits = [sum(bool(value >= obs[0] - 1e-10 * max(1, abs(obs[0]))) for value in bank[0])
            for bank, obs in zip(audit_stats, observed)]
    medians = [[median(split) for split in bank] for bank in audit_stats]
    assert np.max(np.abs(np.array(medians) - saved["null_medians"])) < 1e-10
    assert hits == saved["tail_hits"]
    fractions = [Fraction(h + 1, 1000) for h in hits]
    adjusted = [Fraction(0)] * 4
    last = Fraction(0)
    for position, i in enumerate(sorted(range(4), key=fractions.__getitem__)):
        last = min(Fraction(1), max(last, fractions[i] * (4 - position)))
        adjusted[i] = last
    assert np.allclose(list(map(float, adjusted)), saved["holm"], rtol=0, atol=1e-15)
    replicated = [all(value > m for value, m in zip(obs[1:], bank[1:]))
                  for obs, bank in zip(observed, medians)]
    assert replicated == saved["both_splits_above"]
    assert [r and adj <= Fraction(1, 20) for r, adj in zip(replicated, adjusted)] == saved["survives"]
    main.write_json(RESULTS / "physical_audit.json", {
        "physical_eye_cells": 3 * (n + 9 * 25), "all_trigrams": n + 9 * 25,
        "scored_suffix_trigrams": n, "checked_null_suffix_trigrams": n * 3 * 999,
        "exact_observed_pearson_dispersion": str(pooled[1][0]),
        "score_cells": 12 * 999, "refit_probability_cells": 83 * 999,
        "max_score_error": float(max_ref_error), "max_refit_error": max_fit_error,
        "tail_hits": hits, "holm": list(map(float, adjusted)), "both_splits_above": replicated,
        "runtime_seconds": time.perf_counter() - started,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", choices=("tiny", "physical"))
    args = parser.parse_args()
    if args.run == "tiny":
        tiny_fixtures()
    else:
        physical_audit()
