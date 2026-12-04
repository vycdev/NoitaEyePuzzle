"""Recount the exposure ceiling and the diagnostic lower-floor calibration."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from time import perf_counter

import numpy as np

from replay import PANELS, RESULTS, TOLERANCE, independent_layout
from replay_extensions import (
    audit_scores, audited_histograms, checked_bulk, compare_dict, picked_stats,
    split_widths, views,
)
from replay_power import check_steps


COHORTS = ("step_50", "step_100", "common", "alternative_source", "local_row")
FLOORS = (13, 20)


def verify_bounds(shapes: list, edges: tuple, bounds: dict) -> int:
    witnesses = 0
    for p, shape in enumerate(shapes):
        witness = bounds[PANELS[p]]
        target_sites = {b for _, b in edges[0][p]}
        maximum = 0
        for indices, order, kept, incoming in zip(
                shape.native_rows, witness["attaining_traversal"], witness["unmasked_per_row"],
                witness["matched_pairs_per_row"], strict=True):
            assert sorted(order) == list(indices)
            allowed = set(indices) - shape.mask
            assert kept == len(allowed) and incoming == len(allowed & target_sites)
            contribution = len({v for v in allowed}) - bool(allowed)
            assert sum(a in allowed and b in allowed for a, b in zip(order, order[1:])) == contribution
            maximum += contribution
            witnesses += 1
        assert witness["any_within_row_traversal_ceiling"] == maximum
        assert len(target_sites) == witness["matched_pairs"]
        assert witness["without_largest_row"] == len(target_sites) - max(
            witness["matched_pairs_per_row"])
    return witnesses


def verify(cohort: str, critical: bool = False) -> dict:
    start = perf_counter()
    physical, _ = independent_layout()
    frame = views(physical, "common_successors")
    cuts = split_widths(physical)
    data = json.loads((RESULTS / f"coverage_{cohort}.json").read_text())
    witnesses = verify_bounds(physical, frame, data["capacity"])
    assert data["cohort"] == cohort
    cache = checked_bulk(data)
    packets = cache[f"coverage_{cohort}_packets.npy"]
    measures = cache[f"coverage_{cohort}_scores.npy"]
    allowed = ({1, 2} if data["q"] == 0 else {5, 6} if data["q"] == 1
               else {1, 2, 5, 6})
    totals = Counter()
    histogram_checks = 0
    rebuilt_packets = 0
    max_error = 0.
    changed = target_edges = 0
    sampled = Counter()
    reference_added = Counter()
    for j, record in enumerate(data["case_records"]):
        assert record["case"] == j
        target = record["target"]
        row = record["changed_row"]
        if cohort == "local_row":
            burden = data["capacity"][target]["matched_pairs_per_row"]
            assert row == burden.index(max(burden))
        else:
            assert row is None
        batch = packets[j]
        wrong, n = check_steps(batch[:1], physical, record["chart"], record["sites"], target,
                               allowed, False, data["alternative_source"], row)
        changed += wrong
        target_edges += n
        histogram_checks += audited_histograms(batch, physical, True)
        values = measures[j]
        verify_all = critical and (
            cohort in ("common", "alternative_source", "local_row")
            or (cohort == "step_100" and data["capacity"][target]["matched_pairs"] < 20))
        if sampled[target] < 2 or verify_all:
            independent = audit_scores(batch, frame, cuts)
            max_error = max(max_error, float(np.nanmax(np.abs(independent - values))))
            assert max_error < TOLERANCE
            values = independent
            rebuilt_packets += len(batch)
            sampled[target] += 1

        results = {floor: picked_stats(values, frame, floor) for floor in FLOORS}
        small, large = (results[f] for f in FLOORS)
        assert small["reference_candidates"] >= large["reference_candidates"]
        if large["winner"] is not None:
            assert small["winner"] == large["winner"]
            assert small["hits"]["gap"] >= large["hits"]["gap"]
            reference_added["same_winner"] += 1
            if large["hits"]["gap"] <= 9 < small["hits"]["gap"]:
                reference_added["lost_call"] += 1
        for floor, result in results.items():
            compare_dict(result, record["comparisons"][str(floor)])
            candidate = result["winner"]
            called = result["hits"]["gap"] is not None and result["hits"]["gap"] <= 9
            totals[floor, target, "n"] += 1
            totals[floor, target, "calls"] += called
            totals[floor, target, "target_calls"] += called and candidate == target
            totals[floor, target, "wrong_calls"] += called and candidate != target
            totals[floor, target, "no_agreement"] += candidate is None
            totals[floor, target, "target_worst"] += candidate == target
    for floor, record in data["summary"].items():
        for key, n in record["overall"].items():
            assert sum(totals[int(floor), target, key] for target in PANELS) == n
        for target, row in record["by_target"].items():
            for key, n in row.items():
                assert totals[int(floor), target, key] == n
    return {"cohort": cohort, "critical_rescore": critical, "histograms_checked": histogram_checks,
            "ceiling_witness_rows": witnesses, "independent_rescored_packets": rebuilt_packets,
            "all_selector_replays": 2 * len(data["case_records"]) * packets.shape[1],
            "max_score_delta": max_error, "same_winner_references": dict(reference_added),
            "changed_target_edges": changed, "target_edges": target_edges,
            "seconds": perf_counter() - start}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--critical", action="store_true",
                        help="also rescore every case deciding the reduced-floor and locality claims")
    parser.add_argument("cohorts", nargs="+", choices=COHORTS)
    args = parser.parse_args()
    for cohort in args.cohorts:
        receipt = verify(cohort, args.critical)
        body = json.dumps(receipt, sort_keys=True) + "\n"
        (RESULTS / f"coverage_replay_{cohort}.json").write_text(body)
        print(body, end="", flush=True)
