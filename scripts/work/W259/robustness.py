"""Certify copy-cell erasure bounds and anonymous track feasibility for W259."""

import itertools
import json
import math
import random
import time
from collections import Counter, defaultdict, deque
from functools import lru_cache

from replay import (OUTPUT, charts, edge_data, independent_panel, leg_pairs,
                    phase_step, physical_labels)


def minimum_erasures(constraints):
    ordered = tuple(sorted(set(constraints), key=lambda row: (len(row), sorted(row))))

    @lru_cache(maxsize=None)
    def cover(pending):
        if not pending:
            return ()
        # Every solution removes at least one of the cells in the first constraint.
        options = []
        for cell in sorted(pending[0]):
            child = tuple(row for row in pending[1:] if cell not in row)
            options.append(tuple(sorted((cell, *cover(child)))))
        return min(options, key=lambda answer: (len(answer), answer))

    return cover(ordered)


def constraint_components(constraints):
    components = []
    for row in constraints:
        merged_cells = set(row)
        merged_rows = {row}
        separate = []
        for vertices, group in components:
            if vertices.intersection(row):
                merged_cells.update(vertices)
                merged_rows.update(group)
            else:
                separate.append((vertices, group))
        components = separate + [(merged_cells, merged_rows)]
    all_cells = set().union(*(vertices for vertices, _ in components))
    assert len(all_cells) == sum(len(vertices) for vertices, _ in components)
    assert set().union(*(group for _, group in components)) == set(constraints)
    return components


def exhaustive_erasures(constraints):
    size = 0
    tested = 0
    shapes = []
    for vertices, component in constraint_components(constraints):
        for count in range(len(vertices) + 1):
            edge_masks = [sum(1 << i for i, vertex in enumerate(sorted(vertices)) if vertex in row)
                          for row in component]
            for choice in itertools.combinations(range(len(vertices)), count):
                tested += 1
                mask = sum(1 << i for i in choice)
                if all(mask & edge for edge in edge_masks):
                    break
            else:
                continue
            size += count
            shapes.append((len(vertices), len(component), count))
            break
    return size, tested, sorted(shapes)


def graph_from_edges(edges, labels):
    graph = {label: set() for label in labels}
    for u, v in edges:
        graph[u].add(v)
        graph[v].add(u)
    return graph


def component_weights(graph):
    unseen = set(graph)
    components = []
    while unseen:
        component = {min(unseen)}
        frontier = component.copy()
        while frontier:
            next_frontier = set().union(*(graph[glyph] for glyph in frontier)) - component
            component.update(next_frontier)
            frontier = next_frontier
        unseen.difference_update(component)
        components.append(frozenset(component))
    return components


def union_partition(edges, labels):
    sets = {label: label for label in labels}

    def root(label):
        while sets[label] != label:
            label = sets[label]
        return label

    for u, v in edges:
        sets[root(u)] = root(v)
    groups = defaultdict(set)
    for label in labels:
        groups[root(label)].add(label)
    return list(map(frozenset, groups.values()))


def count_splits(weights, capacity):
    counts = [1] + [0] * capacity
    for size in weights:
        for left in range(capacity, size - 1, -1):
            counts[left] += counts[left - size]
    return counts[capacity]


