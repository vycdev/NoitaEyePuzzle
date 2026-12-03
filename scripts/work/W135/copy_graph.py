"""Certify short gear returns forced by overlapping atlas copy registrations."""

import heapq
import json
import random
import time
from collections import defaultdict, deque
from itertools import combinations

import replay
from trial import (
    ATLAS, CSV, GEAR, JSON, LENGTHS, NOTE, RESULTS, SEED, SHORT, WIDTH,
    atlas_rows, load_eyes, pin, utc, write_json,
)

BUDGET = 100_000
PERIOD = len(GEAR)


class Capped(Exception):
    """A count exceeded the fixed exact-search budget."""


def zero_returns(limit, max_advance):
    """Test every length of a possibly wrapped literal gear segment."""
    by_gear = []
    for gear in (GEAR, GEAR[::-1]):
        cumulative = []
        for phase in range(PERIOD):
            shift = 0
            row = [0]
            for step in range(max_advance * limit):
                shift = (shift + gear[(phase + step) % PERIOD]) % WIDTH
                row.append(shift)
            cumulative.append(row)
        by_gear.append({
            d for d in range(1, limit + 1)
            if any(not row[h] for row in cumulative for h in range(d, max_advance * d + 1))
        })
    assert by_gear[0] == by_gear[1]
    return by_gear[0]


def explicit_zero_returns(limit, max_advance, direction):
    """Check return lags by propagating every possible phase and displacement."""
    gear = (7, 6, 7, 5, 6, 7, 6, 8, 6, 10, 5, 6, 5, 7, 6, 5, 9)
    if direction == "reverse":
        gear = gear[::-1]
    states = {(phase, 0) for phase in range(17)}
    hits = set()
    for d in range(1, limit + 1):
        next_states = set()
        for phase, shift in states:
            shift += gear[phase]
            phase = (phase + 1) % 17
            next_states.add((phase, shift % 83))
            if max_advance == 2:
                next_states.add(((phase + 1) % 17, (shift + gear[phase]) % 83))
        states = next_states
        if any(shift == 0 for _, shift in states):
            hits.add(d)
    return hits


def edges_for_rows(book):
    return {
        row: [tuple(sorted(((a, left + i), (b, right + i)))) for i in range(length)]
        for row, a, left, b, right, length in book
    }


def adjacency(edges):
    neighbors = defaultdict(set)
    for a, b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    return neighbors


def components(neighbors):
    unseen = set(neighbors)
    islands = []
    while unseen:
        first = min(unseen)
        seen = {first}
        pending = [first]
        while pending:
            new = neighbors[pending.pop()] - seen
            seen.update(new)
            pending.extend(new)
        islands.append(seen)
        unseen.difference_update(seen)
    return islands


def overlapping_groups(named):
    cells = {key: {point for edge in edges for point in edge} for key, edges in named.items()}
    return [sorted(block) for block in components({
        key: {other for other in named if cells[key] & cells[other]} for key in named
    })]


def forbidden_pairs(islands, raw, returns):
    possible = []
    for island in islands:
        glyph_positions = defaultdict(list)
        for body, index in sorted(island):
            glyph_positions[body, raw[body][index + 1]].append(index)
        possible.extend(
            ((body, a), (body, b))
            for (body, _), cells in glyph_positions.items()
            for a, b in combinations(cells, 2)
            if b - a not in returns
        )
    return sorted(possible)


def parent_map(edges):
    parent = {}

    def find(point):
        if point not in parent:
            parent[point] = point
            return point
        while parent[point] != point:
            after = parent[point]
            parent[point] = parent[after]
            point = after
        return point

    for a, b in edges:
        parent[find(a)] = find(b)
    return find


def failed_pair(edges, forbidden):
    find = parent_map(edges)
    return next(((a, b) for a, b in forbidden if find(a) == find(b)), None)


def explicit_bad(edges, forbidden):
    """Use flood fill, with cells not incident to a retained edge left isolated."""
    colors = {}
    for component, island in enumerate(components(adjacency(edges))):
        colors.update((node, component) for node in island)
    return next(((a, b) for a, b in forbidden if a in colors and colors[a] == colors.get(b)), None)


def shortest_path(edges, first, last):
    neighbors = adjacency(edges)
    pending = deque([first])
    predecessor = {first: None}
    while pending:
        point = pending.popleft()
        if point == last:
            route = [point]
            while predecessor[route[-1]] is not None:
                route.append(predecessor[route[-1]])
            return route[::-1]
        for other in sorted(neighbors[point]):
            if other not in predecessor:
                predecessor[other] = point
                pending.append(other)
    raise ValueError("A reported equality pair is disconnected")


def aggregate_edges(labels, named):
    weights = defaultdict(list)
    for label in labels:
        for edge in named[label]:
            weights[edge].append(label)
    return weights


