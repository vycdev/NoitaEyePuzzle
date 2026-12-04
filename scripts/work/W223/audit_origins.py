"""Verify reset shifts and replay both robust scores with packed equality masks."""

import random
import time
from itertools import combinations
from operator import eq

from audit import GENERATED, LENGTHS, RESULTS, read_json, read_lines, reconstruct_runes
from audit_comb import check_decision
from audit_histogram import check_histogram
from audit_robust import (
    PAD, all_and_deleted, bin_popcount, independent_profiles_from_counts, project, score_from_margins,
)
from run import write_json

OMITTED = tuple(combinations(range(9), 2))
PAIRS = tuple(combinations(range(9), 2))


def literal_edges(packet):
    rows = []
    for first, second in PAIRS:
        left, right = packet[first], packet[second]
        rows.append([
            sum(map(eq, left, right[lag:])) + sum(map(eq, left[lag:], right))
            for lag in range(1, 101)
        ])
    return rows


def cross_geometry():
    geometry = [[0] * 100 for _ in PAIRS]
    for row, (left, right) in zip(geometry, PAIRS):
        for first in range(LENGTHS[left]):
            for second in range(LENGTHS[right]):
                distance = abs(first - second)
                if 1 <= distance <= 100:
                    row[distance - 1] += 1
    return geometry


def within_geometry():
    counts = [[0] * 100 for _ in LENGTHS]
    for row, length in zip(counts, LENGTHS):
        for first in range(length):
            for second in range(first + 1, min(length, first + 101)):
                row[second - first - 1] += 1
    return all_and_deleted([project(row) for row in counts], OMITTED)


def independent_within(packet, exposures):
    labels = [sum(1 << (PAD * label + t) for t, label in enumerate(body)) for body in packet]
    packed_projection = [
        project([bin_popcount(bits & (bits >> distance)) for distance in range(1, 101)])
        for bits in labels
    ]
    hits = all_and_deleted(packed_projection, OMITTED)
    return [
        [score_from_margins(total[-1], margin[-1], count, pairs)
         for count, pairs in zip(total[:-1], margin[:-1])]
        for total, margin in zip(hits, exposures)
    ]


def verify_origins(record, runes):
    period = record["period"]
    offsets = record["offsets"]
    chart = record["charts"]
    assert len(chart) == period
    assert all(sorted(row) == list(range(83)) for row in chart + record["stationary_chart"])
    assert all(any(chart[(start + shift) % period][:26] != row[:26] for start, row in enumerate(chart))
               for shift in range(1, period))
    assert offsets["aligned"] == [0] * 9
    assert set(offsets["shift_two"]) == set(offsets["shift_four"]) == {0, 1}
    assert sum(offsets["shift_two"]) == 2 and sum(offsets["shift_four"]) == 4
    assert all(a <= b for a, b in zip(offsets["shift_two"], offsets["shift_four"]))
    spread = offsets["spread"]
    assert len(set(spread)) == min(9, period) and max(spread) < period and min(spread) >= 0
    if period == 8:
        assert spread[-1] == spread[0]
    copies = dict(record["copies"])
    assert len(copies) == 2 and len({row[0] for row in record["windows"]}) == 9
    invariant_bins = 0
    for body, (rune, start, attempts) in enumerate(record["windows"]):
        length = LENGTHS[body]
        assert 1 <= attempts <= 16384
        text = runes[rune][start:start + length]
        assert len(text) == length
        pasted = list(text)
        if body in copies:
            donor, receiver = copies[body], copies[body] + 34
            assert 0 <= donor < donor + 28 <= receiver <= length - 28
            for position in range(receiver, receiver + 28):
                pasted[position] = text[position - 34]
        for kind, by_arm in record["encoded"].items():
            if kind == "hist":
                continue
            body_chart = chart if kind != "stationary" else record["stationary_chart"]
            origin = offsets[kind][body] if kind != "stationary" else 0
            for arm, source in (("clean", text), ("copy", pasted)):
                cipher = by_arm[arm][body]
                assert len(cipher) == length and all(a != b for a, b in zip(cipher, cipher[1:]))
                assert all(body_chart[(time + origin) % len(body_chart)].index(label) == letter
                           for time, (letter, label) in enumerate(zip(source, cipher)))
                if kind != "stationary":
                    for lag in range(period, min(101, length), period):
                        assert sum(map(eq, cipher, cipher[lag:])) == sum(map(eq, source, source[lag:]))
                        invariant_bins += 1
    check_histogram({
        "plant": {"copies": record["copies"], "copy_lag": 34, "clean": record["encoded"]["aligned"]["clean"]},
        "null": record["encoded"]["hist"],
    })
    return invariant_bins


