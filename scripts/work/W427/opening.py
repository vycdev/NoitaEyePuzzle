"""Preserve the 24-glyph W146 opening and calibrate the original three scores."""

import argparse
import json
import math
import time
from collections import Counter
from fractions import Fraction

import numpy as np

from audit import audit_words
from moments import marginal_sum, rank_mean
from screen import (DOSES, ENDPOINTS, K, LENGTHS, RESULTS, SCRATCH, exact_tail_hits,
                    fit_cell, holm, label_counts, panel_ranks_and_coverage, power,
                    primary_ranks, primary_words, read_eye, rng_for, sha256, ticket_weights,
                    verify_packet, wilson)

PREFIX = 24
TAIL_LENGTHS = tuple(n - PREFIX for n in LENGTHS)
TAIL = sum(TAIL_LENGTHS)
DRAWS = 100000
SOURCES = {
    "primary": (4272026120505, primary_words, primary_ranks),
    "independent": (4272026120506, audit_words, panel_ranks_and_coverage),
}


def bank_path(method, label):
    return SCRATCH / f"opening_{method}_{label}.npz"


def opening_packet(rng, template, draws, sampler, delta=None):
    weights = None if delta is None else ticket_weights(K, 10, delta)
    packet = []
    for word in template:
        opening = word[:PREFIX]
        n = len(word) - PREFIX + 1
        tail = sampler(rng, n, draws, K, int(opening[-1]), True, weights)[:, 1:]
        packet.append(np.column_stack((np.broadcast_to(opening, (draws, PREFIX)), tail)))
    return tuple(packet)


def pieces(packet, template):
    draws = len(packet[0])
    fixed = np.bincount(np.concatenate([w[:PREFIX] for w in template]), minlength=K)
    fixed_trim = np.bincount(np.concatenate([w[1:PREFIX] for w in template]), minlength=K)
    suffix = np.zeros((draws, K), dtype=np.int64)
    for words in packet:
        suffix += label_counts(words[:, PREFIX:])
    tail_rank = (suffix ** 2).sum(axis=1)
    dots = np.column_stack((suffix @ fixed, suffix @ fixed_trim))
    return tail_rank, dots


def simulate(method):
    seed, sampler, scorer = SOURCES[method]
    template = read_eye()
    cohorts = ((0, "null", DRAWS, None),)
    if method == "primary":
        cohorts += ((1, "control", 2000, None), (2, "shift_05", 2000, DOSES["shift_05"]),
                    (3, "shift_15", 2000, DOSES["shift_15"]))
    for stream, label, n, delta in cohorts:
        start = time.perf_counter()
        rng = rng_for(seed, stream)
        batches = []
        for offset in range(0, n, 2000):
            packet = opening_packet(rng, template, min(2000, n - offset), sampler, delta)
            verify_packet(packet, "fixed_66")
            assert all(np.all(w[:, :PREFIX] == e[:PREFIX]) for w, e in zip(packet, template))
            ranks, complete, trim_complete = scorer(packet)
            if offset == 0:
                recheck = panel_ranks_and_coverage if scorer is primary_ranks else primary_ranks
                for out, check in zip((ranks, complete, trim_complete), recheck(tuple(w[:64] for w in packet))):
                    np.testing.assert_array_equal(out[:64], check)
            tail_rank, dots = pieces(packet, template)
            batches.append((ranks, complete, tail_rank, dots))
        ranks, complete, tail_rank, dots = map(np.concatenate, zip(*batches))
        np.savez_compressed(bank_path(method, label), ranks=ranks, complete=complete,
                            tail_rank=tail_rank, dots=dots)
        print(f"{method} {label}: {n:,} packets, {complete.sum():,} complete, "
              f"{time.perf_counter() - start:.3f}s", flush=True)


def get_bank(method, label):
    with np.load(bank_path(method, label), allow_pickle=False) as bank:
        return tuple(bank[k] for k in ("ranks", "complete", "tail_rank", "dots"))


def components(template, tail_rank, dots):
    combined = []
    for j in (0, 1):
        p = np.concatenate([w[j:PREFIX] for w in template])
        n = len(p) + TAIL
        prefix_rank = (np.bincount(p, minlength=K) ** 2).sum()
        prefix = K * prefix_rank / n - len(p) ** 2 / n
        tail = K * tail_rank / n - TAIL ** 2 / n
        cross = 2 * (K * dots[:, j] / n - len(p) * TAIL / n)
        combined.append(np.column_stack((np.full(len(dots), prefix), tail, cross)))
    return combined


