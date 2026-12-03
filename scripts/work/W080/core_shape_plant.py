"""Find a reset-clock plant that preserves all registered equality patterns."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import prod
from time import perf_counter

from endpoint_support import (
    BRUTE_CAP, MISSING, component_audit, direct_vector, geometry, intervals,
)
from pooled_geometry import mutable_cells
from reset_clocks import (
    START, distinct_comparisons, dump, marker_stats, no_doubles, read_inputs, readout, replay,
)
from reset_followups import open_gaps

TOTAL_VECTOR_CAP = 30_000_000
MARKER = 82


class Components:
    def __init__(self, vertices):
        self.parents = {v: v for v in vertices}

    def leader(self, vertex):
        path = []
        while vertex != self.parents[vertex]:
            path.append(vertex)
            vertex = self.parents[vertex]
        for old in path:
            self.parents[old] = vertex
        return vertex

    def link(self, first, second):
        root_l, root_r = self.leader(first), self.leader(second)
        if root_l != root_r:
            self.parents[root_r] = root_l

    def groups(self):
        result = defaultdict(set)
        for node in self.parents:
            result[self.leader(node)].add(node)
        return {frozenset(cells) for cells in result.values()}


def build_components(vertices, edges):
    forest = Components(vertices)
    graph = {cell: set() for cell in vertices}
    for left, right in edges:
        forest.link(left, right)
        graph[left].add(right)
        graph[right].add(left)
    replayed = set()
    for start in vertices:
        if start not in graph:
            continue
        queue = [start]
        for vertex in queue:
            if vertex in graph:
                queue.extend(graph.pop(vertex))
        replayed.add(frozenset(queue))
    assert forest.groups() == replayed
    return forest, sorted(replayed, key=lambda group: (min(group), len(group)))


def core_shape(rows, bodies):
    sides, links = [], []
    for row in rows:
        lhs = [(row.left[0], cell) for cell in range(row.left[1], row.ends[0])]
        rhs = [(row.right[0], cell) for cell in range(row.right[1], row.ends[1])]
        links.extend(zip(lhs, rhs))
        sides.extend((lhs, rhs))
    within = []
    for side in sides:
        grouped = defaultdict(list)
        for name, pos in side:
            grouped[bodies[name][pos]].append((name, pos))
        for cells in grouped.values():
            within.extend(zip(cells, cells[1:]))
    return sides, within, links


def reasons_to_reject(block, sides, bodies):
    reasons = []
    if any((name, cell + 1) in block for name, cell in block):
        reasons.append("adjacent_marker_cells")
    if any(len({bodies[name][cell] for name, cell in side if (name, cell) in block}) > 1 for side in sides):
        reasons.append("merges_distinct_core_classes")
    return reasons


def marker_vectors(starts, outside, forced):
    available = tuple(cell for cell in outside if cell - 1 not in forced and cell + 1 not in forced)
    choices = []
    lo = START
    for start, slots in zip(starts, intervals(starts, available)):
        latest_forced = max((cell for cell in forced if lo <= cell < start), default=MISSING)
        choices.append((MISSING, *(cell for cell in slots if cell > latest_forced)))
        lo = start

    vectors = {}
    for selected in product(*choices):
        written = sorted(forced | (set(selected) - {MISSING}))
        if any(right - left == 1 for left, right in zip(written, written[1:])):
            continue
        vectors[direct_vector(written, starts)] = 1
    return vectors


def search(parts, blocks, starts, outside, by_pair):
    checked = 0
    results = []
    for names in parts:
        name_set = set(names)
        candidates = [frozenset()] + [block for block in blocks if all(name in name_set for name, _ in block)]
        best = None
        distributions = Counter()
        unfinished = []
        considered = 0
        for block in candidates:
            forced = {name: {cell for body, cell in block if body == name} for name in names}
            vectors = {name: marker_vectors(starts[name], outside[name], forced[name]) for name in names}
            products = prod(map(len, vectors.values()))
            if products > BRUTE_CAP or checked + products > TOTAL_VECTOR_CAP:
                unfinished.append(sorted(block))
                continue
            result, = component_audit(vectors, by_pair, starts, [names])
            checked += result["products_replayed"]
            considered += 1
            distributions[result["best"]] += 1
            if best is None or result["best"] > best["best"]:
                result["forced_in_core"] = sorted(block)
                best = result
        results.append({
            "bodies": names,
            "choices": len(candidates),
            "tested": considered,
            "best": best,
            "max_pair_count_by_core_choice": dict(sorted(distributions.items())),
            "unfinished": unfinished,
        })
    return results, checked


def color_carrier(bodies, sides, within, marker_cells):
    vertices = {(name, cell) for name, body in bodies.items() for cell in range(len(body))}
    equality, groups = build_components(vertices, within)
    marker_roots = {equality.leader(point) for point in marker_cells}
    assert all(group <= marker_cells or not group & marker_cells for group in groups)
    conflicts = {equality.leader(point): set() for point in vertices - marker_cells}

    def contrast(left, right):
        fst, snd = equality.leader(left), equality.leader(right)
        assert fst != snd
        if fst not in marker_roots and snd not in marker_roots:
            conflicts[fst].add(snd)
            conflicts[snd].add(fst)

    for name, body in bodies.items():
        for cell in range(len(body) - 1):
            contrast((name, cell), (name, cell + 1))
    for side in sides:
        for (lhs, a), (rhs, b) in combinations(side, 2):
            if bodies[lhs][a] != bodies[rhs][b]:
                contrast((lhs, a), (rhs, b))

    colors = {}
    remaining = set(conflicts)
    while remaining:
        def score(vertex):
            return len({colors[other] for other in conflicts[vertex] if other in colors}), len(conflicts[vertex]), vertex
        vertex = max(remaining, key=score)
        used = {colors[other] for other in conflicts[vertex] if other in colors}
        color = next(code for code in range(MARKER) if code not in used)
        colors[vertex] = color
        remaining.remove(vertex)
    unused = sorted(set(range(MARKER)) - set(colors.values()))
    for fresh in unused:
        frequency = Counter(colors.values())
        vertex = min(vertex for vertex, color in colors.items() if frequency[color] > 1)
        colors[vertex] = fresh
    return {
        name: tuple(MARKER if (name, cell) in marker_cells else colors[equality.leader((name, cell))]
                    for cell in range(len(body)))
        for name, body in bodies.items()
    }


def main():
    start = perf_counter()
    rows, bodies, _, _ = read_inputs()
    by_pair, starts, parts = geometry(rows)
    sides, within, links = core_shape(rows, bodies)
    all_core_cells = {cell for side in sides for cell in side}
    _, blocks = build_components(all_core_cells, within + links)
    rejected = [(sorted(block), reasons) for block in blocks if (reasons := reasons_to_reject(block, sides, bodies))]
    valid = [block for block in blocks if not reasons_to_reject(block, sides, bodies)]
    outside = mutable_cells(open_gaps(bodies, rows))
    layouts, checked = search(parts, valid, starts, outside, by_pair)

    marker_cells = set()
    for outcome in layouts:
        witness = outcome["best"]
        marker_cells.update(witness["forced_in_core"])
        marker_cells.update((name, cell) for name, vector in witness["winning"].items() for cell in vector if cell >= START)
    carrier = color_carrier(bodies, sides, within, marker_cells)
    assert len({label for body in carrier.values() for label in body}) == MARKER + 1
    assert all(no_doubles(body) for body in carrier.values())
    for side in sides:
        for (lhs, a), (rhs, b) in combinations(side, 2):
            assert (bodies[lhs][a] == bodies[rhs][b]) == (carrier[lhs][a] == carrier[rhs][b])
    assert all((carrier[lhs][a] == MARKER) == (carrier[rhs][b] == MARKER) for (lhs, a), (rhs, b) in links)
    comparisons = distinct_comparisons(rows)
    labels = list(range(MARKER + 1))
    counts = marker_stats(carrier, comparisons, labels)
    assert readout(counts) == replay(carrier, rows, labels)
    total = sum(outcome["best"]["best"] for outcome in layouts)
    assert counts[MARKER]["hit_pairs"] == total and not counts[MARKER]["conflicts"]
    result = {
        "core_coordinate_components": len(blocks),
        "rejected_core_components": len(rejected),
        "rejection_reasons": dict(Counter(reason for _, reasons in rejected for reason in reasons)),
        "tested_vector_products": checked,
        "parts": layouts,
        "maximum_synthetic_marker_pairs": total,
        "maximum_is_upper_bound": all(not part["unfinished"] for part in layouts),
        "synthetic_marker_cells": sorted(marker_cells),
        "synthetic_marker_counts": counts[MARKER],
        "qualifying_labels_in_synthetic_witness": [label for label in labels if counts[label]["qualified"]],
        "synthetic_body_values": carrier,
        "elapsed_seconds": perf_counter() - start,
    }
    dump("core_shape_plant.json", result)
    print({key: value for key, value in result.items() if key not in ("synthetic_body_values", "synthetic_marker_counts")})


if __name__ == "__main__":
    main()
