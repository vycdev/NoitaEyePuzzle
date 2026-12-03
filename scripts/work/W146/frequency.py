"""Preregistered W146 frequency screen. Run from the repository root."""

import argparse
import csv
import hashlib
import itertools
import json
import time
from pathlib import Path

import numpy as np


NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
K = 83
TRIM = 24
BINS = 10
REPLICATES = 999
COHORT = 64
SEED = 14620261203
GROUPS = (tuple(range(9)), (0, 2, 4, 6, 8), (1, 3, 5, 7))
PAIRS = tuple(itertools.combinations(range(9), 2))
PAIR_GROUPS = tuple(
    tuple(i for i, (a, b) in enumerate(PAIRS) if a in group and b in group)
    for group in GROUPS
)
ENDPOINTS = ("max_label", "dispersion", "max_pair", "drift")
RESULTS = Path("results/work/W146")
GENERATED = Path("generated/work_W146")


def rng_for(stage, case=0):
    return np.random.default_rng(np.random.SeedSequence([SEED, stage, case]))


def read_csv():
    trigrams = {name: [] for name in NAMES}
    with Path("data/derived/trigrams.csv").open(newline="") as handle:
        for glyph in csv.DictReader(handle):
            values = trigrams[glyph["message"]]
            assert int(glyph["index"]) == len(values)
            values.append(int(glyph["value"]))
    sequences = tuple(np.asarray(trigrams[name], dtype=np.uint8) for name in NAMES)
    assert all(np.max(seq) < K for seq in sequences)
    bodies = tuple(seq[1:] for seq in sequences)
    assert all(np.all(body[1:] != body[:-1]) for body in bodies)
    assert tuple(map(len, bodies)) == LENGTHS
    return tuple(int(body[TRIM - 1]) for body in bodies), tuple(body[TRIM:] for body in bodies)


def continuation_weights(probabilities):
    """Row t weights for the current label, before excluding its predecessor."""
    probabilities = np.asarray(probabilities, dtype=np.float64)
    weights = np.empty_like(probabilities)
    tail = np.ones(probabilities.shape[1])
    for t in range(len(probabilities) - 1, -1, -1):
        weighted = probabilities[t] * tail
        weights[t] = weighted / weighted.sum()
        tail = 1 - weights[t]
    return weights


def emission_words(probabilities, predecessor, draws, rng):
    weights = continuation_weights(probabilities)
    words = np.empty((draws, len(weights)), dtype=np.uint8)
    uniforms = rng.random((len(weights), draws))
    previous = np.full(draws, predecessor, dtype=np.uint8)
    for t, row in enumerate(weights):
        cdf = np.r_[0.0, np.cumsum(row)]
        first = cdf[previous]
        removed = row[previous]
        targets = uniforms[t] * (cdf[-1] - removed)
        targets += removed * (targets >= first)
        chosen = np.searchsorted(cdf[1:], targets, side="right")
        if np.any((chosen == previous) | (chosen >= len(row))):
            raise ArithmeticError("conditional sampling crossed an excluded interval")
        words[:, t] = chosen
        previous = words[:, t]
    return words


def emission_packet(laws, sizes, predecessors, draws, rng):
    paths = []
    for law, n, predecessor in zip(laws, sizes, predecessors, strict=True):
        weights = np.broadcast_to(law, (n, K))
        paths.append(emission_words(weights, predecessor, draws, rng))
    return tuple(paths)


def legal(packets, predecessor):
    return (packets[:, 0] != predecessor) & np.all(packets[:, 1:] != packets[:, :-1], axis=1)


def permutation_words(word, predecessor, draws, rng, factor=256):
    """Independent uniform conditioning by rejection, with a bound on proposals."""
    count = 0
    attempts = 0
    output = np.empty((draws, len(word)), dtype=np.uint8)
    while count < draws and attempts < factor * draws:
        batch = min(factor * draws - attempts, max(32, 2 * (draws - count)), 4096)
        candidates = rng.permuted(np.broadcast_to(word, (batch, len(word))), axis=1)
        accepted = candidates[legal(candidates, predecessor)][:draws - count]
        output[count:count + len(accepted)] = accepted
        count += len(accepted)
        attempts += batch
    if count != draws:
        raise TimeoutError(f"permutation cap: {count}/{draws} words in {attempts} proposals")
    return output, attempts


def permutation_packet(packet, predecessors, draws, rng):
    permuted = tuple(
        permutation_words(word, predecessor, draws, rng)
        for word, predecessor in zip(packet, predecessors, strict=True)
    )
    return tuple(words for words, _ in permuted), tuple(attempts for _, attempts in permuted)


def label_counts(words, alphabet=K):
    offsets = alphabet * np.arange(len(words))[:, None]
    return np.bincount((words + offsets).ravel(), minlength=len(words) * alphabet).reshape(-1, alphabet)


