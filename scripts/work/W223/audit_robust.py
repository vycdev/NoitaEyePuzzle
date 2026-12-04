"""Replay the leave-two detector with packed equality masks and exact margins."""

import math
import time
from itertools import combinations

from audit import (
    GENERATED, LENGTHS, RESULTS, check_sample, read_json, read_lines, reconstruct_runes,
)
from audit_comb import check_decision, check_transplant, independent_pairs
from audit_histogram import check_histogram
from run import write_json

PAD = 256
PAIRS = tuple(combinations(range(9), 2))
OMITTED = tuple(combinations(range(9), 2))
EXCLUDED = tuple(
    tuple(index for index, edge in enumerate(PAIRS) if set(edge) & set(omitted))
    for omitted in OMITTED
)
LAG_GROUPS = tuple(tuple(range(period - 1, 100, period)) for period in range(2, 81))


def bin_popcount(value):
    return bin(value).count("1")


def exact_hits(packet):
    assert max(map(len, packet)) + 100 <= PAD
    labels = [sum(1 << (PAD * label + t) for t, label in enumerate(body)) for body in packet]
    return [
        [
            bin_popcount((labels[first] >> lag) & labels[second])
            + bin_popcount(labels[first] & (labels[second] >> lag))
            for lag in range(1, 101)
        ]
        for first, second in PAIRS
    ]


def project(values):
    return [sum(values[index] for index in multiples) for multiples in LAG_GROUPS] + [sum(values)]


def all_and_deleted(projections, removed_edges=EXCLUDED):
    overall = list(map(sum, zip(*projections)))
    return [
        [whole - removed for whole, removed in zip(
            overall, map(sum, zip(*(projections[edge] for edge in excluded)))
        )]
        for excluded in removed_edges
    ]


def score_from_margins(total_hits, total_pairs, hits, pairs):
    if hits * total_pairs <= total_hits * pairs:
        return 0.0
    misses = pairs - hits
    others_hit = total_hits - hits
    others_miss = total_pairs - pairs - others_hit
    total_misses = total_pairs - total_hits
    total = sum(
        count * math.log((count * total_pairs) / (margin * rows))
        for count, margin, rows in (
            (hits, total_hits, pairs),
            (misses, total_misses, pairs),
            (others_hit, total_hits, total_pairs - pairs),
            (others_miss, total_misses, total_pairs - pairs),
        )
        if count
    )
    return total / total_pairs


def independent_profiles_from_counts(counts, exposures):
    rows = all_and_deleted([project(row) for row in counts])
    return [
        [score_from_margins(hits[-1], pairs[-1], on_hits, on_pairs)
         for on_hits, on_pairs in zip(hits[:-1], pairs[:-1])]
        for hits, pairs in zip(rows, exposures)
    ]


def independent_profiles(packet, exposures):
    return independent_profiles_from_counts(exact_hits(packet), exposures)


def verify_witness(packet, modified, result, profile, reference_profile):
    witness = result["witness"]
    assert len(witness) == 7 and all(packet[body] == modified[body] for body in witness)
    omitted = tuple(body for body in range(9) if body not in witness)
    position = OMITTED.index(omitted)
    assert profile[position] == reference_profile[position]
    assert all(min(after) <= max(before) for after, before in zip(zip(*profile), zip(*reference_profile)))


def main():
    start = time.perf_counter()
    runes = reconstruct_runes()
    geometry = [[0] * 100 for _ in PAIRS]
    for index, (first, second) in enumerate(PAIRS):
        for left in range(LENGTHS[first]):
            for right in range(LENGTHS[second]):
                distance = abs(left - right)
                if 1 <= distance <= 100:
                    geometry[index][distance - 1] += 1
    exposures = all_and_deleted([project(row) for row in geometry])
    recorded = read_json(RESULTS / "robust_calibration.json")
    reference = {}
    for law in ("hist", "stationary"):
        bank = []
        for index, row in enumerate(read_lines(GENERATED / f"robust_cal_{law}.jsonl")):
            if law == "hist":
                check_sample(runes, row["plant"])
                check_histogram(row)
                packet = row["null"]["clean"]
            else:
                check_sample(runes, row)
                packet = row["clean"]
            if index < 4:
                cells = independent_pairs(packet, True)
                assert exact_hits(packet) == [hits for hits, _ in cells]
                assert geometry == [pairs for _, pairs in cells]
            observed = max(map(max, independent_profiles(packet, exposures)))
            expected = recorded["references"][law]["robust_cross"][index]
            assert abs(observed - expected) <= 1e-14
            bank.append(observed)
        reference[law] = {"robust_cross": bank}

    receipt = read_json(RESULTS / "robust.json")
    observed = {(row["period"], row["index"], row["kind"], row["arm"]): row for row in receipt["rows"]}
    witnesses, correct = 0, 0
    for sample in read_lines(GENERATED / "robust_held_out.jsonl"):
        plant, stationary = sample["clock"], sample["stationary"]
        check_sample(runes, plant)
        check_sample(runes, stationary)
        check_histogram({"plant": plant, "null": sample["hist"]})
        check_transplant({**sample, "layout": sample["layout"][:2]})
        check_transplant({**sample, "cross": sample["three"]}, 3)
        period, index = plant["period"], plant["index"]
        for kind in ("clock", "stationary", "hist"):
            clear = sample[kind]["clean"]
            clear_profile = independent_profiles(clear, exposures)
            for arm, packet in (
                ("clean", clear), ("within_copy", sample[kind]["copy"]),
                ("cross_copy", sample["cross"][kind]), ("three_copy", sample["three"][kind]),
            ):
                row = observed.pop((period, index, kind, arm))
                profile = clear_profile if arm == "clean" else independent_profiles(packet, exposures)
                if arm in ("within_copy", "cross_copy"):
                    verify_witness(clear, packet, row, profile, clear_profile)
                    witnesses += 1
                else:
                    assert row["witness"] is None
                result = row["outputs"]["robust_cross"]
                check_decision(list(map(min, zip(*profile))), result, reference, "robust_cross")
                correct += kind == "clock" and result["call"] == period

    assert not observed
    write_json(RESULTS / "robust_audit.json", {
        "seconds": time.perf_counter() - start,
        "clean_reference_maxima_replayed": 798,
        "held_out_ranks_and_calls_replayed": 1152,
        "untouched_subset_witnesses": witnesses,
        "per_candidate_bound_checks": 79 * witnesses,
        "exact_clock_calls": correct,
    })


if __name__ == "__main__":
    main()
