"""Combine disjoint color switches and certify ambiguity on shared transitions."""

import argparse
import json
import random
from collections import Counter
from itertools import combinations, permutations
from time import monotonic

from graph import Graph, RECIPES, RESULTS, csv_rows, eye_graph, replay_eye, w160
from lift import compare_to_original_paths
from minimum import decode
from native import solve
from qualify import mixed_cycle_graph
from run import save, total_cpu
from switches import Elimination, change_colors, compare_ranks, grouped_rows, holdings, index_palette
from switches import rank, switches_for_pair

SEED = 19374


def assignment(weights):
    """Integer Hungarian assignment with a checked dual certificate."""
    n = len(weights)
    maximum = max(max(row) for row in weights)
    costs = [[maximum - w for w in row] for row in weights]
    row_price = [0] * (n + 1)
    col_price = [0] * (n + 1)
    owner = [0] * (n + 1)
    parent = [0] * (n + 1)
    for row in range(1, n + 1):
        owner[0] = row
        col = 0
        distance = [float("inf")] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[col] = True
            active = owner[col]
            slack = float("inf")
            next_col = 0
            for dest in range(1, n + 1):
                if used[dest]:
                    continue
                reduced = costs[active - 1][dest - 1] - row_price[active] - col_price[dest]
                if reduced < distance[dest]:
                    distance[dest] = reduced
                    parent[dest] = col
                if distance[dest] < slack:
                    slack = distance[dest]
                    next_col = dest
            assert next_col > 0
            for i in range(n + 1):
                if used[i]:
                    row_price[owner[i]] += slack
                    col_price[i] -= slack
                else:
                    distance[i] -= slack
            col = next_col
            if owner[col] == 0:
                break
        while col:
            prev = parent[col]
            owner[col] = owner[prev]
            col = prev
    pair = sorted((owner[col] - 1, col - 1) for col in range(1, n + 1))
    assert sorted(i for i, _ in pair) == sorted(j for _, j in pair) == list(range(n))
    primal = sum(costs[i][j] for i, j in pair)
    assert primal == sum(row_price[1:]) + sum(col_price[1:])
    assert all(row_price[i + 1] + col_price[j + 1] <= costs[i][j]
               for i in range(n) for j in range(n))
    return pair, n * maximum - primal, {"row": row_price[1:], "column": col_price[1:],
                                         "cost_offset": maximum, "cost": primal}


def shared_sites(graph, words):
    frequency = Counter(label for word in words for label in word)
    shared = {g for g, count in frequency.items() if count > 1}
    sites = {x for u, g, v in graph.edges if g in shared for x in (u, v)}
    assert sites.isdisjoint(graph.glyphs)
    return shared, sites


def forced_changes(variables, system, shared):
    projected = Elimination()
    for row in system.pivots.values():
        projected.add(row)
    index = {v: i for i, v in enumerate(variables)}
    mask = 0
    for v in shared.intersection(index):
        bit = 1 << index[v]
        projected.add(bit)
        mask |= bit
    return len(projected.pivots) - len(system.pivots), mask


def shared_table(graph, colors, labels):
    table = {}
    for u, g, v in graph.edges:
        if g in labels:
            a, b = colors[u], colors[v]
            assert table.setdefault((g, a), b) == b
            assert table.setdefault((-g, b), a) == a
    return table


def incompatible_labels(before, after):
    return {abs(key[0]) for key in before.keys() & after.keys() if before[key] != after[key]}


def exhaust_combined(graph, colors, limit):
    vertices, incident = index_palette(graph, colors)
    pins = holdings(graph, colors)
    pairs = ((0, 1), (2, 3))
    switches = []
    for p in pairs:
        variables, eligible = switches_for_pair(vertices, p, pins)
        system = rank(grouped_rows(graph.edges, incident[p[0]] | incident[p[1]], eligible))
        switches.append((variables, 1 << (len(variables) - len(system.pivots))))
    checked = passed = 0
    for a in range(1 << len(switches[0][0])):
        for b in range(1 << len(switches[1][0])):
            alternative = change_colors(colors, pairs[0], switches[0][0], a)
            alternative = change_colors(alternative, pairs[1], switches[1][0], b)
            checked += 1
            try:
                graph.check(alternative, limit)
            except AssertionError:
                continue
            passed += 1
    assert passed == switches[0][1] * switches[1][1]
    return {"trials": checked, "accepted": passed}


def controls():
    rng = random.Random(SEED)
    trials = 0
    for width in range(1, 7):
        for _ in range(10):
            scores = [[rng.randrange(11) for _ in range(width)] for _ in range(width)]
            _, answer, _ = assignment(scores)
            literal = max(sum(scores[i][p[i]] for i in range(width))
                          for p in permutations(range(width)))
            assert answer == literal
            trials += 1
    graph = mixed_cycle_graph()
    colors, _ = solve(graph, 5, {}, "exact", 3, 1, SEED)
    assert colors is not None
    mixed = exhaust_combined(graph, colors, 5)
    arcs = tuple((i, 1, i + 8) for i in range(4)) + tuple((0, i - 2, i) for i in range(4, 8))
    arcs += ((0, 6, 1), (4, 6, 5), (2, 7, 3), (6, 7, 7))
    two = Graph(tuple(range(12)), (8, 9, 10, 11), 0, arcs)
    supplied = {v: v % 4 for v in range(12)}
    two.check(supplied, 4)
    independent = exhaust_combined(two, supplied, 4)
    assert independent == {"trials": 16, "accepted": 4}
    save("compose_controls.json", {"assignment_menus": trials, "mixed_cycle": mixed,
                                   "two_nontrivial_pairs": independent, "seed": SEED})


