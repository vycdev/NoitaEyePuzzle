"""Optimize the source-free joint transfer capacity without constructing a chart."""

import heapq
import json
import random
from collections import Counter
from dataclasses import dataclass
from itertools import accumulate, combinations, product
from time import perf_counter, process_time

from chart_certificate import PrefixVerifier, RowSpace, add_scaled, equality, signature
from replay import OUT, P, PANELS, STARTS, physical_bodies
from threshold_controls import independent_capacity


MODES = ("placements", "distinct_edges")
NODE_CAP = 20_000
CPU_CAP = 720


@dataclass
class EventGroup:
    direct: dict
    offsets: dict
    counts: list
    edges: list


def coefficient_rows(training, transfer, prime):
    direct = {}
    for symbol, coefficient in zip((*transfer, *training), (-1, 1, 1, -1)):
        add_scaled(direct, {symbol: 1}, coefficient, prime)
    before = {} if transfer[0] == training[0] else equality(transfer[0], training[0])
    after = {} if transfer[1] == training[1] else equality(transfer[1], training[1])
    add_scaled(after, before, -1, prime)
    return direct, after


def grouped_rows(left, right_pair, prime):
    calibration = set(zip(left[:2], left[1:3]))
    groups = {}
    for panel, wire in enumerate(right_pair):
        for training, transfer in zip(zip(left, left[1:]), zip(wire, wire[1:])):
            direct, offsets = coefficient_rows(training, transfer, prime)
            key = signature(direct, prime)
            if key not in groups:
                groups[key] = EventGroup(direct, offsets, [0, 0], [set(), set()])
            groups[key].counts[panel] += 1
            if transfer not in calibration:
                groups[key].edges[panel].add(transfer)
    return list(groups.values())


def indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def support_score(groups, mask, mode):
    if mode == "placements":
        first = second = 0
        for i in indices(mask):
            group = groups[i]
            first += group.counts[0]
            second += group.counts[1]
        return min(first, second)
    left = set()
    right = set()
    for i in indices(mask):
        group = groups[i]
        left.update(group.edges[0])
        right.update(group.edges[1])
    return independent_capacity(left, right)


def conflict_core(groups, mask, prime):
    selected = list(indices(mask))
    space = RowSpace([groups[i].direct for i in selected], prime)
    glyphs = sorted({glyph for i in selected for glyph in groups[i].direct})
    for first, second in combinations(glyphs, 2):
        forbidden = equality(first, second)
        if not space.project(forbidden):
            verifier = PrefixVerifier([groups[i].offsets for i in selected], prime)
            weights = verifier.witness(forbidden, [])
            return [selected[j] for j, _ in weights]
    return []


def solve(groups, mode, prime, deadline):
    mask = (1 << len(groups)) - 1
    if mode == "distinct_edges":
        mask = sum(1 << i for i, group in enumerate(groups) if any(group.edges))
    raw_score = support_score(groups, mask, mode)
    seen = {mask}
    queue = [(-raw_score, mask)]
    nodes = 0
    branches = Counter()
    while queue:
        if nodes >= NODE_CAP or process_time() >= deadline:
            return {"status": "cap", "frontier_upper_bound": -queue[0][0], "raw_ceiling": raw_score,
                    "nodes": nodes, "conflict_core_sizes": branches}
        negative_score, subset = heapq.heappop(queue)
        nodes += 1
        if negative_score == 0:
            # The empty set always attains zero in the relaxation.
            return {"status": "complete", "relaxed_optimum": 0, "raw_ceiling": raw_score,
                    "nodes": nodes, "conflict_core_sizes": branches}
        core = conflict_core(groups, subset, prime)
        if not core:
            return {"status": "complete", "relaxed_optimum": -negative_score, "raw_ceiling": raw_score,
                    "nodes": nodes, "conflict_core_sizes": branches}
        branches[len(core)] += 1
        for i in core:
            child = subset ^ (1 << i)
            if child not in seen:
                heapq.heappush(queue, (-support_score(groups, child, mode), child))
                seen.add(child)
    raise AssertionError("the empty system is compatible and has zero support")


def toy_exhaustive(groups, prime):
    vectors = [(0, *tail) for tail in product(range(prime), repeat=prime - 1)]
    available = (1 << len(vectors)) - 1
    separates = [sum(1 << j for j, q in enumerate(vectors) if q[a] != q[b])
                 for a, b in combinations(range(prime), 2)]
    satisfies = [sum(1 << j for j, q in enumerate(vectors) if sum(q[i] * a for i, a in group.direct.items()) % prime == 0)
                 for group in groups]
    result = dict.fromkeys(MODES, 0)
    for subset in range(1 << len(groups)):
        possible = available
        for i in indices(subset):
            possible &= satisfies[i]
        if all(possible & witness for witness in separates):
            for mode in MODES:
                result[mode] = max(result[mode], support_score(groups, subset, mode))
    return result


def toy_controls(deadline):
    rng = random.Random(4201210)
    checked = Counter()
    for prime in (3, 5):
        for case in range(64):
            length = 3 + case % 2
            left = [v % prime for v in accumulate([0] + [rng.randrange(1, prime) for _ in range(length)])]
            if case < 32:
                pair = [[(v + offset) % prime for v in left] for offset in range(1, 3)]
            else:
                pair = [[v % prime for v in accumulate([rng.randrange(prime)] + [rng.randrange(1, prime) for _ in range(length)])]
                        for _ in range(2)]
            groups = grouped_rows(left, pair, prime)
            expected = toy_exhaustive(groups, prime)
            checked["subsets_enumerated"] += 1 << len(groups)
            for mode in MODES:
                result = solve(groups, mode, prime, deadline)
                assert result["status"] == "complete" and result["relaxed_optimum"] == expected[mode]
                checked[f"F{prime}/{mode}"] += 1
    return checked


def main():
    start = perf_counter()
    cpu_start = process_time()
    deadline = cpu_start + CPU_CAP
    tiny = toy_controls(deadline)
    bodies, _ = physical_bodies()
    rows = []
    for first in STARTS:
        for length in (13, 17, 19):
            wire = {p: bodies[p][first - 1:first + length] for p in PANELS}
            for left, right in combinations(PANELS[1:], 2):
                equations = grouped_rows(wire["east1"], (wire[left], wire[right]), P)
                caps = {mode: solve(equations, mode, P, deadline) for mode in MODES}
                rows.append({"start": first, "length": length, "holdouts": [left, right], "upper_bounds": caps})
    receipt = {"tiny": tiny, "geometry": rows, "node_cap_per_solve": NODE_CAP, "total_cpu_cap": CPU_CAP,
               "wall_seconds": perf_counter() - start, "cpu_seconds": process_time() - cpu_start}
    (OUT / "transfer_margin.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"tiny": tiny, "by_mode": {mode: dict(Counter(r["upper_bounds"][mode]["status"] for r in rows))
                                              for mode in MODES}, "seconds": receipt["wall_seconds"]}))


if __name__ == "__main__":
    main()