def body_counts(packet):
    return np.stack([label_counts(words) for words in packet], axis=1)


def fits(counts):
    pooled = counts.sum(axis=1)
    return (pooled + 0.5) / (pooled.sum(axis=1, keepdims=True) + K / 2)


def pooled_stats(counts):
    out = []
    for group in GROUPS:
        pooled = counts[:, group, :].sum(axis=1)
        expected = pooled.sum(axis=1) / K
        difference = pooled - expected[:, None]
        out.append(np.stack((
            difference.max(axis=1) / np.sqrt(expected * (1 - 1 / K)),
            (difference ** 2).sum(axis=1) / expected,
        ), axis=1))
    return np.stack(out, axis=2)


def pair_columns(left, right):
    """Algebraic two-row Pearson in each common-support column."""
    left_size = left.sum(axis=-1, keepdims=True)
    right_size = right.sum(axis=-1, keepdims=True)
    combined = left + right
    denom = left_size * right_size * np.maximum(combined, 1)
    return (right_size * left - left_size * right) ** 2 / denom


def pair_details(counts):
    a, b = np.asarray(PAIRS).T
    return pair_columns(counts[:, a], counts[:, b]).sum(axis=2)


def pair_stats(values):
    return np.stack([values[:, indices].max(axis=1) for indices in PAIR_GROUPS], axis=1)


