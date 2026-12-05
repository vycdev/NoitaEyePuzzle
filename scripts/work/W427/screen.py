"""Generate and score the W427 Pearson screen. Run from the repository root."""

import argparse
import csv
import hashlib
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path
from statistics import NormalDist

import numpy as np
from scipy.stats import chi2, fisher_exact

sys.path.append(str(Path("scripts/work/W146")))
from frequency import holm, label_counts

sys.path.append(str(Path("scripts")))
from corpus import NAMES, load, triangles

K = 83
FIRST = 66
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LAW_NAMES = ("iid", "no_double", "fixed_66", "shift_05", "shift_15")
DOSES = {"shift_05": Fraction(5, 100), "shift_15": Fraction(15, 100)}
ENDPOINTS = ("pooled_full", "pooled_trimmed", "panel_sum_full")
DFS = np.array([82, 82, 738])
CUTOFFS = chi2.ppf(0.95, DFS)
MAIN_SEED = 42720261205
SCRATCH = Path("generated/work_W427")
RESULTS = Path("results/work/W427")


def rng_for(seed, stream):
    return np.random.default_rng(np.random.SeedSequence([seed, stream]))


def scale(lengths):
    total = sum(lengths)
    return total, total - len(lengths), math.lcm(*lengths)


def scores(ranks, lengths=LENGTHS, k=K):
    denominators = np.asarray(scale(lengths))
    total, trimmed, _ = denominators
    return (np.asarray(ranks) / denominators) * k - [total, trimmed, total]


def ticket_weights(k, group_size, dose):
    base = Fraction(1, k)
    high = base + dose / group_size
    low = base - dose / (k - group_size)
    denominator = math.lcm(high.denominator, low.denominator)
    return np.array([int(high * denominator)] * group_size
                    + [int(low * denominator)] * (k - group_size), dtype=np.int64)


def primary_words(rng, n, draws, k, fixed, no_double, weights=None):
    if not no_double:
        return rng.integers(k, size=(draws, n), dtype=np.uint8)

    words = np.empty((n, draws), dtype=np.uint8)
    words[0] = fixed if fixed is not None else rng.integers(k, size=draws, dtype=np.uint8)
    if weights is None:
        tickets = rng.integers(k - 1, size=(n - 1, draws), dtype=np.uint8)
        for t, ticket in enumerate(tickets, 1):
            words[t] = ticket + (ticket >= words[t - 1])
        return words.T

    cumulative = weights.cumsum()
    for t in range(1, n):
        previous = words[t - 1]
        excluded_mass = weights[previous]
        excluded_begin = cumulative[previous] - excluded_mass
        tickets = rng.integers(cumulative[-1] - excluded_mass, size=draws)
        tickets += excluded_mass * (tickets >= excluded_begin)
        words[t] = np.searchsorted(cumulative, tickets, side="right")
    return words.T


def build_packet(rng, law, lengths, draws, sampler, k=K, first=FIRST, group_size=10):
    weights = ticket_weights(k, group_size, DOSES[law]) if law in DOSES else None
    fixed = first if law == "fixed_66" or weights is not None else None
    no_double = law != "iid"
    return tuple(sampler(rng, n, draws, k, fixed, no_double, weights) for n in lengths)