def cap_support(case, runes, namespace="W223|origin|hold"):
    rune = runes[case["rune"]]
    length = LENGTHS[case["body"]]
    clear_starts, legal_starts = range(len(rune) - length + 1), set()
    chart_banks = list(case["charts"].values())
    donor = case["donor"]
    for start in clear_starts:
        clear = rune[start:start + length]
        pasted = clear.copy()
        if donor is not None:
            for offset in range(28):
                pasted[donor + 34 + offset] = clear[donor + offset]
        if all(
            chart[t % len(chart)][source[t]] != chart[(t - 1) % len(chart)][source[t - 1]]
            for chart in chart_banks for source in (clear, pasted) for t in range(1, length)
        ):
            legal_starts.add(start)
    randomizer = random.Random(f"{namespace}|{case['index']}|windows|{case['body']}")
    sampled = {randomizer.randrange(len(clear_starts)) for _ in range(16384)}
    assert not sampled & legal_starts
    return {
        "period": case["period"], "index": case["index"], "body": case["body"],
        "eligible_starts": len(legal_starts), "rune_start_menu": len(clear_starts),
        "unique_proposed_starts": len(sampled),
    }


def main():
    start = time.perf_counter()
    first_outputs = (
        (GENERATED / "origin_first_partial.jsonl", GENERATED / "origin_held_out.jsonl"),
        (GENERATED / "origin_clock_first_partial.jsonl", RESULTS / "origin_clock.jsonl"),
        (GENERATED / "origin_null_first_partial.jsonl", RESULTS / "origin_null.jsonl"),
        (GENERATED / "origin_calibration_first.json", RESULTS / "origin_calibration.json"),
    )
    for earlier, current in first_outputs:
        if earlier.exists():
            assert current.read_bytes().startswith(earlier.read_bytes())
    within_exposure = within_geometry()
    cross_exposure = all_and_deleted([project(row) for row in cross_geometry()])
    stored = read_json(RESULTS / "origin_calibration.json")["references"]
    old_cross = read_json(RESULTS / "robust_calibration.json")["references"]
    reference = {}
    for law in ("hist", "stationary"):
        independent = []
        assert stored[law]["robust_cross"] == old_cross[law]["robust_cross"]
        for index, row in enumerate(read_lines(GENERATED / f"robust_cal_{law}.jsonl")):
            sample = row["null"] if law == "hist" else row
            maximum = max(map(max, independent_within(sample["clean"], within_exposure)))
            assert abs(maximum - stored[law]["robust_within"][index]) <= 1e-14
            independent.append(maximum)
        reference[law] = {"robust_cross": old_cross[law]["robust_cross"], "robust_within": independent}

    cases = {}
    for file in ("origin_clock.jsonl", "origin_null.jsonl"):
        for row in read_lines(RESULTS / file):
            cases[(row["period"], row["index"], row["kind"], row["arm"])] = row["outputs"]
    runes = reconstruct_runes()
    max_draws, checked, invariant_bins = 0, 0, 0
    finished = set()
    for record in read_lines(GENERATED / "origin_held_out.jsonl"):
        finished.add((record["period"], record["index"]))
        invariant_bins += verify_origins(record, runes)
        max_draws = max(max_draws, max(attempts for _, _, attempts in record["windows"]))
        for kind, twin in record["encoded"].items():
            for arm, packet in twin.items():
                if arm == "attempts":
                    continue
                stored = cases.pop((record["period"], record["index"], kind, arm))
                for method, radii in (
                    ("robust_within", independent_within(packet, within_exposure)),
                    ("robust_cross", independent_profiles_from_counts(literal_edges(packet), cross_exposure)),
                ):
                    check_decision(list(map(min, zip(*radii))), stored[method], reference, method)
                    checked += 1
    assert not cases
    caps = [cap_support(case, runes) for case in read_lines(GENERATED / "origin_capped.jsonl")]
    capped_layouts = {(case["period"], case["index"]) for case in caps}
    assert not capped_layouts & finished
    assert capped_layouts | finished == {(period, index) for period in (8, 17, 34, 67) for index in range(48)}
    write_json(RESULTS / "origin_audit.json", {
        "seconds": time.perf_counter() - start,
        "within_body_reference_maxima_replayed": 798,
        "held_out_ranks_and_calls_replayed": checked,
        "max_window_attempts": max_draws,
        "same_phase_bins_invariant_to_origin": invariant_bins,
        "capped_layout_witnesses": caps,
    })


if __name__ == "__main__":
    main()
