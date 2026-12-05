"""Finite class-capacity bounds on W349's holdout comparison graph."""

import argparse
import json
import random
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations

import replay
import screen


OUT = screen.ROOT / "results/work/W349/capacity.json"
MAX_EXACT_N = 10
CAPACITIES = (1, 2, 3, 4)


def components(edges):
    incident = defaultdict(set)
    for i, (a, b) in enumerate(edges):
        incident[a].add(i)
        incident[b].add(i)
    undiscovered = set(incident)
    while undiscovered:
        start = min(undiscovered)
        undiscovered.remove(start)
        pending = [start]
        edge_ids = set()
        vertices = {start}
        while pending:
            here = pending.pop()
            for i in incident[here]:
                edge_ids.add(i)
                for peer in edges[i]:
                    if peer in undiscovered:
                        undiscovered.remove(peer)
                        vertices.add(peer)
                        pending.append(peer)
        yield tuple(sorted(vertices)), tuple(sorted(edge_ids))


def component_oracle(edges):
    groups = {v: {v} for edge in edges for v in edge}
    for a, b in edges:
        joined = groups[a] | groups[b]
        for v in joined:
            groups[v] = joined
    vertex_groups = sorted({tuple(sorted(vs)) for vs in groups.values()})
    return [(g, tuple(i for i, (a, b) in enumerate(edges) if a in g and b in g)) for g in vertex_groups]


def group_enum(n, weights, cap):
    members = []
    best = 0

    def fill(vertex, retained):
        nonlocal best
        if vertex == n:
            best = max(best, retained)
            return
        for block in members:
            if len(block) == cap:
                continue
            gain = sum(weights.get((earlier, vertex), 0) for earlier in block)
            block.append(vertex)
            fill(vertex + 1, retained + gain)
            block.pop()
        members.append([vertex])
        fill(vertex + 1, retained)
        members.pop()

    fill(0, 0)
    return best


def subset_oracle(n, weights, cap):
    @lru_cache(maxsize=None)
    def optimum(remaining):
        if not remaining:
            return 0
        first, *rest = remaining
        scores = []
        for n_peers in range(min(cap - 1, len(rest)) + 1):
            for peers in combinations(rest, n_peers):
                block = (first, *peers)
                local = sum(weights.get(edge, 0) for edge in combinations(block, 2))
                scores.append(local + optimum(tuple(i for i in rest if i not in peers)))
        return max(scores)

    return optimum(tuple(range(n)))


def degree_bound(n, weights, cap):
    all_incident = [[w for pair, w in weights.items() if v in pair] for v in range(n)]
    return sum(sum(sorted(incident, reverse=True)[:cap - 1]) for incident in all_incident) // 2


def run_toys():
    tests = []
    for mask in range(64):
        tested = {edge: (mask >> i) & 1 for i, edge in enumerate(combinations(range(4), 2))}
        tests.append((4, tested))
    rng = random.Random(34903001)
    for _ in range(256):
        n = rng.randrange(2, 9)
        tests.append((n, {edge: rng.randrange(4) for edge in combinations(range(n), 2)}))
    for n, weights in tests:
        for cap in CAPACITIES:
            observed = group_enum(n, weights, cap)
            assert observed == subset_oracle(n, weights, cap)
            assert observed <= degree_bound(n, weights, cap) <= sum(weights.values())
    clique = {edge: 1 for edge in combinations(range(4), 2)}
    assert [group_enum(4, clique, cap) for cap in CAPACITIES] == [0, 2, 3, 6]
    return len(tests)


def label_weights(nodes, ids, edges, bodies, oracle=False):
    named = {v: bodies[v[0]][v[1]] for v in nodes}
    labels = sorted(set(named.values()))
    n = len(labels)
    idx = {label: i for i, label in enumerate(labels)}
    weights = Counter()
    literal = 0
    if oracle:
        label_pair = Counter(frozenset((named[edges[i][0]], named[edges[i][1]])) for i in ids)
        for group, w in label_pair.items():
            if len(group) == 1:
                literal += w
            else:
                weights[tuple(sorted(idx[x] for x in group))] = w
    else:
        for i in ids:
            a, b = edges[i]
            x, y = sorted((idx[named[a]], idx[named[b]]))
            if x == y:
                literal += 1
            else:
                weights[x, y] += 1
    assert literal + sum(weights.values()) == len(ids)
    return n, literal, weights


