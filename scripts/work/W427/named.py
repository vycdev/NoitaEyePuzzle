"""Resample unanchored runs while preserving all prefix-name occurrences."""

import argparse
import json
import math
import time
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from audit import audit_words
from moments import rank_mean
from opening import PREFIX, get_bank
from screen import (DOSES, K, RESULTS, SCRATCH, panel_ranks_and_coverage, primary_ranks,
                    primary_words, read_eye, rng_for, scores, sha256, ticket_weights,
                    verify_packet, wilson)
from triples import compare

SOURCES = {"primary": 4272026120514, "independent": 4272026120515}
DRAWS = 100000
PANEL_BIN = 20


@dataclass(frozen=True)
class RunPlan:
    fixed: np.ndarray
    labels: np.ndarray
    by_length: dict


def plans_for(packet):
    plans = []
    for word in packet:
        known = np.unique(word[:PREFIX])
        fixed = np.isin(word, known)
        labels = np.setdiff1d(np.arange(K), known)
        by_length = defaultdict(list)
        previous = -2
        run = []
        for pos in np.flatnonzero(~fixed):
            if pos != previous + 1 and run:
                by_length[len(run)].append(run)
                run = []
            run.append(pos)
            previous = pos
        if run:
            by_length[len(run)].append(run)
        grouped = {n: np.asarray(cases) for n, cases in sorted(by_length.items())}
        assert sum(positions.size for positions in grouped.values()) == int((~fixed).sum())
        plans.append(RunPlan(fixed, labels, grouped))
    return tuple(plans)


def simulate_words(rng, template, plans, draws, method, global_weights=None):
    sampler = primary_words if method == "primary" else audit_words
    packet = []
    for word, plan in zip(template, plans):
        output = np.broadcast_to(word, (draws, len(word))).copy()
        local_k = len(plan.labels)
        weights = None if global_weights is None else global_weights[plan.labels]
        for n, positions in plan.by_length.items():
            runs = len(positions)
            total = draws * runs
            if weights is None:
                starts = None
            else:
                cumulative = weights.cumsum()
                starts = np.searchsorted(cumulative, rng.integers(cumulative[-1], size=total), side="right")
            choices = sampler(rng, n, total, local_k, starts, True, weights)
            output[:, positions] = plan.labels[choices].reshape(draws, runs, n)
        assert np.all(output[:, plan.fixed] == word[plan.fixed])
        assert np.all(np.isin(output[:, ~plan.fixed], plan.labels))
        packet.append(output)
    verify_packet(packet, "fixed_66")
    return tuple(packet)


def expected_pooled_rank(packet, plans):
    fixed = np.zeros(K, dtype=np.int64)
    means = [Fraction()] * K
    total_variance = Fraction()
    for word, plan in zip(packet, plans):
        fixed += np.bincount(word[plan.fixed], minlength=K)
        k = len(plan.labels)
        for n, positions in plan.by_length.items():
            expected = Fraction(n, k) * len(positions)
            for label in plan.labels:
                means[label] += expected
            total_variance += len(positions) * (rank_mean("no_double", k, (n,), 0) - Fraction(n * n, k))
    return sum((int(x) + m) ** 2 for x, m in zip(fixed, means)) + total_variance


def bank_path(method, label):
    return SCRATCH / f"named_{method}_{label}.npz"


def simulate(method):
    template = read_eye()
    plans = plans_for(template)
    ranker = primary_ranks if method == "primary" else panel_ranks_and_coverage
    replay = panel_ranks_and_coverage if method == "primary" else primary_ranks
    cohorts = ((0, "null", DRAWS, None),)
    if method == "primary":
        cohorts += ((1, "control", 2000, None), (2, "shift_05", 2000, DOSES["shift_05"]),
                    (3, "shift_15", 2000, DOSES["shift_15"]))
    for stream, label, n, delta in cohorts:
        start = time.perf_counter()
        rng = rng_for(SOURCES[method], stream)
        weights = None if delta is None else ticket_weights(K, 10, delta)
        batches = []
        for offset in range(0, n, 2000):
            words = simulate_words(rng, template, plans, 2000, method, weights)
            ranks, complete, trim = ranker(words)
            if offset == 0:
                for a, b in zip((ranks, complete, trim), replay(tuple(word[:64] for word in words))):
                    np.testing.assert_array_equal(a[:64], b)
            batches.append((ranks[:, 0], complete))
        ranks, complete = map(np.concatenate, zip(*batches))
        np.savez_compressed(bank_path(method, label), ranks=ranks, complete=complete)
        print(f"{method} {label}: {n:,} packets, {complete.sum():,} complete, "
              f"{time.perf_counter() - start:.3f}s", flush=True)


def get_ref(method, label):
    with np.load(bank_path(method, label), allow_pickle=False) as receipt:
        return receipt["ranks"], receipt["complete"]


def report():
    template = read_eye()
    plans = plans_for(template)
    expected = expected_pooled_rank(template, plans)
    observed = primary_ranks(tuple(w[None, :] for w in template))[0][0]
    n = sum(map(len, template))
    panel_score = scores(observed)[2]
    lower = PANEL_BIN * math.floor(panel_score / PANEL_BIN)
    upper = lower + PANEL_BIN
    methods = {}
    manifest = {}
    for method in SOURCES:
        reference, complete = get_ref(method, "null")
        z = (reference.mean() - float(expected)) * len(reference) ** .5 / reference.std(ddof=1)
        assert abs(z) < 6
        pooled = {
            "unconditional": compare(reference, n, observed[0]),
            "full_coverage": compare(reference[complete], n, observed[0]),
            "exact_mean_z": z,
        }
        opening, cover, _, _ = get_bank(method, "null")
        panel_null = scores(opening)[:, 2]
        selection = opening[cover & (panel_null >= lower) & (panel_null < upper), 0]
        pooled["opening_descriptive_same_panel_bin"] = compare(selection, n, observed[0])
        methods[method] = pooled
        path = bank_path(method, "null")
        manifest[path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path)}
    reference, complete = get_ref("primary", "null")
    ref = np.sort(reference[complete])
    controls = {}
    for label in ("control", "shift_05", "shift_15"):
        plants, plant_coverage = get_ref("primary", label)
        retained = plants[plant_coverage]
        p = (1 + len(ref) - np.searchsorted(ref, retained, side="left")) / (1 + len(ref))
        hits = int((p <= .05).sum())
        controls[label] = {"completed": len(retained), "hits": hits, "wilson_95": wilson(hits, len(retained))}
        path = bank_path("primary", label)
        manifest[path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path)}
    path = RESULTS / "named_occurrences.json"
    out = {
        "seeds": SOURCES,
        "fixed_cells": [int(p.fixed.sum()) for p in plans],
        "free_cells": [int((~p.fixed).sum()) for p in plans],
        "runs": [sum(len(x) for x in p.by_length.values()) for p in plans],
        "exact_unconditional_mean_rank": str(expected),
        "panel_score_bin": [lower, upper],
        "methods": methods,
        "replicated_named_occurrence_departure": all(v["full_coverage"]["eye_inclusive_p"] <= .05
                                                     for v in methods.values()),
        "controls": controls,
        "generated_rank_banks": manifest,
    }
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}. Named occurrence departure: {out['replicated_named_occurrence_departure']}.",
          flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*SOURCES, "report"))
    args = parser.parse_args()
    if args.stage in SOURCES:
        simulate(args.stage)
    else:
        report()
