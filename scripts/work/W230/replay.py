"""Rebuild the two menus and replay W230 scores with independent routines."""

import argparse
import json
from collections import Counter
from itertools import permutations
from pathlib import Path
from random import Random
from time import perf_counter

from screen import OUTPUT, qualification_case, run_native, write_receipt
from work.W086.replay import physical_panels

ROOT = Path(__file__).resolve().parents[3]
TRACKS = tuple(range(9))
WIDTH = 25
OPENING = 24
PAIR_ARMS = ("atlas", "absent")
FIELDS = ("pairs", "sorted_equal", "exact", "raw_near", "near", "proper_near")


def independent_atlas():
    path = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
    table = path.read_text().split("## Passage table")[1].split("## Context termination table")[0]
    endpoints = []
    for line in table.splitlines():
        if not line.startswith("| P"):
            continue
        pid, spans, signed, width, *_ = [cell.strip() for cell in line.split("|")[1:-1]]
        first, second = [part.split(" [") for part in spans.split(" / ")]
        s, e = (int(value) for value in first[1][:-1].split(","))
        t, f = (int(value) for value in second[1][:-1].split(","))
        assert t - s == int(signed) and e - s == f - t == int(width)
        endpoints.append((pid, first[0], s, e, second[0], t, f))
    assert len(endpoints) == 18
    return endpoints


def menus(bodies, offsets, width=WIDTH):
    low, high = OPENING, min(map(len, bodies)) - width
    atlas, absent = [], []
    for start in range(low, high):
        for lag in range(1, high - start + 1):
            (atlas if lag in offsets else absent).append([start, start + lag])
    return {"atlas": atlas, "absent": absent}


def physical_bodies():
    return tuple(tuple(cell[3] for cell in track[1:])
                 for track in physical_panels().values())


def windows_at(bodies, start, width=WIDTH):
    return tuple(body[start:start + width] for body in bodies)


def mismatch_matrix(first, second):
    return [[sum(a != b for a, b in zip(row, other)) for other in second] for row in first]


def evaluate(matrix, permutation):
    distances = [matrix[i][j] for i, j in enumerate(permutation)]
    return (len(distances) - distances.count(0), sum(distances),
            sum(i == j for i, j in enumerate(permutation)))


def subset_minimum(matrix):
    # State indexes an exact set of already used destination tracks.
    # The number of occupied bits is the next source track.
    full = (1 << len(matrix)) - 1
    best = [None] * (full + 1)
    best[0] = (0, 0, 0)
    for mask in range(full):
        cost = best[mask]
        assert cost is not None
        source = bin(mask).count("1")
        for dest, distance in enumerate(matrix[source]):
            bit = 1 << dest
            if mask & bit:
                continue
            index = mask | bit
            candidate = (cost[0] + (distance != 0), cost[1] + distance, cost[2] + (source == dest))
            if best[index] is None or candidate < best[index]:
                best[index] = candidate
    return best[full]


def brute_minimum(matrix):
    minimum = (10, 0, 0)
    for assignment in permutations(TRACKS):
        score = evaluate(matrix, assignment)
        if score < minimum:
            minimum = score
    return minimum


def replay_row(first, second, observed, brute=False):
    matrix = mismatch_matrix(first, second)
    mapping = observed[8:]
    assert sorted(mapping) == list(TRACKS)
    optimum = subset_minimum(matrix)
    assert optimum == evaluate(matrix, mapping)
    assert observed[2:5] == [len(set(first)), len(set(second)), int(Counter(first) == Counter(second))]
    assert observed[5:8] == [9 - optimum[0], optimum[1], 9 - optimum[2]]
    if brute:
        assert brute_minimum(matrix) == optimum
    return optimum


