"""Verify shared renaming via equality masks and maximum compatible edge sets."""

import json
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter

from replay import independent_atlas, physical_bodies
from screen import ORDER, OUTPUT, write_receipt
from shared_map import seed_case

OPENING = 24


def masks(row):
    seen = defaultdict(int)
    for pos, rank in enumerate(row):
        seen[rank] |= 1 << pos
    return seen


def row_graphs(bodies, starts, width):
    cohort = defaultdict(list)
    row_masks = {}
    for s in starts:
        for i, body in enumerate(bodies):
            row = body[s:s + width]
            equality = masks(row)
            row_masks[s, i] = (row, equality)
            cohort[tuple(sorted(equality.values()))].append((s, i))
    edges = defaultdict(list)
    for group in cohort.values():
        for (s, i), (t, j) in combinations(group, 2):
            if s != t:
                edges[s, t].append((i, j))
    return edges, row_masks


def allowed(first, second, source, target, row_masks):
    x, y = first
    a, b = second
    if x == a or y == b:
        return False
    left, _ = row_masks[source, x]
    right, _ = row_masks[target, y]
    _, left_equality = row_masks[source, a]
    _, right_equality = row_masks[target, b]
    return all(left_equality.get(g, 0) == right_equality.get(h, 0) for g, h in zip(left, right))


def exact_graph(edges, s, t, row_masks):
    local = [0] * len(edges)
    global_ = [0] * len(edges)
    for first, second in combinations(range(len(edges)), 2):
        i, j = edges[first]
        x, y = edges[second]
        if i != x and j != y:
            local[first] |= 1 << second
            if allowed(edges[first], edges[second], s, t, row_masks):
                global_[first] |= 1 << second

    moved = [i != j for i, j in edges]

    def largest(adjacency):
        best = (0, 0)
        pending = [((1 << len(edges)) - 1, 0, 0)]
        while pending:
            candidates, n, k = pending.pop()
            best = max(best, (n, k))
            while candidates:
                bound = bin(candidates).count("1")
                if (n + bound, k + bound) <= best:
                    break
                first = candidates & -candidates
                candidates -= first
                index = first.bit_length() - 1
                pending.append((candidates & adjacency[index], n + 1, k + moved[index]))
        return best

    raw, _ = largest(local)
    compatible, moved = largest(global_)
    return raw, compatible, moved


def validate_assignment(bodies, s, t, width, assignment):
    assert len({i for i, _ in assignment}) == len({j for _, j in assignment}) == len(assignment)
    first = tuple(rank for i, _ in assignment for rank in bodies[i][s:s + width])
    second = tuple(rank for _, j in assignment for rank in bodies[j][t:t + width])
    assert sorted(masks(first).values()) == sorted(masks(second).values())
    return sum(i != j for i, j in assignment)


def replay_mask(arcs, bodies, case):
    rng = Random(f"W230|atlas-masked|{case}")
    new, attempts = [], []
    for track, body in zip(ORDER, bodies):
        free = [position for position in range(OPENING, len(body)) if not any(
            (track == left and s <= position < u) or (track == right and t <= position < v)
            for _, left, s, u, right, t, v in arcs
        )]
        bag = [body[position] for position in free]
        for attempt in range(1, 10_001):
            order = list(range(len(bag)))
            rng.shuffle(order)
            filled = dict(zip(free, (bag[i] for i in order)))
            row = tuple(filled.get(i, glyph) for i, glyph in enumerate(body))
            if all(a != b for a, b in zip(row, row[1:])):
                assert sorted(row) == sorted(body)
                new.append(row)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError("Independent atlas-masked sampler reached its cap")
    return tuple(new), attempts


def main():
    began = perf_counter()
    receipt = json.loads((OUTPUT / "shared_map.json").read_text())
    bodies = physical_bodies()
    starts = range(OPENING, min(map(len, bodies)) - 24)
    catalogue = independent_atlas()
    lags = {abs(s - t) for _, _, s, _, _, t, _ in catalogue}

    for case, truth in enumerate(receipt["qualification"]):
        (s, t), planted, _, attempts, packets = seed_case(case)
        assert truth["starts"] == [s, t] and truth["track_map"] == planted and truth["attempts"] == attempts
        for packet, expected in zip(packets, truth["results"]):
            edges, rows = row_graphs(packet, (s, t), 25)
            assert tuple(expected[:3]) == exact_graph(edges[s, t], s, t, rows)
            assert validate_assignment(packet, s, t, 25, expected[3]) == expected[2]
    evaluated = 0
    for width in receipt["widths"]:
        groups, rows = row_graphs(bodies, starts, width)
        hist = {arm: Counter() for arm in ("atlas", "absent")}
        found = {arm: {} for arm in hist}
        for s, t in combinations(starts, 2):
            raw, shared, moved = exact_graph(groups.get((s, t), []), s, t, rows)
            arm = "atlas" if t - s in lags else "absent"
            strict = shared == 9 and moved >= 3 and len({row[s:s + width] for row in bodies}) >= 7
            hist[arm][raw, shared, moved, strict] += 1
            evaluated += 1
            if width == 25 and raw:
                found[arm][s, t] = (raw, shared, moved, strict)
        assert receipt["eye"][str(width)] == {
            arm: [[*state, count] for state, count in sorted(values.items())]
            for arm, values in hist.items()
        }
        if width == 25:
            for arm, records in receipt["width_25_nonempty_pair_records"].items():
                assert {(s, t): (a, b, m, strict) for s, t, a, b, m, strict, _ in records} == found[arm]
                for s, t, _, _, moved, _, assignment in records:
                    assert moved == validate_assignment(bodies, s, t, width, assignment)
    values = []
    for case, (score, attempts) in enumerate(receipt["mask_null"]):
        packet, replayed = replay_mask(catalogue, bodies, case)
        assert replayed == attempts
        graph, rows = row_graphs(packet, starts, 25)
        best = max((exact_graph(edges, s, t, rows)[1] for (s, t), edges in graph.items()
                    if t - s in lags), default=0)
        assert score == best
        values.append(best)
    observed = receipt["observed_max_atlas"]
    assert receipt["tail"]["numerator"] == 1 + sum(score >= observed for score in values)
    assert receipt["tail"]["denominator"] == 1 + len(values)
    write_receipt("shared_map_replay.json", {
        "qualification_packets_replayed": 48, "eye_pair_width_graphs": evaluated,
        "masked_packets_replayed": len(values), "elapsed_seconds": perf_counter() - began,
    })


if __name__ == "__main__":
    main()