def subset_checks(named, labels, forbidden):
    outcomes = {}
    minimal = []
    max_count, max_count_sets = 0, 0
    for mask in range(1 << len(labels)):
        subset = [label for j, label in enumerate(labels) if (1 << j) & mask]
        edges = aggregate_edges(subset, named)
        failure = failed_pair(edges, forbidden)
        assert failure == explicit_bad(edges, forbidden)
        outcomes[mask] = failure
        if failure is None:
            if len(subset) > max_count:
                max_count, max_count_sets = len(subset), 0
            if len(subset) == max_count:
                max_count_sets += 1
        elif all(outcomes[mask ^ (1 << j)] is None for j in range(len(labels)) if mask & (1 << j)):
            path = shortest_path(edges, *failure)
            minimal.append((subset, path, [edges[tuple(sorted(pair))] for pair in zip(path, path[1:])]))
    return {
        "subsets_checked": len(outcomes),
        "subsets_failing": sum(row is not None for row in outcomes.values()),
        "maximum_compatible_rows": max_count, "max_cardinality_subsets": max_count_sets,
    }, minimal


def consume(budget):
    budget[0] += 1
    if budget[0] > BUDGET:
        raise Capped


def cheapest_removals(weights, forbidden, budget):
    """Every valid cut removes an edge from a currently forbidden connection."""
    serial = 0
    stack = [(0, serial, frozenset())]
    seen = {frozenset()}
    while stack:
        cost, _, removed = heapq.heappop(stack)
        consume(budget)
        remaining = weights.keys() - removed
        failure = failed_pair(remaining, forbidden)
        if failure is None:
            return cost, removed
        route = shortest_path(remaining, *failure)
        for previous, point in zip(route, route[1:]):
            edge = tuple(sorted((previous, point)))
            more = removed | {edge}
            if more not in seen:
                seen.add(more)
                serial += 1
                heapq.heappush(stack, (cost + len(weights[edge]), serial, more))
    raise ValueError("Could not remove every forbidden connection")


def verify_smaller(weights, forbidden, cost, removed, budget):
    """Direct omission census for every comparison budget below the claimed cost."""
    assert sum(len(weights[edge]) for edge in removed) == cost
    assert explicit_bad(weights.keys() - removed, forbidden) is None
    # Positive integer weights bound the number of omitted unique edges by cost.
    for count in range(min(cost, len(weights) + 1)):
        for subset in combinations(weights, count):
            consume(budget)
            if sum(len(weights[edge]) for edge in subset) < cost:
                assert explicit_bad(weights.keys() - set(subset), forbidden) is not None


def coordinate(point):
    return [SHORT[point[0]], point[1]]


def assert_physical_edge(a, b, labels, book, raw, physical):
    assert all(raw[body][index + 1] == physical[body][index + 1] for body, index in (a, b))
    matches = []
    for name, body_a, left, body_b, right, length in book:
        endpoints = (a, b) if (a[0], b[0]) == (body_a, body_b) else (b, a)
        (pa, ia), (pb, ib) = endpoints
        if pa == body_a and pb == body_b and 0 <= ia - left < length and ia - left == ib - right:
            matches.append(name)
    assert labels == matches


def arm_report(book, raw, physical, returns):
    named = edges_for_rows(book)
    group_reports = []
    budget = [0]
    for group in overlapping_groups(named):
        weights = aggregate_edges(group, named)
        islands = components(adjacency(weights))
        forbidden = forbidden_pairs(islands, raw, returns)
        grade, minimal = subset_checks(named, group, forbidden)
        grade.update({"rows": group, "forbidden_same_glyph_pairs": len(forbidden), "minimal_failures": []})
        for subset, path, edge_sources in minimal:
            body, left = path[0]
            other, right = path[-1]
            assert body == other and right - left not in returns
            assert raw[body][left + 1] == raw[body][right + 1] == physical[body][right + 1]
            subset_book = [row for row in book if row[0] in subset]
            for a, b, labels in zip(path, path[1:], edge_sources):
                assert_physical_edge(a, b, labels, subset_book, raw, physical)
            grade["minimal_failures"].append({
                "rows": subset, "same_glyph": raw[body][left + 1], "lag": right - left,
                "path": list(map(coordinate, path)), "edge_labels": edge_sources,
            })
        cuts = []
        for island in islands:
            conflicts = [pair for pair in forbidden if pair[0] in island]
            if not conflicts:
                continue
            edge_weights = {edge: labels for edge, labels in weights.items() if edge[0] in island}
            try:
                cost, omitted = cheapest_removals(edge_weights, conflicts, budget)
                verify_smaller(edge_weights, conflicts, cost, omitted, budget)
            except Capped:
                cuts.append({"state": "UNKNOWN", "island_points": len(island)})
                break
            cuts.append({
                "cost": cost, "island_points": len(island), "island_edges": len(edge_weights),
                "omitted": [
                    {"endpoints": list(map(coordinate, edge)), "registrations": edge_weights[edge]}
                    for edge in sorted(omitted)
                ],
            })
        grade["comparison_cuts"] = cuts
        grade["minimum_comparisons_removed"] = (
            None if any("state" in row for row in cuts) else sum(row["cost"] for row in cuts)
        )
        group_reports.append(grade)
    return {"groups": group_reports, "cut_states": budget[0]}