def primary_ranks(packet, k=K):
    draws = len(packet[0])
    lengths = [words.shape[1] for words in packet]
    lcm = math.lcm(*lengths)
    full = np.zeros((draws, k), dtype=np.int64)
    trimmed = np.zeros_like(full)
    panel_rank = np.zeros(draws, dtype=np.int64)
    rows = np.arange(draws)
    for words, n in zip(packet, lengths):
        counts = label_counts(words, alphabet=k)
        assert np.all(counts.sum(axis=1) == n)
        panel_rank += (counts ** 2).sum(axis=1) * (lcm // n)
        full += counts
        counts[rows, words[:, 0]] -= 1
        trimmed += counts
    ranks = np.column_stack(((full ** 2).sum(axis=1), (trimmed ** 2).sum(axis=1), panel_rank))
    return ranks, np.all(full > 0, axis=1), np.all(trimmed > 0, axis=1)


def panel_ranks_and_coverage(packet, k=K):
    """Integer ranks via collision counts using a second histogram routine."""
    draws = len(packet[0])
    lengths = [words.shape[1] for words in packet]
    lcm = math.lcm(*lengths)
    full = np.zeros((draws, k), dtype=np.int64)
    cut = np.zeros_like(full)
    panel = np.full(draws, len(packet) * lcm, dtype=np.int64)
    rows = np.arange(draws)[:, None]
    for words, n in zip(packet, lengths):
        counts = np.zeros_like(full)
        np.add.at(counts, (rows, words), 1)
        full += counts
        panel += (counts * (counts - 1)).sum(axis=1) * (lcm // n)
        np.add.at(cut, (rows, words[:, 1:]), 1)
    pooled = (full * (full - 1)).sum(axis=1) + sum(lengths)
    trimmed = (cut * (cut - 1)).sum(axis=1) + sum(lengths) - len(lengths)
    return np.column_stack((pooled, trimmed, panel)), np.min(full, axis=1) > 0, np.min(cut, axis=1) > 0


def read_eye():
    csv_words = {name: [] for name in NAMES}
    with Path("data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for glyph in csv.DictReader(handle):
            word = csv_words[glyph["message"]]
            assert int(glyph["index"]) == len(word)
            assert int(glyph["digits_base5"], 5) == int(glyph["value"])
            word.append(int(glyph["value"]))
    records = load()
    for name in NAMES:
        canonical = [t["value"] for t in triangles(records[name]["rows"])]
        assert csv_words[name] == canonical == records[name]["values"]
    words = tuple(np.array(csv_words[name][1:], dtype=np.uint8) for name in NAMES)
    assert tuple(map(len, words)) == LENGTHS
    assert all(int(word[0]) == FIRST and int(word.max()) < K for word in words)
    assert all(np.all(word[1:] != word[:-1]) for word in words)
    return words


def verify_packet(packet, law, k=K, first=FIRST):
    assert all(np.all(words < k) for words in packet)
    if law != "iid":
        assert all(np.all(words[:, 1:] != words[:, :-1]) for words in packet)
    if law == "fixed_66" or law in DOSES:
        assert all(np.all(words[:, 0] == first) for words in packet)


def simulate(tag, seed, sampler, scorer):
    for stream, law in enumerate(LAW_NAMES):
        start = time.perf_counter()
        rng = rng_for(seed, stream)
        draws = 2000 if law in DOSES else 20000
        outputs = []
        audited = 0
        for offset in range(0, draws, 1000):
            packet = build_packet(rng, law, LENGTHS, min(1000, draws - offset), sampler)
            verify_packet(packet, law)
            main = scorer(packet)
            replay = primary_ranks if scorer is panel_ranks_and_coverage else panel_ranks_and_coverage
            selection = tuple(words[:32] for words in packet)
            for score, check in zip(main, replay(selection)):
                np.testing.assert_array_equal(score[:32], check)
            audited += len(selection[0])
            outputs.append(main)
        ranks, complete, trim_complete = (np.concatenate(parts) for parts in zip(*outputs))
        path = SCRATCH / f"{tag}_{law}.npz"
        np.savez_compressed(path, ranks=ranks, complete=complete, trim_complete=trim_complete)
        print(f"{tag} {law}: {draws} draws, {audited} paired rank replays, "
              f"{complete.sum()} complete, {time.perf_counter() - start:.3f}s", flush=True)


def wilson(hits, n, level=0.95):
    if not n:
        return None
    z = NormalDist().inv_cdf((1 + level) / 2)
    p = hits / n
    factor = 1 + z * z / n
    midpoint = (p + z * z / (2 * n)) / factor
    half_width = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / factor
    return [max(0.0, midpoint - half_width), min(1.0, midpoint + half_width)]


def band_decision(interval):
    if interval[0] >= 0.04 and interval[1] <= 0.06:
        return "inside"
    if interval[1] < 0.04 or interval[0] > 0.06:
        return "outside"
    return "unresolved"


def exact_tail_hits(reference, observed):
    return (reference >= observed).sum(axis=0)


def get_ref(tag, law):
    with np.load(SCRATCH / f"{tag}_{law}.npz", allow_pickle=False) as receipt:
        return tuple(receipt[key] for key in ("ranks", "complete", "trim_complete"))


def fit_cell(reference, eye_ranks):
    n = len(reference)
    assert n
    values = scores(reference)
    tabular = (values > CUTOFFS).sum(axis=0)
    hits = exact_tail_hits(reference, eye_ranks)
    raw = (hits + 1) / (n + 1)
    cells = {}
    for j, endpoint in enumerate(ENDPOINTS):
        outside_interval = wilson(int(tabular[j]), n, 1 - 0.05 / 18)
        cells[endpoint] = {
            "tabular_hits": int(tabular[j]),
            "tabular_rate": float(tabular[j] / n),
            "wilson_95": wilson(int(tabular[j]), n),
            "simultaneous_wilson": outside_interval,
            "band": band_decision(outside_interval),
            "empirical_q95": float(np.quantile(values[:, j], 0.95, method="inverted_cdf")),
            "null_mean": float(values[:, j].mean()),
            "null_sd": float(values[:, j].std(ddof=1)),
            "eye_strictly_greater": int((reference[:, j] > eye_ranks[j]).sum()),
            "eye_at_least": int(hits[j]),
            "eye_hit_wilson_95": wilson(int(hits[j]), n),
            "eye_inclusive_p": float(raw[j]),
            "eye_holm_p": float(holm(raw)[j]),
        }
    return {"draws": n, "cells": cells}


def power(reference, plant):
    n = len(plant)
    tail = np.column_stack([
        len(reference) - np.searchsorted(np.sort(reference[:, j]), plant[:, j], side="left")
        for j in range(len(ENDPOINTS))
    ])
    corrected = np.stack([holm(row) for row in (tail + 1) / (len(reference) + 1)])
    empirical = corrected <= 0.05
    tabular = scores(plant) > CUTOFFS
    tables = {}
    for name, result in (("tabular", tabular), ("empirical_holm", empirical)):
        decisions = np.column_stack((result, np.any(result, axis=1)))
        tables[name] = {
            endpoint: {"hits": int(hits), "rate": float(hits / n), "wilson_95": wilson(int(hits), n)}
            for endpoint, hits in zip((*ENDPOINTS, "any"), decisions.sum(axis=0))
        }
    return {"draws": n, "reference_draws": len(reference), **tables}


def report(tag, eye_ranks):
    law_fits = {}
    for law in LAW_NAMES[:3]:
        ranks, complete, trim_complete = get_ref(tag, law)
        law_fits[law] = {
            "unconditional": fit_cell(ranks, eye_ranks),
            "full_coverage": fit_cell(ranks[complete], eye_ranks),
            "trimmed_coverage_count": int(trim_complete.sum()),
            "complete_coverage_count": int(complete.sum()),
            "exact_both_coverage": int((complete & trim_complete).sum()),
            "missing_coverage_complement": int((~complete).sum()),
        }
    contrasts = []
    for left, right in zip(LAW_NAMES[:2], LAW_NAMES[1:3]):
        a, b = [law_fits[law]["unconditional"] for law in (left, right)]
        for endpoint in ENDPOINTS:
            c, d = [cell["cells"][endpoint]["tabular_hits"] for cell in (a, b)]
            change = d / b["draws"] - c / a["draws"]
            test = fisher_exact([[c, a["draws"] - c], [d, b["draws"] - d]])
            contrasts.append({"left": left, "right": right, "endpoint": endpoint,
                              "change": change, "fisher_p": float(test.pvalue)})
    for cell, p in zip(contrasts, holm(np.array([cell["fisher_p"] for cell in contrasts]))):
        cell["holm_p"] = float(p)

    fixed, fixed_coverage, _ = get_ref(tag, "fixed_66")
    plant_power = {}
    for law in DOSES:
        plant, complete, _ = get_ref(tag, law)
        plant_power[law] = {
            "unconditional": power(fixed, plant),
            "full_coverage": power(fixed[fixed_coverage], plant[complete]),
        }
    return {"laws": law_fits, "unconditional_law_contrasts": contrasts, "power": plant_power}


def compare_simulations(main, replay):
    comparisons = []
    for law in LAW_NAMES[:3]:
        for subset in ("unconditional", "full_coverage"):
            a, b = (section["laws"][law][subset] for section in (main, replay))
            for endpoint in ENDPOINTS:
                for key in ("tabular_hits", "eye_at_least"):
                    x, y = a["cells"][endpoint][key], b["cells"][endpoint][key]
                    comparisons.append((f"{law}/{subset}/{endpoint}/{key}", x, a["draws"], y, b["draws"]))
    for law in DOSES:
        for subset in ("unconditional", "full_coverage"):
            a, b = (section["power"][law][subset] for section in (main, replay))
            for method in ("tabular", "empirical_holm"):
                for endpoint in (*ENDPOINTS, "any"):
                    x, y = a[method][endpoint]["hits"], b[method][endpoint]["hits"]
                    comparisons.append((f"{law}/{subset}/{method}/{endpoint}", x, a["draws"], y, b["draws"]))
    errors = []
    for name, x, n, y, m in comparisons:
        pooled = (x + y) / (n + m)
        se = math.sqrt(pooled * (1 - pooled) * (1 / n + 1 / m))
        errors.append((abs(x / n - y / m) / se if se else 0.0, name))
    worst = max(errors)
    assert worst[0] < 6, worst
    return {"comparisons": len(comparisons), "max_standardized_gap": worst}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_report():
    from audit import AUDIT_SEED, independent_eye, rational_scores

    layout = read_eye()
    words, eye_audit = independent_eye()
    assert all(np.array_equal(a, b) for a, b in zip(layout, words))
    eye_rank, coverage, trim_coverage = primary_ranks(tuple(w[None, :] for w in layout))
    assert coverage[0]
    eye_rank = eye_rank[0]
    eye_scores = scores(eye_rank)
    exact = rational_scores(words, K)
    np.testing.assert_allclose(eye_scores, list(map(float, exact)), atol=1e-12, rtol=0)
    main = report("primary", eye_rank)
    audit = report("audit", eye_rank)
    comparisons = compare_simulations(main, audit)
    raw_files = {
        file.name: {"bytes": file.stat().st_size, "sha256": sha256(file)}
        for file in sorted(SCRATCH.glob("*.npz"))
        if file.stem in {f"{tag}_{law}" for tag in ("primary", "audit") for law in LAW_NAMES}
    }
    out = {
        "endpoint_order": ENDPOINTS,
        "body_lengths": LENGTHS,
        "fixed_start": FIRST,
        "alphabet_size": K,
        "rank_denominators": scale(LENGTHS),
        "dfs": DFS.tolist(),
        "cutoffs_95": CUTOFFS.tolist(),
        "primary_root": MAIN_SEED,
        "audit_root": AUDIT_SEED,
        "eye": {
            **eye_audit,
            "ranks": eye_rank.tolist(),
            "scores": eye_scores.tolist(),
            "exact_pearsons": [str(x) for x in exact],
            "tabular_tails": chi2.sf(eye_scores, DFS).tolist(),
            "trimmed_coverage": bool(trim_coverage[0]),
        },
        "primary": main,
        "independent": audit,
        "sampler_comparison": comparisons,
        "generated_rank_banks": raw_files,
    }
    path = RESULTS / "calibration.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}. Eye scores {eye_scores}; {comparisons}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("simulate", "report"))
    args = parser.parse_args()
    if args.stage == "simulate":
        simulate("primary", MAIN_SEED, primary_words, primary_ranks)
    else:
        write_report()