def inspect(key):
    wall = monotonic()
    start = total_cpu()
    files = ("", "_minimum", "_switches")
    initial, minimum, spaces = [json.loads((RESULTS / f"{key}{tag}.json").read_text()) for tag in files]
    prior = sum(record["cpu_seconds"] for record in (initial, minimum, spaces))
    cap = min(140, 900 - prior)
    assert cap > 25
    csv = csv_rows()
    graph, words, rows, _, trie, back, info = eye_graph(w160.load_rows(), csv, RECIPES[key])
    colors = decode(graph, minimum["witness"])
    replay_eye(graph, colors, trie, back)
    _, positions, _, roots, _ = trie
    pinned = {graph.top, *(back[roots[positions[7, t, 1]]] for t in range(1, len(rows[7]) + 1))}
    assert {colors[v] for v in pinned} == set(range(68))
    vertices, incident = index_palette(graph, colors)
    menu = tuple(combinations(range(68), 2))
    assert spaces["menu_size"] == spaces["decided"] == len(menu)
    dimensions = dict(zip(menu, spaces["menu_nullities"]))
    even = range(0, 68, 2)
    odd = range(1, 68, 2)
    weights = [[dimensions[tuple(sorted((a, b)))] for b in odd] for a in even]
    indices, optimum, dual = assignment(weights)
    shared, shared_vertices = shared_sites(graph, words)
    first, summed, focused = (colors.copy() for _ in range(3))
    entries = []
    for i, j in indices:
        if total_cpu() - start > cap - 15:
            save(f"{key}_combined.json", {"status": "UNKNOWN", "verified_pairs": len(entries),
                                          "cpu_seconds": total_cpu() - start})
            return
        pair = tuple(sorted((even[i], odd[j])))
        variables, eligible = switches_for_pair(vertices, pair, pinned)
        system = rank(grouped_rows(graph.edges, incident[pair[0]] | incident[pair[1]], eligible))
        compare_ranks(graph, eligible, system)
        local = len(variables) - len(system.pivots)
        assert local == dimensions[pair]
        visible, shared_mask = forced_changes(variables, system, shared_vertices)
        assert 0 <= visible <= local
        total = head = touching = 0
        for vector in system.basis(len(variables)):
            total ^= vector
            if head == 0:
                head = vector
            if touching == 0 and shared_mask & vector:
                touching = vector
        assert bool(visible) == bool(touching)
        first = change_colors(first, pair, variables, head)
        summed = change_colors(summed, pair, variables, total)
        focused = change_colors(focused, pair, variables, touching)
        entries.append({"pair": pair, "dimension": local, "shared_vertex_dimension": visible})
    assert sum(entry["dimension"] for entry in entries) == optimum
    original_table = shared_table(graph, colors, shared)
    verification = {}
    for name, alternative in (("first", first), ("sum", summed), ("shared", focused)):
        assert all(alternative[v] == colors[v] for v in pinned)
        num = compare_to_original_paths(graph, alternative, trie, back, words, rows)
        assert num == info["original_edges"]
        replay_eye(graph, alternative, trie, back)
        changed = {v for v in colors if alternative[v] != colors[v]}
        inconsistent = incompatible_labels(original_table, shared_table(graph, alternative, shared))
        verification[name] = {"raw_edges": num, "changed_vertices": len(changed),
                              "changed_shared_vertices": len(changed & shared_vertices),
                              "incompatible_shared_generators": len(inconsistent)}
    cpu = total_cpu() - start
    assert cpu < cap
    shared_dimension = sum(entry["shared_vertex_dimension"] for entry in entries)
    receipt = {"status": "COMPLETE", "menu_size": len(even) * len(odd), "pair_count": len(indices),
               "bipartite_dual": dual, "dimension": optimum, "shared_vertex_dimension": shared_dimension,
               "shared_generators": len(shared), "shared_incident_vertices": len(shared_vertices),
               "assignments": entries, "verified_variants": verification,
               "cpu_seconds": cpu, "elapsed_seconds": monotonic() - wall}
    save(f"{key}_combined.json", receipt)
    print(key, f"at least 2^{optimum}, shared vertices 2^{shared_dimension}", verification, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=(*RECIPES, "controls"))
    args = parser.parse_args()
    if args.case == "controls":
        controls()
    else:
        qualification = json.loads((RESULTS / "compose_controls.json").read_text())
        assert qualification["assignment_menus"] == 60
        inspect(args.case)


if __name__ == "__main__":
    main()