def independent_counts(bodies, groups):
    # At least eight common rows counting multiplicity is necessary for every
    # potential hit. Enumerate partial row identities first, then grade by DP.
    available = {s for pairs in groups.values() for pair in pairs for s in pair}
    blocks = {start: windows_at(bodies, start) for start in available}
    bags = {start: Counter(block) for start, block in blocks.items()}
    counts = {}
    survivors = set()
    for arm, pairs in groups.items():
        total = dict.fromkeys(FIELDS, 0)
        total["pairs"] = len(pairs)
        for s, t in pairs:
            left, right = bags[s], bags[t]
            possible_whole = sum(min(number, right[row]) for row, number in left.items() if row in right)
            if possible_whole < 8:
                continue
            bad, edits, fixed = subset_minimum(mismatch_matrix(blocks[s], blocks[t]))
            assert possible_whole == 9 - bad
            equal = left == right
            raw_near = bad <= 1 and edits <= 2
            mask = len(left) >= 7 and len(right) >= 7 and fixed <= 6
            total["sorted_equal"] += equal
            total["exact"] += equal and mask
            total["raw_near"] += raw_near
            total["near"] += raw_near and mask
            total["proper_near"] += raw_near and mask and bad == 1
            if equal or raw_near:
                survivors.add((s, t))
        counts[arm] = total
    return counts, survivors


def test_edge_cases(lags):
    s, t = 24, 49
    def make_row(track):
        return tuple((7 * i + track) % 83 for i in range(25))

    unique = tuple(make_row(i) for i in TRACKS)
    exchanged = (unique[1], unique[0], *unique[2:])
    triple = (*unique[:7], unique[0], unique[0])
    two_pairs = (*unique[:7], unique[0], unique[1])
    six = (*unique[:6], *unique[:3])
    relabelled = (*unique[1:], unique[0])
    fixtures = (
        (unique, unique, [9, 0, 0], False),
        (unique, exchanged, [9, 0, 2], False),
        (triple, triple, [9, 0, 3], True),
        (two_pairs, two_pairs, [9, 0, 4], True),
        (six, six, [9, 0, 6], False),
        (unique, relabelled, [9, 0, 9], True),
    )
    filler = tuple((80 + i % 2) for i in range(s))
    packets = [(tuple(filler + a + b for a, b in zip(left, right)), False, (s, t))
               for left, right, _, _ in fixtures]
    reports = run_native(packets, sorted(lags))
    for (first, second, expected, exact), result in zip(fixtures, reports):
        row, = result["rows"]
        replay_row(first, second, row, brute=True)
        assert row[5:8] == expected
        assert bool(result["counts"]["atlas"]["exact"]) == exact
    return len(fixtures)


def qualify():
    start = perf_counter()
    atlas = independent_atlas()
    lags = {abs(t - s) for _, _, s, _, _, t, _ in atlas}
    receipt = json.loads((OUTPUT / "qualification.json").read_text())
    verified = 0
    for case, saved in enumerate(receipt["cases"]):
        current, packets = qualification_case(case)
        assert all(saved[key] == value for key, value in current.items())
        groups = menus(packets[0], lags)
        for arm, packet in enumerate(packets):
            s, t = current["starts"]
            result = saved["arms"][arm]
            observed, = [row for row in result["rows"] if row[:2] == [s, t]]
            first, second = windows_at(packet, s), windows_at(packet, t)
            replay_row(first, second, observed)
            matrix = mismatch_matrix(first, second)
            truth = evaluate(matrix, current["mapping"])
            if arm == 0:
                assert truth[:2] == (0, 0)
            elif arm == 1:
                assert truth[0] == 2 and truth[1] > 2
            elif arm == 2:
                assert truth[:2] == (1, current["near_edits"])
            else:
                assert truth[:2] == ((1, 3) if current["near_edits"] == 1 else (2, 2))
            for body in packet:
                assert not any(a == b for a, b in zip(body, body[1:]))
            counts, survivors = independent_counts(packet, groups)
            assert counts == result["counts"]
            assert survivors == {tuple(row[:2]) for row in result["rows"] if row[4] or (row[5] >= 8 and row[6] <= 2)}
            verified += 1
    extra = test_edge_cases(lags)
    assert verified == 96
    write_receipt("qualification_replay.json", {
        "packets": verified, "all_nominal_assignments_and_menu_counts_agree": True,
        "extra_edge_cases_brute_forced": extra, "elapsed_seconds": perf_counter() - start,
    })


