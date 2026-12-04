"""Rebuild independent-origin candidate edges and verify the largest cliques."""

import json
import signal
from collections import defaultdict
from itertools import permutations
from time import perf_counter

from origin_map import make_case
from replay import independent_atlas, physical_bodies
from screen import OUTPUT, write_receipt
from shared_map_replay import masks, replay_mask

TRACKS = 9
OPENING = 24


def graph(packet, width):
    rows = {}
    types = defaultdict(list)
    for i, body in enumerate(packet):
        for start in range(OPENING, len(body) - width + 1):
            site = (i, start)
            row = body[start:start + width]
            equality = masks(row)
            rows[site] = (row, equality)
            types[tuple(sorted(equality.values()))].append(site)
    edges = [(*left, *right) for group in types.values() for left, right in permutations(group, 2)]
    neighbors = [0] * len(edges)
    bits = [1 << i for i in range(len(edges))]
    neighborhoods = [(rows[i, s], rows[j, t]) for i, s, j, t in edges]
    compatible_pairs = 0
    for first, (x, _, y, _) in enumerate(edges):
        (source, _), (target, _) = neighborhoods[first]
        arrows = tuple(dict(zip(source, target)).items())
        for second in range(first + 1, len(edges)):
            i, _, j, _ = edges[second]
            if x == i or y == j:
                continue
            (_, other_source), (_, other_target) = neighborhoods[second]
            for a, b in arrows:
                if other_source.get(a, 0) != other_target.get(b, 0):
                    break
            else:
                compatible_pairs += 1
                neighbors[first] |= bits[second]
                neighbors[second] |= bits[first]
    return rows, edges, neighbors, compatible_pairs


def verify_given(rows, witness, strict=False):
    assert len({i for i, _, _, _ in witness}) == len({j for _, _, j, _ in witness}) == len(witness)
    assert all((i, s) != (j, t) for i, s, j, t in witness)
    left = [rows[i, s][0] for i, s, _, _ in witness]
    right = [rows[j, t][0] for _, _, j, t in witness]
    a = tuple(glyph for row in left for glyph in row)
    b = tuple(glyph for row in right for glyph in row)
    assert sorted(masks(a).values()) == sorted(masks(b).values())
    moved = sum(i != j for i, _, j, _ in witness)
    if strict:
        assert len(witness) == TRACKS and len(set(left)) >= 7 and moved >= 3
    return len(witness), moved


def max_by_track(rows, edges, adjacency):
    grouped = [0] * TRACKS
    for index, (i, _, _, _) in enumerate(edges):
        grouped[i] |= 1 << index
    best = (0, 0)
    strict = False

    def search(eligible, chosen, moved):
        nonlocal best, strict
        n = len(chosen)
        best = max(best, (n, moved))
        if n == TRACKS and moved >= 3:
            strict |= len({rows[i, s][0] for i, s, _, _ in (edges[k] for k in chosen)}) >= 7
        groups = [eligible & group for group in grouped if eligible & group]
        if not groups:
            return
        upper = n + len(groups)
        if (upper, moved + len(groups)) <= best and (upper < TRACKS or strict):
            return
        options = min(groups, key=lambda group: bin(group).count("1"))
        remaining = eligible ^ options
        search(remaining, chosen, moved)
        while options:
            active = options & -options
            options ^= active
            k = active.bit_length() - 1
            i, _, j, _ = edges[k]
            search(remaining & adjacency[k], (*chosen, k), moved + (i != j))

    search((1 << len(edges)) - 1, (), 0)
    return best, strict


def check(packet, width, report):
    rows, edges, adjacency, pairs = graph(packet, width)
    assert [len(rows), len(edges), pairs] == [report["windows"], report["candidate_edges"],
                                             report["compatible_pairs"]]
    limit, qualifies = max_by_track(rows, edges, adjacency)
    assert limit == tuple(report["maximum"]) == verify_given(rows, report["witness"])
    assert qualifies == bool(report["strict"])
    if qualifies:
        verify_given(rows, report["strict"], strict=True)
    return rows


def main():
    signal.alarm(600)
    began = perf_counter()
    receipt = json.loads((OUTPUT / "origin_map.json").read_text())
    for case, truth in enumerate(receipt["qualification"]):
        planted, _, attempts, shared, independent = make_case(case)
        assert planted == truth["planted"] and attempts == truth["attempts"]
        rows = check(shared, 25, truth["shared"])
        verify_given(rows, planted, strict=True)
        check(independent, 25, truth["independent"])
    bodies = physical_bodies()
    for width in (20, 25):
        check(bodies, width, receipt["eye"][str(width)])
    atlas = independent_atlas()
    values = []
    for case, report in enumerate(receipt["masked_null"]):
        packet, attempts = replay_mask(atlas, bodies, case)
        assert attempts == report["attempts"]
        check(packet, 25, report)
        values.append(report["maximum"][0])
    found = receipt["eye"]["25"]["maximum"][0]
    assert receipt["tail_25"]["numerator"] == 1 + sum(score >= found for score in values)
    assert receipt["tail_25"]["denominator"] == 1 + len(values)
    write_receipt("origin_map_replay.json", {
        "qualified_packets": 32, "eye_widths": [20, 25],
        "masked_packets": len(values), "elapsed_seconds": perf_counter() - began,
    })
    signal.alarm(0)


if __name__ == "__main__":
    main()
