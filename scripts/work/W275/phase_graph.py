"""Verify exact-copy contradictions without using a torus, chart or key."""

import random
import time
from collections import defaultdict, deque
from itertools import combinations, product

import copy_windows as copies
import periodic_bounds as periods
import recheck as trial


SEED = 2026120327505
CPU_CAP = 90


def graph_edges(cipher, masks, sharing):
    variables = [periods.variable(i, sharing) for i in range(len(cipher))]
    evidence = defaultdict(list)
    for (a, b), rows in masks.items():
        edge = tuple(sorted(((*variables[a], cipher[a]), (*variables[b], cipher[b]))))
        if edge[0] != edge[1]:
            evidence[edge].append((a, b, rows))
    return {
        edge: (sum_rows(cells), cells)
        for edge, cells in sorted(evidence.items())
    }


def sum_rows(cells):
    support = 0
    for _, _, rows in cells:
        support |= rows
    return support


def shortest_path(adjacency, source, target):
    pending = deque([source])
    parent = {source: None}
    while target not in parent:
        here = pending.popleft()
        for neighbor in adjacency[here]:
            if neighbor not in parent:
                parent[neighbor] = here
                pending.append(neighbor)
    path = [target]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return tuple(reversed(path))


def contradiction(evidence, omitted):
    adjacency = defaultdict(list)
    for (left, right), (support, _) in evidence.items():
        if support & ~omitted:
            adjacency[left].append(right)
            adjacency[right].append(left)
    seen = set()
    for start in sorted(adjacency):
        if start in seen:
            continue
        glyphs = {}
        pending = [start]
        seen.add(start)
        while pending:
            node = pending.pop()
            variable = node[:-1]
            if variable in glyphs:
                return shortest_path(adjacency, glyphs[variable], node)
            glyphs[variable] = node
            for other in adjacency[node]:
                if other not in seen:
                    seen.add(other)
                    pending.append(other)
    return ()


def certify_path(path, evidence, omitted, physical=False):
    assert len(path) >= 2 and path[0][:-1] == path[-1][:-1] and path[0] != path[-1]
    supports = []
    details = []
    for left, right in zip(path, path[1:]):
        support, cells = evidence[tuple(sorted((left, right)))]
        assert support & ~omitted
        supports.append(support)
        if physical:
            a, b, rows = next(cell for cell in cells if cell[2] & ~omitted)
            details.append({"from": left, "to": right, "physical_pair": [copies.SLOTS[a], copies.SLOTS[b]],
                            "atlas_rows": [f"P{i + 1:02}" for i in range(18) if rows & (1 << i)]})
    return supports, details


def independent(evidence):
    nodes = sorted({node for edge in evidence for node in edge})
    index = {node: i for i, node in enumerate(nodes)}
    by_edge = [(index[left], index[right], support) for (left, right), (support, _) in evidence.items()]
    variables = [node[:-1] for node in nodes]

    def check(omitted):
        edges = [(a, b) for a, b, support in by_edge if support & ~omitted]
        groups = copies.by_union(len(nodes), edges)
        return any(len({variables[i] for i in group}) < len(group) for group in groups)

    return check


def count_bits(value):
    return bin(value).count("1")


def find_minimum(evidence, row_count):
    pending, visited = [0], set()
    best = row_count
    witnesses = []
    while pending:
        omit = pending.pop()
        if omit in visited or count_bits(omit) > best:
            continue
        visited.add(omit)
        path = contradiction(evidence, omit)
        if not path:
            if count_bits(omit) < best:
                best = count_bits(omit)
                witnesses.clear()
            witnesses.append(omit)
        elif count_bits(omit) < best:
            supports, _ = certify_path(path, evidence, omit)
            pending.extend(sorted({omit | support for support in supports}, reverse=True))
    return best, sorted(witnesses), len(visited)


def validate_minimum(check, best, original, row_count):
    begin = time.process_time()
    tested = 0
    floor_drops = {}
    found = []
    for count in range(max(best, 2) + 1):
        survivors = 0
        for indices in combinations(range(row_count), count):
            if time.process_time() - begin > CPU_CAP:
                return tested, floor_drops, False
            omit = sum(1 << index for index in indices)
            tested += 1
            if not check(omit):
                survivors += 1
                if count == best:
                    found.append(omit)
        assert count >= best or survivors == 0
        if count <= 2:
            floor_drops[count] = survivors
    assert sorted(found) == original
    return tested, floor_drops, True