def tiny_controls():
    rng = random.Random(SEED)
    for _ in range(128):
        book = [
            (f"R{n}", a, rng.randrange(3), b, rng.randrange(3), rng.randint(1, 2))
            for n, (a, b) in enumerate(rng.choices(((0, 1), (0, 2), (1, 2)), k=6))
        ]
        raw = [[124] + rng.choices(range(3), k=4) for _ in range(3)]
        weights = aggregate_edges([entry[0] for entry in book], edges_for_rows(book))
        forbidden = forbidden_pairs(components(adjacency(weights)), raw, set())
        bounds = [0]
        cost, omitted = cheapest_removals(weights, forbidden, bounds)
        verify_smaller(weights, forbidden, cost, omitted, bounds)
        # Also compare to all unweighted registration deletions, with edge multiplicities intact.
        named = edges_for_rows(book)
        grade, minimal = subset_checks(named, list(named), forbidden)
        full = list(named)
        coherent = []
        for k in range(len(full) + 1):
            for selected in combinations(full, k):
                edges = [edge for row in selected for edge in named[row]]
                if explicit_bad(edges, forbidden) is None:
                    coherent.append(selected)
        assert max(map(len, coherent)) == grade["maximum_compatible_rows"]
        assert all(set(rows) not in [set(answer) for answer in coherent] for rows, _, _ in minimal)

    wrapped, corrupted = 0, 0
    returns = {advance: zero_returns(40, advance) for advance in (1, 2)}
    for direction, advance in ((d, a) for d in ("forward", "reverse") for a in (1, 2)):
        gear = GEAR if direction == "forward" else GEAR[::-1]
        d = min(returns[advance])
        phase, h = next((p, count) for p in range(PERIOD) for count in range(d, d * advance + 1)
                        if sum(gear[(p + i) % PERIOD] for i in range(count)) % WIDTH == 0)
        span = [2] * (h - d) + [1] * (2 * d - h)
        start = 0
        raw_a = [124, start]
        for skip in span:
            for _ in range(skip):
                start = (start + gear[phase]) % WIDTH
                phase = (phase + 1) % PERIOD
            raw_a.append(start)
        raw_b = [124, 7]
        book = [("R0", 0, 0, 1, 0, 1), ("R1", 0, d, 1, 0, 1)]
        assert raw_a[1] == raw_a[d + 1]
        report = arm_report(book, [raw_a, raw_b], [raw_a, raw_b], returns[advance])
        assert report["groups"][0]["maximum_compatible_rows"] == 2
        assert report["groups"][0]["minimum_comparisons_removed"] == 0
        wrapped += 1
        corrupted_rows = [raw_a[:3], raw_b]
        corrupted_rows[0][2] = corrupted_rows[0][1]
        bad_book = [("R0", 0, 0, 1, 0, 1), ("R1", 0, 1, 1, 0, 1)]
        bad = arm_report(bad_book, corrupted_rows, corrupted_rows, returns[advance])
        assert bad["groups"][0]["maximum_compatible_rows"] == 1
        assert bad["groups"][0]["minimum_comparisons_removed"] == 1
        assert bad["groups"][0]["minimal_failures"][0]["lag"] == 1
        corrupted += 1
    return {"seeded_tiny_graphs": 128, "wrapped_gear_plants": wrapped, "single_glyph_mutants": corrupted}


if __name__ == "__main__":
    start = utc()
    timer = time.perf_counter()
    protocol = NOTE.read_bytes().split(b"### Follow-up 4 protocol\n", 1)[1].split(b"\n## Limits\n", 1)[0].strip()
    controls = tiny_controls()
    allowed_lags = {}
    for advance in (1, 2):
        allowed_lags[advance] = zero_returns(max(LENGTHS) - 1, advance)
        for direction in ("forward", "reverse"):
            assert allowed_lags[advance] == explicit_zero_returns(max(LENGTHS) - 1, advance, direction)
    csv_bytes, json_bytes, atlas_bytes = CSV.read_bytes(), JSON.read_bytes(), ATLAS.read_bytes()
    raw, panels, _ = load_eyes(csv_bytes, json_bytes)
    physical = [replay.extract_geometry(replay.rendered_rows(panel)) for panel in panels]
    book = atlas_rows(atlas_bytes.decode())
    report = {
        "command": "python3 -B scripts/work/W135/copy_graph.py",
        "start": start, "protocol": pin(protocol), "controls": controls,
        "per_arm_cut_state_cap": BUDGET, "zero_return_lags": {key: sorted(rows) for key, rows in allowed_lags.items()},
        "results": {advance: arm_report(book, raw, physical, allowed_lags[advance]) for advance in (1, 2)},
    }
    report.update({"end": utc(), "elapsed_seconds": time.perf_counter() - timer})
    print(json.dumps(write_json(RESULTS / "copy_graph.json", report), indent=2))
