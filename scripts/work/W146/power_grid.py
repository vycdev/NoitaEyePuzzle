"""Fresh synthetic evaluation of W146's between-body and fixed-midpoint contrasts."""

import argparse
import hashlib
import itertools
import math
import time
from collections import Counter

import numpy as np
from scipy.stats import norm

import audit
import frequency as main


DOSES = (.15, .30, .45, .60, .75, .90)
ALTERNATIVES = ("between", "within", "independent")
N_PLANT = 384
N_NULL = 512
SECONDS = 1800
BETWEEN_NAMES = ("original_max_pair", "pooled_max_assignment")
WITHIN_NAMES = ("original_ten_bin", "separate_body_midpoint_sum", "pooled_max_orientation")
ODD, EVEN = main.GROUPS[1:]
ODD_CHOICES = tuple(itertools.combinations(ODD, 2))
EVEN_CHOICES = tuple(itertools.combinations(EVEN, 2))
CHOICES = (
    tuple(left + right for left, right in itertools.product(ODD_CHOICES, EVEN_CHOICES)),
    ODD_CHOICES,
    EVEN_CHOICES,
)


def bank_scores(left, right=None):
    """Between: sum whole bodies per chosen bank. Within: relabel half orientations."""
    peaks = []
    for group, menu in zip(main.GROUPS, CHOICES, strict=True):
        if right is None:
            total = left[:, group].sum(axis=1)
            change = left
            base = 0
        else:
            total = (left[:, group] + right[:, group]).sum(axis=1)
            change = left - right
            base = right[:, group].sum(axis=1)
        high = np.zeros(len(left))
        for selection in menu:
            first = base + change[:, selection].sum(axis=1)
            second = total - first
            candidate = main.pair_columns(first, second).sum(axis=1)
            np.maximum(high, candidate, out=high)
        peaks.append(high)
    return np.stack(peaks, axis=1)


def between_scores(counts):
    return np.stack((main.pair_stats(main.pair_details(counts)), bank_scores(counts)), axis=1)