def drift_details(packet, counts):
    body_scores = []
    for i, words in enumerate(packet):
        n = words.shape[1]
        edges = [b * n // BINS for b in range(BINS + 1)]
        total = counts[:, i, :]
        details = []
        for lo, hi in itertools.pairwise(edges):
            width = hi - lo
            observed = label_counts(words[:, lo:hi])
            details.append((((n * observed - width * total) ** 2)
                            / (n * width * np.maximum(1, total))).sum(axis=1))
        body_scores.append(np.stack(details, axis=1))
    return np.stack(body_scores, axis=1)


def drift_stats(values):
    by_body = values.sum(axis=2)
    return np.stack([by_body[:, group].sum(axis=1) for group in GROUPS], axis=1)


def observed_stats(packet):
    packet = tuple(word[None, :] for word in packet)
    counts = body_counts(packet)
    pairs = pair_details(counts)
    bins = drift_details(packet, counts)
    return np.vstack((
        pooled_stats(counts)[0], pair_stats(pairs)[0], drift_stats(bins)[0],
    )), counts[0], pairs[0], bins[0]


def upper_counts(reference, observed):
    threshold = observed - 1e-10 * np.maximum(1, np.abs(observed))
    return np.count_nonzero(reference >= threshold, axis=0)


def holm(tails):
    order = np.argsort(tails, kind="stable")
    adjusted = np.empty_like(tails)
    adjusted[order] = np.minimum(1, np.maximum.accumulate(tails[order] * np.arange(len(order), 0, -1)))
    return adjusted


def compare(observed, references):
    tails_count = upper_counts(references[:, :, 0], observed[:, 0])
    tails = (1 + tails_count) / (1 + len(references))
    corrected = holm(tails)
    medians = np.median(references, axis=0)
    split_above = observed[:, 1:] > medians[:, 1:]
    return {
        "stats": observed.tolist(),
        "null_medians": medians.tolist(),
        "null_full_quantiles_025_95_975": np.quantile(
            references[:, :, 0], [0.025, 0.95, 0.975], axis=0).T.tolist(),
        "tail_hits": tails_count.tolist(),
        "p": tails.tolist(),
        "holm": corrected.tolist(),
        "both_splits_above": np.all(split_above, axis=1).tolist(),
        "survives": ((corrected <= 0.05) & np.all(split_above, axis=1)).tolist(),
    }


def evaluate(packet, predecessors, uniform_scores, fit_rng, permutation_rng, capture=False):
    lengths = tuple(map(len, packet))
    summary, counts, pairs, bins = observed_stats(packet)
    theta = fits(counts[None])[0]
    fitted_packet = emission_packet((theta,) * 9, lengths, predecessors, REPLICATES, fit_rng)
    fitted_counts = body_counts(fitted_packet)
    estimates = fits(fitted_counts)
    assert np.allclose(estimates.sum(axis=1), 1)
    pair_scores = pair_stats(pair_details(fitted_counts))
    shuffled_packet, attempts = permutation_packet(packet, predecessors, REPLICATES, permutation_rng)
    shuffle_counts = body_counts(shuffled_packet)
    assert np.all(shuffle_counts == counts)
    drift_scores = drift_stats(drift_details(shuffled_packet, shuffle_counts))
    references = np.concatenate((uniform_scores, pair_scores[:, None], drift_scores[:, None]), axis=1)
    outcome = compare(summary, references)
    outcome["permutation_proposals"] = attempts
    outcome["fitted_probability_range"] = [float(estimates.min()), float(estimates.max())]
    if capture:
        outcome.update({
            "counts": counts.tolist(),
            "observed_pooled_fit": theta.tolist(),
            "pair_scores": dict(zip(("/".join((SHORT_NAMES[a], SHORT_NAMES[b])) for a, b in PAIRS),
                                    pairs.tolist(), strict=True)),
            "drift_bins": bins.tolist(),
        })
        return outcome, (fitted_packet, shuffled_packet, estimates, references)
    return outcome


def bank_laws(rng, tv):
    labels = rng.permutation(K)
    positive = np.ones(K)
    negative = np.ones(K)
    delta = tv * K / (K - 1)
    positive[labels[:41]] += delta
    positive[labels[41:82]] -= delta
    negative[labels[:41]] -= delta
    negative[labels[41:82]] += delta
    return positive / K, negative / K


def balanced_assignment(rng):
    group_a = set(rng.choice(GROUPS[1], 2, replace=False)) | set(rng.choice(GROUPS[2], 2, replace=False))
    return tuple(int(i not in group_a) for i in GROUPS[0])


def plant_packet(arm, sizes, predecessors, rng, effect=None):
    if arm == "sparse":
        effect = 0.06 if effect is None else effect
        theta = np.full(K, (1 - effect) / K)
        theta[rng.choice(K, 2, replace=False)] += effect / 2
        laws = [theta] * 9
    elif arm == "uniform":
        laws = [np.full(K, 1 / K)] * 9
    else:
        effect = 0.30 if effect is None else effect
        bank = bank_laws(rng, effect)
        if arm == "stable_bank":
            laws = [bank[0]] * 9
        else:
            assert arm in ("between", "within")
            ordering = balanced_assignment(rng)
            laws = [bank[index] for index in ordering]
            if arm == "within":
                laws = [np.vstack((
                    np.broadcast_to(bank[index], (n // 2, K)),
                    np.broadcast_to(bank[1 - index], (n - n // 2, K)),
                )) for n, index in zip(sizes, ordering, strict=True)]
    return tuple(words[0] for words in emission_packet(laws, sizes, predecessors, 1, rng))


def write_json(path, payload):
    path.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")


def primary():
    started = time.perf_counter()
    predecessors, eye = read_csv()
    sizes = tuple(map(len, eye))
    uniform = np.full(K, 1 / K)
    u_packets = emission_packet((uniform,) * 9, sizes, predecessors, REPLICATES, rng_for(1))
    uniform_scores = pooled_stats(body_counts(u_packets))
    result, (fitted, shuffled, estimates, references) = evaluate(
        eye, predecessors, uniform_scores, rng_for(2), rng_for(3), capture=True)
    arrays = {
        f"{arm}_{i}": words
        for arm, packet in (("uniform", u_packets), ("fitted", fitted), ("shuffled", shuffled))
        for i, words in enumerate(packet)
    }
    cache = GENERATED / "primary_nulls.npz"
    np.savez_compressed(cache, **arrays, fitted_refits=estimates, references=references)
    result.update({
        "seed": SEED,
        "rng_stages": {"uniform": 1, "pooled": 2, "permutation": 3},
        "endpoints": ENDPOINTS,
        "replicates_per_arm": REPLICATES,
        "suffix_lengths": sizes,
        "predecessors": predecessors,
        "null_cache": {"bytes": cache.stat().st_size, "sha256": hashlib.sha256(cache.read_bytes()).hexdigest()},
        "runtime_seconds": time.perf_counter() - started,
    })
    write_json(RESULTS / "primary.json", result)


def power(arm):
    started = time.perf_counter()
    predecessors, eye = read_csv()
    sizes = tuple(map(len, eye))
    uniform = np.full(K, 1 / K)
    u_packets = emission_packet((uniform,) * 9, sizes, predecessors, REPLICATES, rng_for(1))
    scores = pooled_stats(body_counts(u_packets))
    stage = {"sparse": 10, "between": 20, "within": 30, "uniform": 40, "stable_bank": 50}[arm]
    cases = []
    for case in range(COHORT):
        sample = plant_packet(arm, sizes, predecessors, rng_for(stage, case))
        cases.append(evaluate(sample, predecessors, scores, rng_for(stage + 1, case), rng_for(stage + 2, case)))
    write_json(RESULTS / f"power_{arm}.json", {
        "arm": arm, "seed": SEED, "rng_stages": (1, stage, stage + 1, stage + 2),
        "cases": cases, "runtime_seconds": time.perf_counter() - started,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", choices=("primary", "sparse", "between", "within", "uniform", "stable_bank"))
    args = parser.parse_args()
    if args.run == "primary":
        primary()
    else:
        power(args.run)
