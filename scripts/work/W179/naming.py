"""Keep the entire literal structure and randomize which pupils name it."""

import json
from collections import Counter
from fractions import Fraction
from itertools import permutations
from math import perm
from random import Random
from time import perf_counter

import numpy as np

from audit import physical
from screen import COORDINATES, DIGITS, Geometry, OUT, Scores, atlas_mask, dump, pack, traces

DRAWS = 4095
NAME_SEED = 179214105
SMALL_SEED = 179214106


def exact_edge_probabilities(digits, a, b):
    a_values, b_values = ([int(row[q]) for row in digits] for q in (a, b))
    n = len(digits)
    a_degrees = [a_values.count(v) - 1 for v in a_values]
    b_degrees = [b_values.count(v) - 1 for v in b_values]
    b_edges = sum(b_degrees)
    same = share = disjoint = 0
    for x, y in permutations(range(n), 2):
        if a_values[x] != a_values[y]:
            continue
        also_b = b_values[x] == b_values[y]
        same += also_b
        disjoint += b_edges - 2 * b_degrees[x] - 2 * b_degrees[y] + 2 * also_b
    share = sum(a * b for a, b in zip(a_degrees, b_degrees)) - same
    return (Fraction(same, perm(n, 2)), Fraction(share, perm(n, 3)),
            Fraction(disjoint, perm(n, 4)))


def edge_overlap_counts(edges):
    by_edge = Counter(tuple(sorted(edge)) for edge in edges)
    degrees = Counter(v for edge in edges for v in edge)
    same = sum(c ** 2 for c in by_edge.values())
    share = sum(c ** 2 for c in degrees.values()) - 2 * same
    disjoint = len(edges) ** 2 - same - share
    return same, share, disjoint


def expected_residual(edges, probabilities):
    n = len(edges)
    pair_sum = sum(c * p for c, p in zip(edge_overlap_counts(edges), probabilities))
    return n * probabilities[0] - pair_sum / n


def small_oracle():
    rng = Random(SMALL_SEED)
    for case in range(24):
        n = 4 + case % 3
        support = rng.sample(list(np.ndindex(3, 3, 3)), n)
        edges = [tuple(rng.sample(range(n), 2)) for _ in range(8)]
        for a, b in COORDINATES:
            p = exact_edge_probabilities(support, a, b)
            analytical = expected_residual(edges, p)
            brute = Fraction()
            for content in permutations(support):
                aa = [content[i][a] == content[j][a] for i, j in edges]
                bb = [content[i][b] == content[j][b] for i, j in edges]
                brute += sum(x and y for x, y in zip(aa, bb)) - Fraction(sum(aa) * sum(bb), len(edges))
            assert analytical == brute / perm(n)
    return 24 * len(COORDINATES)


def strengths(scores):
    draw = np.arange(len(scores.pair))
    train = scores.excess_num[0][draw, scores.pair] * scores.excess_den[1]
    held = scores.excess_num[1][draw, scores.pair] * scores.excess_den[0]
    eligible = scores.train_ok & (held > 0)
    return np.where(eligible, np.minimum(train, held), np.iinfo(np.int64).min)


def permuted_packets(packet, support, bins, rng):
    lookup = np.zeros((DRAWS, 125), dtype=np.int16)
    for group in bins:
        lookup[:, group] = rng.permuted(np.broadcast_to(group, (DRAWS, len(group))), axis=1)
    assert np.all(np.sort(lookup[:, support], axis=1) == support)
    return lookup[np.arange(DRAWS)[:, None, None], packet[None]], lookup


def main():
    start = perf_counter()
    tiny_checks = small_oracle()
    values, _ = physical()
    packet = pack(values)
    geo = Geometry(atlas_mask())
    actual = Scores(traces(packet[None]), geo)
    receipt = json.loads((OUT / "eye.json").read_text())
    assert actual.summary(geo)["pair"] == receipt["pair"]
    threshold = int(strengths(actual)[0])
    assert threshold > 0
    observed_denom = actual.excess_den[0] * actual.excess_den[1]
    hist = Counter(v for row in values for v in row)
    support = np.array(sorted(hist))
    strata = [np.array([v for v in support if hist[v] == size])
              for size in sorted(set(hist.values()))]
    edges = [[(row[t - 1], row[t]) for t in eligible]
             for row, eligible in zip(values, geo.excess_rows)]
    expected = []
    kernels = []
    for a, b in COORDINATES:
        probs = exact_edge_probabilities(DIGITS[support], a, b)
        kernels.append([str(p) for p in probs])
        resids = [expected_residual(row, probs) for row in edges]
        expected.append([sum(resids[:6]) / geo.excess_n[:6].sum().item(),
                         sum(resids[6:]) / geo.excess_n[6:].sum().item()])
    seeds = np.random.SeedSequence(NAME_SEED).spawn(2)
    nulls = {}
    for name, bins, seed in zip(("common_names", "count_stratified_names"),
                                ([support], strata), seeds):
        draws, lookup = permuted_packets(packet, support, bins, np.random.default_rng(seed))
        if name == "count_stratified_names":
            counts = np.bincount([v for row in values for v in row], minlength=125)
            assert np.all(counts[lookup[:, support]] == counts[support])
        transformed = Scores(traces(draws), geo)
        test = strengths(transformed)
        exceed = int(np.count_nonzero(test >= threshold))
        arm = {
            "p": (exceed + 1) / (DRAWS + 1), "exceedances": exceed,
            "positive_nominees": int(np.count_nonzero(test > 0)),
            "min_changed_names": int((lookup[:, support] != support).sum(axis=1).min()),
            "stratum_sizes": list(map(len, bins)),
        }
        by_split = [nums / den for nums, den in zip(transformed.excess_num, transformed.excess_den)]
        arm["mean_excess_by_split"] = [rows.mean(axis=0).tolist() for rows in by_split]
        arm["mean_standard_error_by_split"] = [
            (rows.std(ddof=1, axis=0) / np.sqrt(DRAWS)).tolist() for rows in by_split
        ]
        nulls[name] = arm
    result = {
        "nominee": [receipt["pair"], receipt["lag"]],
        "observed_min_excess": str(Fraction(threshold, observed_denom)),
        "edge_pair_overlap_counts": [edge_overlap_counts(row) for row in edges],
        "edge_kernels_by_coordinate_pair": kernels,
        "analytic_mean_excess_by_pair_and_split": [[str(v) for v in row] for row in expected],
        "exhaustive_small_oracles": tiny_checks, "draws_per_arm": DRAWS, "nulls": nulls,
        "seconds": perf_counter() - start,
    }
    dump("naming.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