def within_scores(packet, counts):
    left = np.stack([main.label_counts(words[:, :words.shape[1] // 2]) for words in packet], axis=1)
    right = counts - left
    per_body = main.pair_columns(left, right).sum(axis=2)
    separate = np.stack([per_body[:, group].sum(axis=1) for group in main.GROUPS], axis=1)
    ten_bins = main.drift_stats(main.drift_details(packet, counts))
    return np.stack((ten_bins, separate, bank_scores(left, right)), axis=1)


def independent_banks(sizes, predecessors, effect, rng):
    sequence_laws = []
    for n in sizes:
        lhs, rhs = main.bank_laws(rng, effect)
        sequence_laws.append(np.vstack((
            np.broadcast_to(lhs, (n // 2, main.K)),
            np.broadcast_to(rhs, (n - n // 2, main.K)),
        )))
    return tuple(side[0] for side in main.emission_packet(sequence_laws, sizes, predecessors, 1, rng))


def physical_controls():
    # The generated trials use only geometry and protected predecessors.
    predecessors, suffixes = main.read_csv()
    independent_predecessors, independent_suffixes = audit.physical_suffixes()
    assert predecessors == independent_predecessors
    sizes = tuple(map(len, suffixes))
    assert sizes == tuple(map(len, independent_suffixes))
    return predecessors, sizes


def check_scores(predecessors, sizes):
    err = 0
    for case in range(16):
        packet = main.plant_packet("within", sizes, predecessors, main.rng_for(190, case))
        array = tuple(word[None, :] for word in packet)
        counts = main.body_counts(array)
        left = [Counter(map(int, word[:len(word) // 2])) for word in packet]
        right = [Counter(map(int, word[len(word) // 2:])) for word in packet]
        pooled = [a + b for a, b in zip(left, right, strict=True)]
        def direct(group, menu, midpoint):
            results = []
            for chosen in menu:
                if midpoint:
                    arm_a = [left[i] if i in chosen else right[i] for i in group]
                    arm_b = [right[i] if i in chosen else left[i] for i in group]
                else:
                    arm_a = [pooled[i] for i in group if i in chosen]
                    arm_b = [pooled[i] for i in group if i not in chosen]
                results.append(audit.pearson_pair(sum(arm_a, Counter()), sum(arm_b, Counter())))
            return max(results)
        original = [direct(group, menu, False) for group, menu in zip(main.GROUPS, CHOICES, strict=True)]
        midpoint = [direct(group, menu, True) for group, menu in zip(main.GROUPS, CHOICES, strict=True)]
        separate = [sum(audit.pearson_pair(left[i], right[i]) for i in group) for group in main.GROUPS]
        err = max(err, np.max(np.abs(between_scores(counts)[0, 1] - original)),
                  np.max(np.abs(within_scores(array, counts)[0, 2] - midpoint)),
                  np.max(np.abs(within_scores(array, counts)[0, 1] - separate)))
    assert err < 1e-10
    return float(err)


def decision(observed, references):
    tails = (1 + main.upper_counts(references[:, :, 0], observed[:, 0])) / (1 + len(references))
    corrected = main.holm(tails)
    splits = np.all(observed[:, 1:] > np.median(references[:, :, 1:], axis=0), axis=1)
    return tails, corrected, splits, (corrected <= 0.05) & splits


def wilson(passes, n):
    z = norm.ppf(0.975)
    p = passes / n
    denominator = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    width = z / denominator * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [max(0.0, center - width), min(1.0, center + width)]


def tally(cases, n, names):
    completed = len(cases)
    if not cases:
        return {"completed": completed, "target_cases": n}
    tails, corrected, splits, passes = np.asarray(cases).transpose(1, 0, 2)
    any_pass = int(np.any(passes, axis=1).sum())
    return {
        "completed": completed, "target_cases": n, "any_pass": any_pass,
        "any_wilson_95": wilson(any_pass, completed),
        "methods": {
            name: {
                "power": int(passes[:, i].sum()),
                "with_holm_only": int((corrected[:, i] <= .05).sum()),
                "split_above": int(splits[:, i].sum()),
                "wilson_95": wilson(int(passes[:, i].sum()), completed),
                "median_nominal_p": float(np.median(tails[:, i])),
            }
            for i, name in enumerate(names)
        },
    }


def run_cell(cell, arm, effect, sizes, predecessors, deadline):
    started = time.perf_counter()
    null = arm in ("uniform", "stable_bank")
    n = N_NULL if null else N_PLANT
    between = null or arm == "between"
    within = null or arm in ("within", "independent")
    between_cases = []
    within_cases = []
    cap_case = None
    status = "complete"
    maximum_permutation_proposals = 0
    for case in range(n):
        if time.perf_counter() >= deadline:
            status = "time_limit"
            break
        rng = main.rng_for(200 + cell, case)
        packet = (independent_banks(sizes, predecessors, effect, rng) if arm == "independent"
                  else main.plant_packet(arm, sizes, predecessors, rng, effect))
        observed = tuple(word[None, :] for word in packet)
        counts = main.body_counts(observed)
        row_between, row_within = None, None
        if between:
            theta = main.fits(counts)[0]
            sampled = main.emission_packet(
                (theta,) * 9, sizes, predecessors, main.REPLICATES, main.rng_for(300 + cell, case))
            sampled_counts = main.body_counts(sampled)
            refits = main.fits(sampled_counts)
            assert np.allclose(refits.sum(axis=1), 1)
            row_between = decision(between_scores(counts)[0], between_scores(sampled_counts))
        if within:
            try:
                sampled, attempts = main.permutation_packet(
                    packet, predecessors, main.REPLICATES, main.rng_for(400 + cell, case))
            except TimeoutError:
                cap_case = case
                status = "permutation_cap"
                break
            maximum_permutation_proposals = max(maximum_permutation_proposals, max(attempts))
            sampled_counts = main.body_counts(sampled)
            assert np.all(sampled_counts == counts)
            row_within = decision(within_scores(observed, counts)[0], within_scores(sampled, sampled_counts))
        if between:
            between_cases.append(row_between)
        if within:
            within_cases.append(row_within)

    cache = main.GENERATED / f"power_grid_{cell}.npz"
    arrays = {}
    if between:
        arrays["between"] = np.asarray(between_cases, dtype=float)
    if within:
        arrays["within"] = np.asarray(within_cases, dtype=float)
    np.savez_compressed(cache, **arrays)
    return {
        "cell": cell, "arm": arm, "effect": effect, "cases": n,
        "rng_stages": (200 + cell, 300 + cell, 400 + cell),
        "between": tally(between_cases, n, BETWEEN_NAMES) if between else None,
        "within": tally(within_cases, n, WITHIN_NAMES) if within else None,
        "status": status, "cap_case": cap_case,
        "maximum_permutation_proposals": maximum_permutation_proposals,
        "cache": {"bytes": cache.stat().st_size, "sha256": hashlib.sha256(cache.read_bytes()).hexdigest()},
        "runtime_seconds": time.perf_counter() - started,
    }


def grids(which, seconds):
    start = time.perf_counter()
    deadline = start + seconds
    predecessors, sizes = physical_controls()
    error = check_scores(predecessors, sizes)
    # Controls, target TV .30, and bounding doses take priority over other doses.
    catalogue = [(18, "uniform", None), (19, "stable_bank", .60)]
    for dose in (.30, .90, .60, .45, .75, .15):
        catalogue += [(6 * pos + DOSES.index(dose), arm, dose) for pos, arm in enumerate(ALTERNATIVES)]
    output = main.RESULTS / f"power_grid_{which}.json"
    payload = {"shard": which, "score_replay_cases": 16, "max_independent_score_error": error, "cells": []}
    for cell, arm, effect in catalogue[which::2]:
        if time.perf_counter() >= deadline:
            break
        payload["cells"].append(run_cell(cell, arm, effect, sizes, predecessors, deadline))
        payload["runtime_seconds"] = time.perf_counter() - start
        main.write_json(output, payload)
        recent = payload["cells"][-1]
        print(f"cell {cell} {arm} {effect}: {recent['status']} in {recent['runtime_seconds']:.2f}s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shard", type=int, choices=(0, 1))
    parser.add_argument("--seconds", type=int, default=SECONDS)
    args = parser.parse_args()
    if not 0 < args.seconds <= SECONDS:
        parser.error("--seconds must be between 1 and 1800")
    grids(args.shard, args.seconds)
