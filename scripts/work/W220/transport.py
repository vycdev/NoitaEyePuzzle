"""Exact structural repair of the three-arrow composition relaxation."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
import hashlib
import json
import random
from time import monotonic

from certificates import mask_for, omission_menu
from inputs import GENERATED, IDS, Packet, input_csv, input_json, positions, triangles
from repair import Budget
from w220 import save

SEED = 202612042206
LAYERS = {8: (0, 1), 10: (0, 2), 14: (1, 2)}


def endpoints(arrow):
    i, x, y = arrow
    a, b = LAYERS[i]
    return (a, x), (b, y)


def components(packet, omitted=()):
    graph = defaultdict(list)
    for j, arrow in enumerate(packet.types):
        if j in omitted or arrow[0] not in LAYERS:
            continue
        a, b = endpoints(arrow)
        graph[a].append((b, j))
        graph[b].append((a, j))
    assert all(len(edges) <= 2 for edges in graph.values())
    result = []
    remaining = set(graph)
    while remaining:
        anchor = min(remaining)
        known = {anchor}
        scan = [anchor]
        for x in scan:
            for y, _ in graph[x]:
                if y not in known:
                    known.add(y)
                    scan.append(y)
        remaining.difference_update(known)
        tips = [x for x in scan if len(graph[x]) == 1]
        assert len(tips) in (0, 2)
        cyclic = not tips
        first = min(tips) if tips else anchor
        nodes, edges = [first], []
        while True:
            choices = [(dest, edge) for dest, edge in graph[nodes[-1]]
                       if not edges or edge != edges[-1]]
            if not choices:
                break
            dest, edge = min(choices)
            edges.append(edge)
            if dest == first:
                break
            nodes.append(dest)
        assert set(nodes) == known
        assert len(edges) == len(nodes) - (not cyclic)
        assert all(nodes[j][0] != nodes[j + 1][0] for j in range(len(nodes) - 1))
        assert all(len({x[0] for x in nodes[j:j + 3]}) == 3 for j in range(len(nodes) - 2))
        if cyclic:
            assert len(nodes) % 3 == 0
        result.append((nodes, edges, cyclic))
    return result


def completion(packet, omitted, parts):
    incomplete = [{layer: glyph for layer, glyph in nodes} for nodes, _, _ in parts]
    assert all(len(a) == len(b[0]) for a, b in zip(incomplete, parts))
    assert len(incomplete) <= packet.p
    incomplete.extend({} for _ in range(packet.p - len(incomplete)))
    for layer in range(3):
        assigned = {row[layer] for row in incomplete if layer in row}
        remainder = iter(sorted(set(range(packet.p)) - assigned))
        for row in incomplete:
            if layer not in row:
                row[layer] = next(remainder)
    perms = {i: {} for i in IDS}
    for row in incomplete:
        for i, (start, end) in LAYERS.items():
            perms[i][row[start]] = row[end]
    for j, (i, x, y) in enumerate(packet.types):
        if i == 17 and j not in omitted:
            assert x not in perms[17] and y not in perms[17].values()
            perms[17][x] = y
    missing_inputs = sorted(set(range(packet.p)) - perms[17].keys())
    missing_outputs = sorted(set(range(packet.p)) - set(perms[17].values()))
    perms[17].update(zip(missing_inputs, missing_outputs))
    truth = set(range(packet.p))
    assert all(set(perm) == set(perm.values()) == truth for perm in perms.values())
    for x in truth:
        assert perms[10][x] == perms[14][perms[8][x]]
    kept_count = 0
    for i, physical in packet.physical.items():
        for x, y in physical:
            j = packet.by_arrow[i, x, y]
            if j not in omitted:
                assert perms[i][x] == y
                kept_count += 1
    return {"permutations": {i: [perms[i][x] for x in range(packet.p)] for i in IDS},
            "rows_replayed": kept_count}


def valid_with_union(packet, omitted):
    """Independent literal condition, with one disjoint set per panel label."""
    leader = {(layer, glyph): (layer, glyph) for layer in range(3) for glyph in range(packet.p)}

    def find(vertex):
        while leader[vertex] != vertex:
            vertex = leader[vertex]
        return vertex

    for j, arrow in enumerate(packet.types):
        if j not in omitted and arrow[0] in LAYERS:
            a, b = endpoints(arrow)
            leader[find(a)] = find(b)
    groups = defaultdict(list)
    for vertex in leader:
        groups[find(vertex)].append(vertex[0])
    return (all(len(group) == len(set(group)) for group in groups.values())
            and sum(len(g) > 1 for g in groups.values()) <= packet.p)


def check_f5(budget):
    rng = random.Random(SEED)
    full = tuple(permutations(range(5)))
    dispositions = Counter()
    for test in range(65):
        budget.check()
        if test == 64:
            rows = {8: ((0, 0), (1, 1)), 10: ((2, 2), (3, 3)),
                    14: ((2, 0), (3, 1)), 17: ()}
        else:
            actions = dict(zip((8, 14, 10), (rng.choice(full) for _ in range(3))))
            if test < 32:
                actions[10] = tuple(actions[14][y] for y in actions[8])
            rows = {i: tuple((x, actions[i][x]) for x in rng.sample(range(5), rng.randrange(6)))
                    if i != 17 else () for i in IDS}
        packet = Packet(5, rows)
        masks = {i: {f: mask_for(j for j, (m, x, y) in enumerate(packet.types)
                                if i == m and f[x] != y)
                     for f in full}
                 for i in LAYERS}
        satisfying = set()
        for f in full:
            for g in full:
                h = tuple(g[x] for x in f)
                mask = masks[8][f] | masks[14][g] | masks[10][h]
                if bin(mask).count("1") <= 3:
                    satisfying.add(mask)
        for subset in omission_menu(len(packet.types), 3):
            missing = mask_for(subset)
            truth = any(mask & missing == mask for mask in satisfying)
            parts = components(packet, subset)
            found = len(parts) <= 5 and all(len(nodes) <= 3 for nodes, _, _ in parts)
            assert truth == found == valid_with_union(packet, subset)
            if found:
                completion(packet, set(subset), parts)
            dispositions["compatible" if found else "excluded"] += 1
        if test == 64:
            assert not valid_with_union(packet, ()) and len(components(packet)) == 6
    return {"packets": 65, "permutation_pairs_per_packet": len(full) ** 2,
            "dispositions": dispositions}


def cut_constraints(parts):
    cores = set()
    for _, edges, cyclic in parts:
        if len(edges) < 3 or (len(edges) == 3 and cyclic):
            continue
        path = edges + edges[:2] if cyclic else edges
        for start in range(len(path) - 2):
            cores.add(tuple(sorted(path[start:start + 3])))
    return sorted(cores)


def minimum_graph_cuts(parts):
    return sum((len(vertices) + 2) // 3 - (not cyclic)
               for vertices, _, cyclic in parts if len(vertices) > 3)


def independent_segmentations(parts, extra, limit):
    def safe_cut(edges, cyclic, selected):
        if cyclic:
            if not selected:
                return len(edges) == 3
            breaks = sorted(selected)
            return max(b - a for a, b in zip(breaks, breaks[1:] + [breaks[0] + len(edges)])) <= 3
        breaks = [-1, *sorted(selected), len(edges)]
        return max(b - a for a, b in zip(breaks, breaks[1:])) <= 3

    feasible = []
    for _, edges, cyclic in parts:
        selections = [tuple(edges[j] for j in cut)
                      for cut in omission_menu(len(edges), limit) if safe_cut(edges, cyclic, cut)]
        if not selections:
            return set()
        feasible.append(selections)
    feasible.append([tuple(extra[j] for j in cut) for cut in omission_menu(len(extra), limit)])
    states = {()}
    for choices in feasible:
        states = {tuple(sorted((*a, *b))) for a in states for b in choices if len(a) + len(b) <= limit}
    return states


def solve_eye(budget):
    json_rows, _ = input_json()
    eye_rows, _ = input_csv()
    assert json_rows == eye_rows
    packet = Packet(83, eye_rows)
    maps = {i: dict(rows) for i, rows in eye_rows.items()}
    for i, rows in eye_rows.items():
        assert len(maps[i]) == len(set(rows)) == len(set(maps[i].values()))
    f, h, g = (maps[i] for i in (8, 10, 14))
    triangle_sets = []
    for x, y in sorted(f.items()):
        if y in g and x in h and g[y] == h[x]:
            z = h[x]
            triangle_sets.append((packet.by_arrow[8, x, y], packet.by_arrow[14, y, z],
                                  packet.by_arrow[10, x, z]))
    assert len({j for tri in triangle_sets for j in tri}) == 3 * len(triangle_sets)
    placed = {}
    for window, rows in zip(positions(), eye_rows.values()):
        for (src, dst), (x, y) in zip(window, rows):
            assert placed.setdefault(src, x) == x and placed.setdefault(dst, y) == y
    from_positions = {
        (packet.by_arrow[8, placed[src], placed[mid]], packet.by_arrow[14, placed[mid], placed[dst]],
         packet.by_arrow[10, placed[src], placed[dst]])
        for src, mid, dst in triangles(positions())
    }
    assert from_positions <= set(triangle_sets)
    parts = components(packet)
    cores = cut_constraints(parts)
    lower = minimum_graph_cuts(parts)
    masks = tuple(mask_for(needed) for needed in cores)
    witnesses = []
    counts = Counter()
    graph_sets = set()
    for n, subset in enumerate(omission_menu(len(packet.types), 4)):
        if n % 4096 == 0:
            budget.check()
        code = mask_for(subset)
        if all(code & needed for needed in masks):
            graph_sets.add(subset)
            counts[len(subset)] += 1
            if len(subset) == lower:
                remaining = components(packet, subset)
                assert valid_with_union(packet, subset)
                witnesses.append({"omitted": subset, **completion(packet, set(subset), remaining)})
    side = [j for j, arrow in enumerate(packet.types) if arrow[0] == 17]
    assert independent_segmentations(parts, side, 4) == graph_sets
    assert min(counts, default=5) == min(lower, 5)
    path_data = [{"nodes": nodes, "edges": edges, "cycle": cyclic}
                 for nodes, edges, cyclic in parts]
    generated = GENERATED / "composition_candidates.json"
    serial = (json.dumps(sorted(graph_sets), separators=(",", ":")) + "\n").encode()
    generated.write_bytes(serial)
    return {
        "triangles": triangle_sets, "position_triangle_cells": len(triangles(positions())),
        "positional_triangle_types": len(from_positions),
        "guaranteed_identity_through": len(triangle_sets) - 2,
        "parts": path_data, "core_triples": cores, "minimum_under_composition": lower,
        "compatible_counts_by_size_through_four": [counts[n] for n in range(5)],
        "minimum_witnesses": witnesses, "candidate_manifest": {
            "file": str(generated.relative_to(GENERATED.parents[1])),
            "bytes": len(serial), "sha256": hashlib.sha256(serial).hexdigest(),
            "regenerate": "python3 -B scripts/work/W220/transport.py",
        },
    }


def main():
    start = monotonic()
    budget = Budget(180)
    tiny = check_f5(budget)
    results = solve_eye(budget)
    results["F5"] = tiny
    results["time_cpu_seconds"] = budget.used
    results["time_wall_seconds"] = monotonic() - start
    save("composition", results)
    print("Composition support", len(results["triangles"]), "minimum",
          results["minimum_under_composition"], "through four",
          results["compatible_counts_by_size_through_four"], flush=True)


if __name__ == "__main__":
    main()