def count_bin_packing(weights, capacity):
    runs = tuple(sorted(Counter(weights).items(), reverse=True))

    @lru_cache(maxsize=None)
    def place(i, remaining):
        if i == len(runs):
            return int(remaining == 0)
        size, count = runs[i]
        return sum(math.comb(count, k) * place(i + 1, remaining - k * size)
                   for k in range(min(count, remaining // size) + 1))

    return place(0, capacity)


def verify_toy(constraints, labels):
    cover = minimum_erasures(constraints)
    expected, _, _ = exhaustive_erasures(constraints)
    assert len(cover) == expected and all(set(cover).intersection(row) for row in constraints)
    edges = [edge for row in constraints for edge in itertools.combinations(sorted(row), 2)]
    labels = tuple(labels)
    graph = graph_from_edges(edges, labels)
    components = component_weights(graph)
    assert set(components) == set(union_partition(edges, labels))
    weights = list(map(len, components))
    capacity = (len(labels) + 1) // 2
    actual = 0
    for tracked in itertools.combinations(labels, capacity):
        track = set(tracked)
        actual += all((a in track) == (b in track) for a, b in edges)
    assert count_splits(weights, capacity) == count_bin_packing(weights, capacity) == actual


def experimental_controls():
    tiny = (*itertools.combinations(range(4), 2), tuple(range(4)))
    for flags in itertools.product((False, True), repeat=len(tiny)):
        verify_toy([frozenset(row) for row, keep in zip(tiny, flags) if keep], range(4))
    rng = random.Random(25904)
    for _ in range(256):
        labels = range(rng.randint(5, 9))
        rows = [frozenset(rng.sample(labels, rng.choice((2, 4)))) for _ in range(rng.randint(0, 15))]
        verify_toy(rows, labels)


def masks_from_observation(record, which_chart):
    coordinates = [tuple(map(tuple, pair)) for pair, *_ in record["pairs"]]
    off_track = {frozenset(map(tuple, pair)) for pair, *_, phases in record["pairs"]
                 if phases[which_chart][0] < 0}
    off_phase = {frozenset(coordinates[i] + coordinates[j]) for i, j, steps in record["steps"]
                 if steps[which_chart] is not None and steps[which_chart] > 1}
    return off_track, off_phase


def violation_sets(panel, data):
    breaks = {frozenset(edge) for edge, record in data.items() if record[2][0] < 0}
    jumps = set()
    legal_steps = 0
    for a, b in panel[1]:
        step = phase_step(data[a][2], data[b][2])
        if step is not None:
            if step > 1:
                jumps.add(frozenset(a + b))
            else:
                legal_steps += 1
    return breaks, jumps, legal_steps


def copy_cell_robustness(legs, held, cells, observed, train_cells):
    result = []
    for chart_id, order in enumerate(charts()):
        positions = {label: rank for rank, label in enumerate(order)}
        replayed = edge_data(held[0], cells, positions)
        breaks, jumps, legal = violation_sets(held, replayed)
        assert (breaks, jumps) == masks_from_observation(observed, chart_id)
        constraints = breaks | jumps
        components = constraint_components(constraints)
        cover = tuple(sorted(itertools.chain.from_iterable(minimum_erasures(group) for _, group in components)))
        optimum, checks, parts = exhaustive_erasures(constraints)
        assert len(cover) == optimum and all(set(cover).intersection(row) for row in constraints)
        by_row = {}
        for row_id in range(10, 19):
            segment = independent_panel(legs, [row_id], train_cells)
            segment_data = {edge: replayed[edge] for edge in segment[0]}
            bad_pairs, bad_steps, good_steps = violation_sets(segment, segment_data)
            if segment[0]:
                by_row[f"P{row_id:02}"] = [len(segment_data), len(bad_pairs), len(bad_steps), good_steps]
        covered = set(cover)
        result.append({"chart": chart_id, "erasure_optimum": optimum, "example_erased_cells": cover,
                       "erased_cell_witnesses": [[cell, cells[cell]] for cell in cover],
                       "pairs_still_eligible": sum(covered.isdisjoint(pair) for pair in held[0]),
                       "upper_bound_on_surviving_eligible_transitions": legal,
                       "constraints": {"breaks": sorted(map(sorted, breaks)), "jumps": sorted(map(sorted, jumps))},
                       "independent_oracle_subsets_tested": checks, "components_vertices_constraints_optimum": parts,
                       "fragment_pairs_breaks_jumps_legal_steps": by_row})
    return result


def oversized_certificate(graph, cells, label_edges):
    components = component_weights(graph)
    largest = max(components, key=len)
    if len(largest) <= 42:
        return []
    first = min(largest)
    frontier = deque([first])
    visited = {first}
    witnesses = []
    while len(visited) < 43:
        current = frontier.popleft()
        for label in sorted(graph[current] - visited):
            edge = tuple(sorted((current, label)))
            coordinate_pair = label_edges[edge]
            assert tuple(sorted(cells[cell] for cell in coordinate_pair)) == edge
            witnesses.append((current, label, coordinate_pair))
            visited.add(label)
            frontier.append(label)
            if len(visited) == 43:
                break
    assert len(witnesses) == 42
    return witnesses


def partition_result(edges, cells):
    label_edges = {}
    for pair in sorted(edges):
        edge = tuple(sorted(cells[cell] for cell in pair))
        label_edges.setdefault(edge, pair)
    labels = tuple(range(83))
    graph = graph_from_edges(label_edges, labels)
    components = union_partition(label_edges, labels)
    assert set(components) == set(component_weights(graph))
    weights = sorted(map(len, components), reverse=True)
    fit = count_splits(weights, 42)
    assert fit == count_bin_packing(weights, 42)
    certificate = oversized_certificate(graph, cells, label_edges)
    assert bool(certificate) == (weights[0] > 42)
    if certificate:
        assert fit == 0
        seen = {certificate[0][0]}
        for source, target, _ in certificate:
            assert source in seen and target not in seen
            seen.add(target)
        assert len(seen) == 43
    return {"coordinate_pairs": len(edges), "label_edges_including_loops": len(label_edges),
            "component_sizes": weights, "balanced_partitions": fit, "oversized_component_edges": certificate}


def main():
    started = time.perf_counter()
    experimental_controls()
    cells = physical_labels()
    rows = leg_pairs()
    for row in rows.values():
        # Two legs have the same equality kernel iff all pairs extend one bijection.
        relation = {(cells[left], cells[right]) for left, right in row}
        assert len(relation) == len({a for a, _ in relation}) == len({b for _, b in relation})
    train, _, _, _ = independent_panel(rows, range(1, 10), set())
    train_cells = set(itertools.chain.from_iterable(train))
    held = independent_panel(rows, range(10, 19), train_cells)
    observed = json.loads((OUTPUT / "eye.json").read_text())["coordinates"]["held"]
    erasures = copy_cell_robustness(rows, held, cells, observed, train_cells)
    groups = {"held_out": held[0], "training": train, "union": train | held[0]}
    for row_id in range(10, 19):
        leg, *_ = independent_panel(rows, [row_id], train_cells)
        if leg:
            groups[f"P{row_id:02}"] = leg
    partitions = {key: partition_result(edges, cells) for key, edges in groups.items()}
    result = {"erasures": erasures, "partitions": partitions, "exhaustive_toys": 384, "isomorphic_atlas_rows": 18}
    (OUTPUT / "robustness.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({"erasure_optima": [row["erasure_optimum"] for row in erasures],
                      "largest_components": {name: row["component_sizes"][0] for name, row in partitions.items()},
                      "balanced_partitions": {name: row["balanced_partitions"] for name, row in partitions.items()},
                      "elapsed_seconds": time.perf_counter() - started}))


if __name__ == "__main__":
    main()
