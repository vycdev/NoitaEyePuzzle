"""Enumerate the exact row-subset frontier and verify its lattice coverage."""

from collections import Counter, deque
from itertools import combinations
import random
import resource
from time import monotonic, process_time

from algebra import Arrow, cancel_witness, collision_groups, set_bits, verify_xor, xor_rows
from inputs import GLYPHS, eyes, retained_ids, save


def xor_graph(arrows, glyph_count, ids):
    """Derive constraints on row masks from signed-path parity in a spanning forest."""
    edges = [[] for _ in range(glyph_count)]
    for index in ids:
        m, _, u, v = arrows[index]
        edge = 1 << m
        edges[u].append((v, edge))
        edges[v].append((u, edge))

    component = [-1] * glyph_count
    potential = [0] * glyph_count
    components = 0
    for start in range(glyph_count):
        if component[start] != -1:
            continue
        component[start] = start
        components += 1
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v, m in edges[u]:
                if component[v] == -1:
                    component[v] = start
                    potential[v] = potential[u] ^ m
                    queue.append(v)

    pivots = {}
    for index in ids:
        m, _, u, v = arrows[index]
        chord = potential[u] ^ potential[v] ^ (1 << m)
        while chord:
            low = chord & -chord
            if low not in pivots:
                pivots[low] = chord
                break
            chord ^= pivots[low]

    for low, equation in sorted(pivots.items()):
        for glyph, value in enumerate(potential):
            if low & value:
                potential[glyph] ^= equation

    return glyph_count - components + len(pivots), collision_groups(zip(component, potential))


def bits_used(mask):
    return bin(mask).count("1")


def max_inclusion(masks):
    keep = []
    for item in sorted(set(masks), key=lambda mask: (-bits_used(mask), mask)):
        if not any(item & superset == item for superset in keep):
            keep.append(item)
    return keep


def closure(front, row_count, upward):
    values = bytearray(1 << row_count)
    for mask in front:
        values[mask] = 1
    for bit in range(row_count):
        width = 1 << bit
        for start in range(0, len(values), width * 2):
            for low in range(start, start + width):
                if upward:
                    values[low + width] |= values[low]
                else:
                    values[low] |= values[low + width]
    return values


def census(arrows, physical, glyph_count, row_count, available, oracle=None):
    rows = [[] for _ in range(row_count)]
    for index in available:
        rows[arrows[index].row].append(index)

    def incidences(mask):
        return [i for row in set_bits(mask) for i in rows[row]]

    cache = {}
    def bad(mask):
        if mask not in cache:
            cache[mask] = bool(xor_rows(arrows, glyph_count, incidences(mask))[1])
        return cache[mask]

    maximal = [(1 << row_count) - 1]
    minimal_bad = []
    while True:
        conflict = next((mask for mask in maximal if bad(mask)), None)
        if conflict is None:
            break
        for row in set_bits(conflict):
            smaller = conflict ^ (1 << row)
            if bad(smaller):
                conflict = smaller
        assert conflict and conflict not in minimal_bad
        minimal_bad.append(conflict)
        next_maxima = []
        for mask in maximal:
            if mask & conflict == conflict:
                next_maxima.extend(mask ^ (1 << row) for row in set_bits(conflict))
            else:
                next_maxima.append(mask)
        maximal = max_inclusion(next_maxima)

    checked_graphs = {}
    def graph(mask):
        if mask not in checked_graphs:
            ids = incidences(mask)
            checked_graphs[mask] = xor_graph(physical, glyph_count, ids[::-1])
        return checked_graphs[mask]

    witnesses = []
    for conflict in sorted(minimal_bad):
        ids = incidences(conflict)
        rank, groups, traces = verify_xor(arrows, physical, glyph_count, row_count, ids, ids[::-1])
        assert groups and (rank, groups) == graph(conflict)
        assert all(not graph(conflict ^ (1 << row))[1] for row in set_bits(conflict))
        cost, a, b, support = min(
            (bits_used(trace), group[0], b, trace)
            for group, group_traces in zip(groups, traces)
            for b, trace in zip(group[1:], group_traces)
        )
        proof = list(set_bits(support))
        cancel_witness(physical, set(ids), proof, (a, b))
        assert {physical[i].row for i in proof} == set(set_bits(conflict))
        witnesses.append({"rows": list(set_bits(conflict)), "pair": [a, b], "incidences": proof,
                          "size": cost})

    assert all(not graph(mask)[1] for mask in maximal)
    exclusion = closure(minimal_bad, row_count, upward=True)
    survivor = closure(maximal, row_count, upward=False)
    assert all(a + b == 1 for a, b in zip(exclusion, survivor))
    assert set(maximal) == set(max_inclusion(maximal))
    if oracle is not None:
        assert all(bool(entry) == any(mask & blocker == blocker for blocker in oracle)
                   for mask, entry in enumerate(exclusion))

    by_size = {n: [0, 0] for n in range(row_count + 1)}
    for mask, good in enumerate(survivor):
        by_size[bits_used(mask)][int(good)] += 1
    largest = max(bits_used(mask) for mask in maximal)
    return {
        "menus": len(exclusion), "rank_queries": len(cache), "forest_queries": len(checked_graphs),
        "by_retained_rows_excluded_then_surviving": by_size,
        "maximal_survivors": sorted(list(set_bits(mask)) for mask in maximal),
        "minimal_obstructions": witnesses, "largest_survivor_size": largest,
        "min_rows_removed": row_count - largest,
    }