def redraw(bodies, case):
    rng = Random(f"W230|histogram|{case}")
    packet = []
    attempts = []
    for body in bodies:
        prefix, suffix = body[:OPENING], body[OPENING:]
        for attempt in range(1, 10_001):
            sequence = list(suffix)
            rng.shuffle(sequence)
            result = prefix + tuple(sequence)
            if all(a != b for a, b in zip(result, result[1:])):
                assert sorted(result) == sorted(body)
                packet.append(result)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError("Independent null reconstruction reached the cap")
    return tuple(packet), attempts


def eye():
    began = perf_counter()
    receipt = json.loads((OUTPUT / "primary.json").read_text())
    bodies = physical_bodies()
    assert tuple(map(len, bodies)) == tuple(receipt["body_lengths"])
    atlas = independent_atlas()
    lags = {abs(t - s) for _, _, s, _, _, t, _ in atlas}
    groups = menus(bodies, lags)
    assert groups == receipt["geometry"]["pairs"]
    atlas_pairs = [[pid, min(s, t), max(s, t)] for pid, _, s, _, _, t, _ in atlas]
    assert atlas_pairs == receipt["geometry"]["atlas_coordinate_pairs_all"]
    assert [row for row in atlas_pairs if row[1:] in groups["atlas"]] == receipt["geometry"]["atlas_coordinate_pairs_eligible"]
    for arm, pairs in groups.items():
        overlap = receipt["geometry"]["overlap"][arm]
        assert overlap["starts_used"] == sorted({start for pair in pairs for start in pair})
        sizes = [len(set(range(s, s + WIDTH)) & set(range(t, t + WIDTH))) for s, t in pairs]
        assert overlap["overlapping_windows"] == sum(n > 0 for n in sizes)
        assert overlap["overlap_cell_counts_one_track"] == dict(Counter(map(str, sizes)))
        assert overlap["pairs_by_offset"] == dict(Counter(str(t - s) for s, t in pairs))
    observed = receipt["eye"]
    counts, candidates = independent_counts(bodies, groups)
    assert counts == observed["counts"]
    assert {tuple(row[:2]) for row in observed["rows"]} == {tuple(pair) for pairs in groups.values() for pair in pairs}
    assert len(observed["rows"]) == sum(map(len, groups.values()))
    witnesses = []
    for row in observed["rows"]:
        s, t = row[:2]
        survivor = (s, t) in candidates
        first, second = windows_at(bodies, s), windows_at(bodies, t)
        replay_row(first, second, row, brute=survivor)
        if survivor:
            witnesses.append({
                "starts": [s, t], "whole": row[5], "edits": row[6], "moved": row[7],
                "permutation": row[8:], "left_rows": first, "right_rows": second,
            })
    null = []
    for case, result in enumerate(receipt["histogram_shuffles"]):
        packet, attempts = redraw(bodies, case)
        assert result["attempts"] == attempts
        counts, surviving = independent_counts(packet, groups)
        assert counts == result["counts"]
        assert surviving == {tuple(row[:2]) for row in result["rows"]}
        null.append(counts["atlas"]["exact"])
    value = observed["counts"]["atlas"]["exact"]
    inclusive = 1 + sum(n >= value for n in null)
    assert receipt["tail"] == {"numerator": inclusive, "denominator": 400, "p": inclusive / 400}
    assert len(null) == 399
    write_receipt("primary_replay.json", {
        "framed_trigrams": sum(len(body) + 1 for body in bodies),
        "physical_eye_cells": 3 * sum(len(body) + 1 for body in bodies),
        "ordered_track_pairs_per_offset_pair": 81,
        "coordinate_pairs": {arm: len(rows) for arm, rows in groups.items()},
        "eye_assignments_replayed": len(observed["rows"]),
        "eye_survivors_brute_forced": len(witnesses), "witnesses": witnesses,
        "null_packets": len(null), "tail": receipt["tail"],
        "elapsed_seconds": perf_counter() - began,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "eye"))
    args = parser.parse_args()
    (qualify if args.phase == "qualify" else eye)()