def exact_opening_means(template):
    # Suffix starts one step after the last fixed glyph.
    decay = Fraction(-1, K - 1)
    sums = [marginal_sum(n + 1, 1, decay) for n in TAIL_LENGTHS]
    histories = [int(w[PREFIX - 1]) for w in template]
    marginals = [
        [Fraction(n, K) + s * (int(label == predecessor) - Fraction(1, K))
         for label in range(K)]
        for n, s, predecessor in zip(TAIL_LENGTHS, sums, histories)
    ]
    individual = [rank_mean("no_double", K, (n,), 0) for n in TAIL_LENGTHS]
    pooled_suffix_rank = sum(individual)
    for i, a in enumerate(marginals):
        for b in marginals[:i]:
            pooled_suffix_rank += 2 * sum(x * y for x, y in zip(a, b))
    marginal_pool = [sum(x) for x in zip(*marginals)]
    exact = []
    for trim in (0, 1):
        prefix = Counter(int(label) for w in template for label in w[trim:PREFIX])
        prefix_squares = sum(n * n for n in prefix.values())
        dot = sum(prefix[label] * m for label, m in enumerate(marginal_pool))
        total_n = sum(LENGTHS) - trim * len(LENGTHS)
        exact.append(K * (prefix_squares + pooled_suffix_rank + 2 * dot) / total_n - total_n)
    rho = Fraction()
    for word, means, suffix_rank in zip(template, marginals, individual):
        prefix = Counter(map(int, word[:PREFIX]))
        q = sum(n * n for n in prefix.values())
        cross = 2 * sum(prefix[label] * means[label] for label in range(K))
        rho += K * (q + suffix_rank + cross) / len(word) - len(word)
    exact.append(rho)
    return exact


def report():
    template = read_eye()
    words = tuple(w[None, :] for w in template)
    observed = primary_ranks(words)[0][0]
    observed_tail, observed_dots = pieces(words, template)
    eye_pieces = [row[0].tolist() for row in components(template, observed_tail, observed_dots)]
    exact = exact_opening_means(template)
    methods = {}
    manifest = {}
    for method in SOURCES:
        reference, complete, suffix, dots = get_bank(method, "null")
        cumulative = {
            "unconditional": fit_cell(reference, observed),
            "full_coverage": fit_cell(reference[complete], observed),
        }
        for subset, selection in (("unconditional", np.ones(len(complete), dtype=bool)),
                                  ("full_coverage", complete)):
            ref_tail = suffix[selection]
            hits = int(exact_tail_hits(ref_tail, observed_tail)[()])
            cumulative[subset]["suffix_descriptive"] = {
                "eye_score": (int(observed_tail[0]) * K / TAIL) - TAIL,
                "reference_mean": float(ref_tail.mean() * K / TAIL - TAIL),
                "eye_inclusive_p": (1 + hits) / (1 + len(ref_tail)),
                "eye_at_least": hits,
            }
            parts = components(template, ref_tail, dots[selection])
            for endpoint, part in zip(ENDPOINTS[:2], parts):
                target = cumulative[subset]["cells"][endpoint]
                np.testing.assert_allclose(part.sum(axis=1).mean(), target["null_mean"], atol=1e-10, rtol=0)
                target["component_means"] = part.mean(axis=0).tolist()
        for endpoint, expectation in zip(ENDPOINTS, exact):
            target = cumulative["unconditional"]["cells"][endpoint]
            z = (target["null_mean"] - float(expectation)) * math.sqrt(len(reference)) / target["null_sd"]
            assert abs(z) < 6
            target["exact_mean_z"] = z
        methods[method] = cumulative
        path = bank_path(method, "null")
        manifest[path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path)}

    ref, covered, _, _ = get_bank("primary", "null")
    calibration = {}
    for cohort in ("control", "shift_05", "shift_15"):
        plants, complete, _, _ = get_bank("primary", cohort)
        calibration[cohort] = power(ref[covered], plants[complete])
        path = bank_path("primary", cohort)
        manifest[path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path)}

    both = {
        endpoint: all(bank["full_coverage"]["cells"][endpoint]["eye_holm_p"] <= .05
                      for bank in methods.values())
        for endpoint in ENDPOINTS
    }
    out = {
        "prefix_length": PREFIX,
        "suite_seeds": {key: value[0] for key, value in SOURCES.items()},
        "exact_unconditional_means": [str(x) for x in exact],
        "methods": methods,
        "eye_rejects_both": both,
        "component_order": ("weighted_prefix", "weighted_suffix", "cross_term"),
        "eye_components": eye_pieces,
        "controls": calibration,
        "generated_rank_banks": manifest,
    }
    path = RESULTS / "opening.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}. Replicated Eye departures: {both}.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*SOURCES, "report"))
    args = parser.parse_args()
    if args.stage in SOURCES:
        simulate(args.stage)
    else:
        report()