def validate_tiny():
    nodes = tuple(product(range(2), range(2)))
    raw_edges = tuple(combinations(nodes, 2))
    choices = ((0, 1), (1, 0))
    for mask in range(1 << len(raw_edges)):
        edges = {edge: (1 << i, ()) for i, edge in enumerate(raw_edges) if mask & (1 << i)}
        check = independent(edges)
        best, forest, _ = find_minimum(edges, len(raw_edges))
        validate_minimum(check, best, forest, len(raw_edges))
        for removed in range(1 << len(raw_edges)):
            active = [edge for i, edge in enumerate(raw_edges) if mask & ~removed & (1 << i)]
            feasible = any(
                all(maps[a][c] == maps[b][d] for (a, c), (b, d) in active)
                for maps in product(choices, repeat=2)
            )
            assert check(removed) == bool(contradiction(edges, removed)) == (not feasible)
    path_edges = [((0, 0), (1, 0)), ((1, 0), (2, 0)), ((0, 1), (2, 0))]
    three_hop = {edge: (1 << i, ()) for i, edge in enumerate(path_edges)}
    path = contradiction(three_hop, 0)
    assert len(path) == 4 and len(certify_path(path, three_hop, 0)[0]) == 3
    assert find_minimum(three_hop, 3)[:2] == (1, [1, 2, 4])
    return (1 << len(raw_edges)) ** 2


def qualify(masks):
    rng = random.Random(SEED)
    components = copies.by_union(len(copies.SLOTS), masks)
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    checked = 0
    for sharing in periods.SHARING:
        variables = [periods.variable(i, sharing) for i in range(len(copies.SLOTS))]
        for _ in range(2):
            maps = {}
            for variable in sorted(set(variables)):
                chart_order = chart.copy()
                rng.shuffle(chart_order)
                maps[variable] = chart_order
            ranks = {}
            for component in components:
                rank = rng.randrange(83)
                ranks.update({node: rank for node in component})
            cipher = []
            for i, (name, length) in enumerate(zip(trial.NAMES, trial.LENGTHS)):
                start = copies.INDEX[name, 0]
                nodes = range(start, start + length)
                frame = (91 + 7 * i + checked) % 125
                values = [frame] + [maps[variables[node]][ranks[node]] for node in nodes]
                rows = trial.synthetic_rows(values)
                slots = trial.triangles(rows)
                replayed = [slot["value"] for slot in slots]
                assert replayed == values and rows == trial.restore(replayed, rows, slots)
                assert [maps[variables[node]].index(glyph) for node, glyph in zip(nodes, replayed[1:])] == [
                    ranks[node] for node in nodes
                ]
                cipher.extend(replayed[1:])
            evidence = graph_edges(cipher, masks, sharing)
            assert not contradiction(evidence, 0) and not independent(evidence)(0)
            checked += 1
    return checked


def run():
    started = trial.utc_now()
    begin = time.monotonic()
    windows = copies.atlas_edges()
    masks = periods.row_masks(windows)
    tiny = validate_tiny()
    plants = qualify(masks)
    bodies, _, _ = trial.read_eye(trial.CSV.read_bytes(), trial.JSON.read_bytes())
    cipher = [glyph for body in bodies.values() for glyph in body[1:]]
    outcomes = {}
    for sharing in periods.SHARING:
        evidence = graph_edges(cipher, masks, sharing)
        path = contradiction(evidence, 0)
        check = independent(evidence)
        best, omissions, branch_count = find_minimum(evidence, len(windows))
        subsets_checked, small_survivors, verified = validate_minimum(check, best, omissions, len(windows))
        outcomes[sharing] = {
            "active_graph_edges": len(evidence),
            "witness": certify_path(path, evidence, 0, physical=True)[1] if path else [],
            "minimum_omissions": best if verified else None,
            "earliest_clearing_subsets": [
                [label for index, label in enumerate(windows) if omit & (1 << index)] for omit in omissions
            ] if verified else [],
            "subsets_checked": subsets_checked,
            "branch_nodes": branch_count,
            "survivors_by_small_omission_count": small_survivors,
        }
    trial.finish_json(trial.RESULTS / "phase_graph.json", {
        "started_utc": started,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.monotonic() - begin,
        "tiny_graph_and_omission_cases": tiny,
        "supplied_plants": plants,
        "seed": SEED,
        "outcomes": outcomes,
    })


if __name__ == "__main__":
    run()
