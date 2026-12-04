#!/usr/bin/env python3
"""Measure exact risk when equally close late replacements are sampled uniformly."""

import itertools
import math
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

import audit
from late_banks import SEEDS, path_for
from library_pairs import distance
from prose import pools
from study_prose import BULK, RESULT, bounded, protocol_pin

from run import file_pin, load, save
from study import CpuCap


def binomial(n, k):
    return math.comb(n, k) if 0 <= k <= n else 0


def exact_one(population, accepted, draws, fixed):
    goal = 1 - fixed
    den = math.comb(population, draws)
    numerator = binomial(accepted, goal) * binomial(population - accepted, draws - goal)
    return Fraction(numerator, den)


def packet(seed, path):
    library_path = path / "late.library.sealed.json.gz"
    prior = load(library_path)
    prefix_path = path / "prefix.json.gz"
    fitted_path = path / "fit.sealed.json.gz"
    prefix, fitted = load(prefix_path), load(fitted_path)
    assert prior["prefix"] == file_pin(prefix_path) and prior["training"] == file_pin(fitted_path)
    answers = load(path / "answers.json.gz")
    truth = prefix["bank"][answers["truth"]]
    edits, originals = prior["panels"], prior["originals"]
    early, _, _, _ = pools()
    duplicates = {tuple(row) for row in prior["rival_duplicates"]}
    by_branch = []
    for (panel, boundary), true in zip(edits, originals):
        tails, _, _ = audit.reconstruct_tail_library(early.chunks, truth[panel][:boundary], true)
        by_branch.append({tail: distance(tail, true) for tail in tails})
    left, right = by_branch
    branches = [Counter(branch.values()) for branch in by_branch]
    counts = Counter()
    for (d_a, n_a), (d_b, n_b) in itertools.product(*(row.items() for row in branches)):
        counts[d_a + d_b] += n_a * n_b
    for a, b in duplicates:
        counts[left[a] + right[b]] -= 1
    independent = Counter()
    for (a, d_a), (b, d_b) in itertools.product(left.items(), right.items()):
        if (a, b) not in duplicates:
            independent[d_a + d_b] += 1
    assert {cost: count for cost, count in counts.items() if count} == independent
    quota, below = 15, 0
    for cutoff, tied in sorted(independent.items()):
        if tied + below >= quota:
            break
        below += tied
    take = quota - below
    assert 0 < take <= tied
    known_near = known_tied = 0
    tied_rivals = []
    for option in prior["wrong"]:
        a, b = option["tails"]
        if (a, b) in duplicates:
            continue
        d = left[a] + right[b]
        assert d == option["distance"]
        if d < cutoff:
            known_near += 1
        elif d == cutoff:
            known_tied += 1
            lex_predecessors = sum(
                branches[1].get(cutoff - cost, 0) for t, cost in left.items() if t < a
            ) + sum(t < b and left[a] + cost == cutoff for t, cost in right.items())
            lex_predecessors -= sum((x, y) < (a, b) and left[x] + right[y] == cutoff for x, y in duplicates)
            tied_rivals.append({"left": a, "right": b, "lex_rank": 1 + lex_predecessors})
    rival_count = sum(bool(fitted["matches"][i]) for i, _, _ in answers["rivals"])
    legal_lex = known_near + sum(item["lex_rank"] <= take for item in tied_rivals) + rival_count
    # In the realised bank the fixed rivals were already distinct from each
    # lexically selected local pair. Its union has the same cutoff policy.
    if not duplicates:
        found = sum(bool(fitted["matches"][i]) for i in prefix["groups"]["late_closest"]
                    if i != answers["truth"])
        assert legal_lex == found
    fixed = known_near + rival_count
    prob_no = Fraction(binomial(tied - known_tied, take), math.comb(tied, take)) if fixed == 0 else Fraction(0)
    return {
        "seed": seed, "distance_cutoff": cutoff, "total_distance_histogram": dict(independent),
        "below_cutoff": below, "tie_population": tied, "tie_draw": take, "legal_tied": known_tied,
        "legal_fixed": fixed, "legal_lex": legal_lex, "legal_tied_ranks": tied_rivals,
        "false_singleton": str(exact_one(tied, known_tied, take, fixed)),
        "any_wrong": str(1 - prob_no), "library": file_pin(library_path),
    }


def run():
    began = time.process_time()
    rows = []
    for seed in SEEDS:
        path = path_for(seed)
        if not (path / "late.library.time.json").is_file():
            rows.append({"seed": seed, "unknown": "full late library unavailable"})
            continue
        rows.append(packet(seed, path))
    complete = [row for row in rows if "unknown" not in row]
    averages = {
        metric: str(sum(Fraction(row[metric]) for row in complete) / len(complete))
        for metric in ("false_singleton", "any_wrong")
    } if complete else {}
    save(RESULT / "distance_ties.json", {
        "rows": rows, "averages": averages, "complete": len(complete),
        "cpu_seconds": time.process_time() - began,
        "script": file_pin(Path(__file__)),
        "protocol": protocol_pin(
            "### Follow-up 8 — Price ties among the closest late pairs\n", "\n## Results\n"
        ),
    })
    print("tie policies", len(complete), {name: float(Fraction(value)) for name, value in averages.items()}, flush=True)


if __name__ == "__main__":
    try:
        bounded(BULK, "distance_ties", 240, run)
    except CpuCap:
        sys.exit(124)
