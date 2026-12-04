"""Audit stochastic controls, conditional probabilities, full scores and rank decisions."""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from math import prod
from time import perf_counter

import numpy as np

from replay import PANELS, RESULTS, TOLERANCE, independent_layout
from replay_extensions import (
    audit_scores, audited_histograms, checked_bulk, compare_dict, no_dupes,
    picked_stats, split_widths, views,
)


COHORTS = ("common", "step_25", "step_50", "step_100", "alternative_source")
NULLS = ("row_orientation", "supplied_law")


def finite_reference() -> dict:
    cycles = ((0, 1, 2), (3, 4, 5, 6))
    probability = {1: Fraction(3, 4), 2: Fraction(1, 4)}
    scenarios = [((0, 0, 1), 7), ((1, 0, 1), 7), ((0, 0, 0), 3)]
    witnesses = []
    for sides, prior_size in scenarios:
        root = {}
        reference = {}
        for origins in product(*(range(len(cycles[side])) for side in sides)):
            for steps in product(probability, repeat=len(origins)):
                rows = [tuple(cycles[side][(i + d) % len(cycles[side])] for d in (0, step))
                        for side, i, step in zip(sides, origins, steps)]
                tapes = tuple(x for row in rows for x in row)
                if any(a == b for a, b in zip(tapes, tapes[1:])):
                    continue
                assert tapes not in root and tapes not in reference
                component = prod(probability[step] for step in steps)
                root[tapes] = component / (prior_size * (prior_size - 1) ** (len(sides) - 1))
                reference[tapes] = component / prod(len(cycles[side]) for side in sides)
        total_root = sum(root.values())
        total_reference = sum(reference.values())
        assert {k: v / total_root for k, v in root.items()} == {
            k: v / total_reference for k, v in reference.items()}
        witnesses.append({"cycles": sides, "start_pool": prior_size, "legal_tapes": len(root),
                          "probability_of_stratum": str(total_root),
                          "reference_acceptance": str(total_reference)})
    return {"finite_reference_witnesses": witnesses}


def check_steps(batch: np.ndarray, physical: list, chart: list[int], sites: list[list[int]],
                target: str | None, allowed: set[int], supplied_law: bool,
                restrict_target: bool, changed_row: int | None = None) -> tuple[int, int]:
    inverse = np.argsort(chart)
    changed = 0
    target_edges = 0
    no_dupes(batch, physical)
    assert sorted(chart) == list(range(83))
    for label, panel, positions, row_sites in zip(
            PANELS, physical, np.split(batch, split_widths(physical), axis=1), sites):
        if label == target and restrict_target:
            assert all(site < 41 for site in row_sites)
        for r, (indices, start) in enumerate(zip(panel.native_rows, row_sites, strict=True)):
            labels = inverse[positions[:, indices]]
            assert 0 <= start < 83
            if not supplied_law:
                assert len(batch) == 1
                assert labels[0, 0] == start
            same_cycle = (labels >= 41) == (start >= 41)
            assert np.all(same_cycle)
            steps = np.diff(labels, axis=1) % (41 + (start >= 41))
            if label == target and not supplied_law:
                legal = allowed if changed_row in (None, r) else {1, 2}
                assert set(np.unique(steps)).issubset(legal)
                target_edges += steps.size
                changed += int(np.count_nonzero(steps >= 5))
            else:
                assert np.all((steps == 1) | (steps == 2))
    return changed, target_edges


def verify(cohort: str) -> dict:
    start = perf_counter()
    physical, _ = independent_layout()
    frame = views(physical, "common_successors")
    cuts = split_widths(physical)
    data = json.loads((RESULTS / f"power_{cohort}.json").read_text())
    assert data["cohort"] == cohort
    cache = checked_bulk(data)
    packets = cache[f"power_{cohort}_packets.npy"]
    measures = cache[f"power_{cohort}_scores.npy"]
    totals = Counter()
    histogram_checks = 0
    rebuilt_packets = 0
    max_error = 0.
    changed = 0
    target_edges = 0
    for case, record in enumerate(data["case_records"]):
        assert record["case"] == case
        target = record["target"]
        assert np.array_equal(packets[case, 0, 0], packets[case, 1, 0])
        legal = ({1, 2} if data["q"] == 0 else {5, 6} if data["q"] == 1
                 else {1, 2, 5, 6})
        wrong, n = check_steps(packets[case, 0, :1], physical, record["chart"],
                               record["sites"], target, legal, False, data["alternative_source"])
        changed += wrong
        target_edges += n
        for i, label in enumerate(NULLS):
            batch = packets[case, i]
            if label == "supplied_law":
                check_steps(batch[1:], physical, record["chart"], record["sites"], None,
                            {1, 2}, True, False)
            else:
                histogram_checks += audited_histograms(batch, physical, True)
            original = measures[case, i]
            independent = audit_scores(batch, frame, cuts)
            rebuilt_packets += len(batch)
            max_error = max(max_error, float(np.nanmax(np.abs(independent - original))))
            assert max_error < TOLERANCE
            assert np.array_equal(independent[:, 0, :, 1], independent[:, 1, :, 1], equal_nan=True)
            result = picked_stats(independent, frame)
            compare_dict(result, record[label])
            candidate = result["winner"]
            called = result["hits"]["gap"] is not None and result["hits"]["gap"] <= 9
            totals[label, target, "n"] += 1
            totals[label, target, "same_worst"] += candidate is not None
            totals[label, target, "target_worst"] += candidate == target
            totals[label, target, "calls"] += called
            totals[label, target, "target_calls"] += called and candidate == target
    for label, record in data["summary"].items():
        for key, n in record["overall"].items():
            assert sum(totals[label, target, key] for target in PANELS) == n
        for target, row in record["by_target"].items():
            for key, n in row.items():
                assert totals[label, target, key] == n
    return {"cohort": cohort, "histograms_checked": histogram_checks,
            "conditional_support_packets": data["completed"] * (packets.shape[2] - 1),
            "packets_rescored": rebuilt_packets, "maximum_score_difference": max_error,
            "changed_target_edges": changed, "target_edges": target_edges,
            "seconds": perf_counter() - start, **finite_reference()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohorts", nargs="+", choices=COHORTS)
    args = parser.parse_args()
    for cohort in args.cohorts:
        receipt = verify(cohort)
        body = json.dumps(receipt, sort_keys=True) + "\n"
        (RESULTS / f"power_replay_{cohort}.json").write_text(body)
        print(body, end="", flush=True)