def run(utc):
    start = time.perf_counter()
    toy_count = run_toys()
    primary = json.loads(screen.OUTPUT.read_text(encoding="utf-8"))
    bodies = screen.read_bodies()
    (_, holdout), _ = screen.get_cells(screen.read_windows(), bodies)
    edges = [(a, b) for _, a, b in holdout]
    independent_bodies, _ = replay.physical()
    assert bodies == independent_bodies
    assert holdout == replay.coordinates()[1]
    graph = list(components(edges))
    assert graph == component_oracle(edges)
    table = screen.project_table()
    full_keys = [screen.partition_key(c) for c in table]
    for i, turns in enumerate(screen.SETTINGS):
        inverse = screen.SETTINGS.index(tuple((x + 2) % 4 for x in turns))
        assert table[inverse] == tuple(reverse_signs(mask) for mask in table[i])
        assert [j for j, key in enumerate(full_keys) if key == full_keys[i]] == sorted([i, inverse])
    aligned_labels = screen.labels_for(bodies, holdout)
    cooccurrence = [[row[a] == row[b] for a, b in aligned_labels] for row in table]
    full_counts = list(map(sum, cooccurrence))
    assert full_counts == [g + primary["eye"]["holdout_raw_equal"]
                           for g in primary["eye"]["holdout_gains"]]
    records = []
    for nodes, ids in graph:
        n, literal, weights = label_weights(nodes, ids, edges, bodies)
        assert (n, literal, weights) == label_weights(nodes, ids, edges, independent_bodies, oracle=True)
        exact = n <= MAX_EXACT_N
        if exact:
            cap_bounds = [literal + group_enum(n, weights, cap) for cap in CAPACITIES]
            assert cap_bounds == [literal + subset_oracle(n, weights, cap) for cap in CAPACITIES]
        else:
            cap_bounds = [literal + degree_bound(n, weights, cap) for cap in CAPACITIES]
        local_best = max(sum(row[i] for i in ids) for row in cooccurrence)
        union_best = sum(any(row[i] for row in cooccurrence) for i in ids)
        assert local_best <= cap_bounds[2] and local_best <= union_best <= len(ids)
        records.append({
            "first_cell": nodes[0], "positions": len(nodes), "distinct_labels": n, "pairs": len(ids),
            "kept_by_capacity_1_to_4": cap_bounds, "bounded_exactly_locally": exact,
            "one_setting_per_component": local_best, "one_setting_per_edge": union_best,
        })
    result = {
        "utc_before_run": utc,
        "holdout_cells": len(edges),
        "component_count": len(graph),
        "distinct_labels_per_component": dict(sorted(Counter(r["distinct_labels"] for r in records).items())),
        "component_upper_bounds_by_capacity": [sum(r["kept_by_capacity_1_to_4"][k] for r in records) for k in range(4)],
        "exact_components": sum(r["bounded_exactly_locally"] for r in records),
        "minimum_required_class_size_for_full_agreement": max(r["distinct_labels"] for r in records),
        "maximum_matches_one_common_setting": max(full_counts),
        "matches_allowing_one_setting_per_component": sum(r["one_setting_per_component"] for r in records),
        "matches_allowing_one_setting_per_edge": sum(r["one_setting_per_edge"] for r in records),
        "maximal_supporting_setting_ties": full_counts.count(max(full_counts)),
        "setting_pairs_alias_under_sign_reversal": len(table) // 2,
        "toy_graphs_checked": toy_count,
        "records": records,
        "elapsed_seconds": time.perf_counter() - start,
    }
    OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print({k: v for k, v in result.items() if k != "records"})


def reverse_signs(mask):
    center = mask & 1
    positive_axes = mask & ((1 << 1) | (1 << 3) | (1 << 5))
    negative_axes = mask & ((1 << 2) | (1 << 4) | (1 << 6))
    return center | (positive_axes << 1) | (negative_axes >> 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    run(parser.parse_args().utc)
