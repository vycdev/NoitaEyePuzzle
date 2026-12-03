"""Compare explicit complete-chart witnesses under the declared source law."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb, factorial, log10, prod

import boundary_screen as sc
from audit import literal_source, mask_contains, mismatch_counts
from frontier import CERTIFICATES

OUTPUT = sc.RESULTS / "witness_weight.json"


def partitions(n, minimum=1):
    if n == 0:
        yield ()
    for first in range(minimum, n + 1):
        for rest in partitions(n - first, first):
            yield (first, *rest)


@lru_cache(maxsize=None)
def counts_by_partition(bank_size, length):
    counts = Counter()
    for occupancy in partitions(length):
        used = len(occupancy)
        if used > bank_size:
            continue
        multiplicities = Counter(occupancy)
        divisor = prod(map(factorial, occupancy)) * prod(map(factorial, multiplicities.values()))
        number = (prod(range(bank_size - used + 1, bank_size + 1)) * factorial(length)) // divisor
        counts[sum(comb(size, 2) for size in occupancy)] += number
    assert sum(counts.values()) == bank_size ** length
    return counts


@lru_cache(maxsize=None)
def counts_by_labels(bank_size, length):
    totals = [Counter() for _ in range(length + 1)]
    totals[0][0] = 1
    for _ in range(bank_size):
        next_totals = [Counter() for _ in totals]
        for filled, distribution in enumerate(totals):
            for add in range(length - filled + 1):
                position_choices = comb(filled + add, add)
                for pairs, count in distribution.items():
                    next_totals[filled + add][pairs + comb(add, 2)] += position_choices * count
        totals = next_totals
    assert sum(totals[length].values()) == bank_size ** length
    return totals[length]


def pair_count(text):
    return sum(a == b for a, b in combinations(text, 2))


def tiny_replay():
    cases = 0
    for bank_size, length in product(range(1, 5), range(1, 8)):
        expected = Counter(pair_count(word) for word in product(range(bank_size), repeat=length))
        assert counts_by_partition(bank_size, length) == counts_by_labels(bank_size, length) == expected
        cases += 1
    return cases


def source_weight(source, windows, omitted):
    used = len(set().union(*map(set, source)))
    free = 78 - sum(window[2] for window in windows)
    a, _, width = windows[omitted - 1]
    matches = pair_count(source[0][a:a + width])
    counts = counts_by_partition(27, width)
    assert counts == counts_by_labels(27, width)
    p = Fraction(counts[matches] - 1, 27 ** width)
    accepted = 1 - (1 - p) ** 64
    exact = Fraction(comb(125 - used, 27 - used), comb(125, 27) * 27 ** free)
    return exact, accepted, {"support": used, "free_cells": free, "null_width": width,
                             "null_equal_pairs": matches, "feasibility": float(accepted)}


def log_ratio(ratio):
    return log10(ratio.numerator) - log10(ratio.denominator)


def evaluate():
    tiny_cases = tiny_replay()
    truths = sc.read(sc.TRUTH)["packets"]
    by_id = {packet["id"]: packet for packet in truths}
    missing = {packet["seed"]: packet["absent"] for packet in truths if packet["arm"] == "one"}
    certificates = sc.read(CERTIFICATES)["records"]
    audited = []
    geometry = set(sc.plant_menu())
    for record in certificates:
        if record["arm"] != 0 or record["status"] != "witness":
            continue
        case = record["case"]
        truth = by_id[case["id"]]
        periods, rows = case["periods"], case["rows"]
        actual, alternate = record["truth_windows"], case["windows"]
        assert all(tuple(w) in geometry and mask_contains(w, "hinted") for w in actual + alternate)
        source = literal_source(rows, periods, truth["chart"])
        other = literal_source(rows, periods, record["chart"])
        assert not any(mismatch_counts(source, actual)) and not any(mismatch_counts(other, alternate))
        assert any(mismatch_counts(source, alternate))
        missing_leg = missing[truth["seed"]]
        left, keep_left, info_left = source_weight(source, actual, missing_leg)
        right, keep_right, info_right = source_weight(other, alternate, missing_leg)
        unconditioned = right / left
        conditioned = (right * keep_right) / (left * keep_left)
        assert keep_left > 0 and keep_right > 0
        audited.append({"id": case["id"], "missing_leg": missing_leg, "plant": info_left,
                        "alternate": info_right, "weight_ratio": {
                            "raw_numerator": str(unconditioned.numerator),
                            "raw_denominator": str(unconditioned.denominator),
                            "raw_log10": log_ratio(unconditioned), "raw_ge_one": unconditioned >= 1,
                            "with_exact_match_log10": log_ratio(conditioned),
                            "with_exact_match_ge_one": conditioned >= 1}})
    raw = [item["weight_ratio"]["raw_log10"] for item in audited]
    adjusted = [item["weight_ratio"]["with_exact_match_log10"] for item in audited]
    summary = {"certificates": len(audited), "tiny_exact_replay_cases": tiny_cases,
               "full_occupancy_lengths_replayed": sorted({r[key]["null_width"]
                                                         for r in audited for key in ("plant", "alternate")}),
               "at_least_planted_raw": sum(item["weight_ratio"]["raw_ge_one"] for item in audited),
               "at_least_planted_with_matching": sum(item["weight_ratio"]["with_exact_match_ge_one"] for item in audited),
               "raw_log10_range": [min(raw), max(raw)], "with_matching_log10_range": [min(adjusted), max(adjusted)]}
    sc.write(OUTPUT, {"in_bucket_receipt_sha256": sc.digest(CERTIFICATES), **summary, "records": audited})
    return summary


if __name__ == "__main__":
    sc.run_stage("witness_weight", evaluate)