def gadget_packet(rng, width):
    """For each blocker, use a unique two-pass path, then add a separate chord gadget."""
    chord = (0, 3, 7)
    candidates = [list(c) for size in (2, 3, 4)
                  for c in combinations(range(width), size)
                  if not set(c) <= set(chord)]
    selected = rng.sample(candidates, 7)
    masks = [sum(1 << r for r in c) for c in [chord, *selected]]
    exact = [m for m in masks if not any(p != m and m & p == p for p in masks)]
    arrows = []
    vertex = 0
    for mask in exact:
        rows = list(set_bits(mask))
        if tuple(rows) == chord:
            for j, r in enumerate(rows):
                arrows.append(Arrow(r, j, vertex + j, vertex + (j + 1) % 3))
            vertex += 3
            path = rows
        else:
            path = rows * 2
        for j, r in enumerate(path):
            arrows.append(Arrow(r, j, vertex + j, vertex + j + 1))
        vertex += len(path) + 1
    return arrows, vertex, exact


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 301))
    wall, cpu = monotonic(), process_time()
    seed = 2026120429603
    rng = random.Random(seed)
    tiny = Counter()
    for width in [8] * 12 + [18]:
        arrows, vertex, exact = gadget_packet(rng, width)
        result = census(arrows, arrows, vertex, width, range(len(arrows)), exact)
        assert len(result["minimal_obstructions"]) == len(exact)
        tiny["packets"] += 1
        tiny["lattice_cells"] += result["menus"]
        tiny["min_conflicts"] += len(exact)
        tiny["primary_rank_queries"] += result["rank_queries"]
        tiny["independent_forest_queries"] += result["forest_queries"]

    passages, primary, physical, _ = eyes()
    arms = {}
    for trim in (0, 4):
        ids = retained_ids(primary, passages, trim, -1)
        arms[trim] = census(primary, physical, GLYPHS, len(passages), ids)
    result = {
        "synthetic_seed": seed, "qualification": dict(tiny), "eyes": arms,
        "row_id_base": 0, "time": {"seconds": monotonic() - wall, "cpu_seconds": process_time() - cpu},
    }
    save("frontier.json", result)
    print(result["qualification"], result["time"])


if __name__ == "__main__":
    main()
