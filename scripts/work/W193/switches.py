"""Count anchored two-color switch spaces of a checked finite quotient."""

import argparse
import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from time import monotonic

from graph import RECIPES, RESULTS, csv_rows, eye_graph, replay_eye, run_graph, w160
from lift import compare_to_original_paths
from minimum import decode
from native import solve_many
from qualify import mixed_cycle_graph, physical_outputs
from run import save, total_cpu

SEED = 19373


class Elimination:
    def __init__(self):
        self.pivots = {}

    def add(self, row):
        while row:
            p = row.bit_length() - 1
            if p not in self.pivots:
                self.pivots[p] = row
                return
            row ^= self.pivots[p]

    def basis(self, count):
        order = sorted(self.pivots)
        for column in range(count):
            if column not in self.pivots:
                mask = 1 << column
                for p in order:
                    if bin(mask & self.pivots[p]).count("1") % 2:
                        mask |= 1 << p
                yield mask


def index_palette(graph, colors):
    glyphs = set(graph.glyphs)
    vertices = defaultdict(list)
    for v in graph.vertices:
        if v not in glyphs:
            vertices[colors[v]].append(v)
    incident = defaultdict(set)
    for i, (u, _, v) in enumerate(graph.edges):
        for node in (u, v):
            if node not in glyphs:
                incident[colors[node]].add(i)
    return vertices, incident


def switches_for_pair(palette, pair, pinned):
    eligible = sorted(v for color in pair for v in palette[color])
    variables = [v for v in eligible if v not in pinned]
    bits = dict.fromkeys(eligible, 0)
    bits.update({v: 1 << i for i, v in enumerate(variables)})
    return variables, bits


def grouped_rows(edges, indices, eligible):
    groups = defaultdict(list)
    for i in indices:
        u, g, v = edges[i]
        groups[g].append((eligible.get(u), eligible.get(v)))
    for arcs in groups.values():
        sources = []
        targets = []
        both = []
        for left, right in arcs:
            if right is None:
                assert left is not None
                sources.append(left)
            elif left is None:
                targets.append(right)
            else:
                both.append((left, right))
        if both:
            a, b = both[0]
            for u, v in both[1:]:
                yield a ^ b ^ u ^ v
        if sources:
            reference = sources[0]
            for x in sources[1:]:
                yield reference ^ x
            for u, _ in both:
                yield reference ^ u
        if targets:
            reference = targets[0]
            for x in targets[1:]:
                yield reference ^ x
            for _, v in both:
                yield reference ^ v


def literal_pair_rows(edges, eligible):
    """Compare the two equality statements for every same-label pair."""
    groups = defaultdict(list)
    for u, label, v in edges:
        groups[label].append((u, v))
    for edges in groups.values():
        for (u, v), (x, y) in combinations(edges, 2):
            left = (eligible[u] ^ eligible[x]) if u in eligible and x in eligible else 0
            right = (eligible[v] ^ eligible[y]) if v in eligible and y in eligible else 0
            if left != right:
                yield left ^ right


def rank(rows):
    pivots = Elimination()
    for row in rows:
        pivots.add(row)
    return pivots


def compare_ranks(graph, eligible, solution):
    check = Elimination()
    union = Elimination()
    for item in solution.pivots.values():
        union.add(item)
    for row in literal_pair_rows(graph.edges, eligible):
        check.add(row)
        union.add(row)
    assert len(check.pivots) == len(union.pivots) == len(solution.pivots)


def change_colors(colors, pair, variables, bitmask):
    changed = colors.copy()
    values = pair[0] + pair[1]
    for i, vertex in enumerate(variables):
        if bitmask & (1 << i):
            changed[vertex] = values - colors[vertex]
    return changed


def holdings(graph, colors):
    glyphs = set(graph.glyphs)
    anchors = {graph.top}
    for c in set(colors.values()):
        group = [v for v in graph.vertices if v not in glyphs and colors[v] == c]
        if group:
            anchors.add(group[0])
    return anchors


def controls():
    rng = random.Random(SEED)
    cases = [(mixed_cycle_graph(), 5, {})]
    words = ((1, 2, 1), (2, 3, 1))
    for n in (3, 4):
        for _ in range(16):
            ops = [rng.sample(range(n), n) for _ in range(3)]
            rows = [physical_outputs(w, ops, rng.sample(range(n), n)) for w in words]
            original = tuple((w, (None, *obs)) for w, obs in zip(words, rows))
            graph, _ = run_graph(original, range(n))
            assert graph is not None
            cases.append((graph, n, {}))
    witnesses = solve_many(cases, "exact", 3, 1, SEED)
    systems = trials = survivors = largest = 0
    for (graph, largest_color, _), (colors, _) in zip(cases, witnesses):
        assert colors is not None
        vertices, incident = index_palette(graph, colors)
        for anchor in (set(), holdings(graph, colors)):
            for pair in combinations(sorted(vertices), 2):
                variables, eligible = switches_for_pair(vertices, pair, anchor)
                system = rank(grouped_rows(graph.edges, incident[pair[0]] | incident[pair[1]], eligible))
                compare_ranks(graph, eligible, system)
                count = len(variables)
                accepted = 0
                for mask in range(1 << count):
                    alternative = change_colors(colors, pair, variables, mask)
                    try:
                        graph.check(alternative, largest_color)
                    except AssertionError:
                        continue
                    accepted += 1
                assert accepted == 1 << (count - len(system.pivots))
                systems += 1
                trials += 1 << count
                survivors += accepted
                largest = max(largest, count)
    save("switch_controls.json", {"cases": len(cases), "systems": systems, "assignments": trials,
                                 "verified": survivors, "largest_system": largest, "seed": SEED})


def inspect(key):
    wall = monotonic()
    start = total_cpu()
    initial = json.loads((RESULTS / f"{key}.json").read_text())
    small = json.loads((RESULTS / f"{key}_minimum.json").read_text())
    assert small["minimum_active_sites"] == 68
    graph, words, rows, _, trie, back, info = eye_graph(w160.load_rows(), csv_rows(), RECIPES[key])
    colors = decode(graph, small["witness"])
    replay_eye(graph, colors, trie, back)
    panel = 7
    _, positions, _, roots, _ = trie
    pinned = {back[roots[positions[panel, t, 1]]] for t in range(1, len(rows[panel]) + 1)}
    assert sorted(colors[v] for v in pinned) == list(range(68))
    pinned.add(graph.top)
    palette, incident = index_palette(graph, colors)
    assert sorted(palette) == list(range(68))
    menu = tuple(combinations(range(68), 2))
    fixed_checks = {menu[0], menu[1], (1, 2), menu[-1]}
    histogram = Counter()
    rungs = []
    checked = {}
    best = None
    for pair in menu:
        if total_cpu() - start > 155:
            break
        variables, eligible = switches_for_pair(palette, pair, pinned)
        result = rank(grouped_rows(graph.edges, incident[pair[0]] | incident[pair[1]], eligible))
        nullity = len(variables) - len(result.pivots)
        assert nullity >= 0
        histogram[nullity] += 1
        rungs.append(nullity)
        if best is None or nullity > best[0]:
            best = (nullity, pair, variables, eligible, result)
        if pair in fixed_checks:
            compare_ranks(graph, eligible, result)
            checked[pair] = nullity
    dimension, pair, variables, eligible, system = best
    compare_ranks(graph, eligible, system)
    checked[pair] = dimension
    spanning = tuple(system.basis(len(variables)))
    assert len(spanning) == dimension
    assert all(all(bin(mask & row).count("1") % 2 == 0 for row in system.pivots.values())
               for mask in spanning)
    selected = []
    if spanning:
        total = 0
        for vector in spanning:
            total ^= vector
        for mask in dict.fromkeys((spanning[0], spanning[-1], total)):
            alternative = change_colors(colors, pair, variables, mask)
            assert all(alternative[v] == colors[v] for v in pinned)
            assert compare_to_original_paths(graph, alternative, trie, back, words, rows) == info["original_edges"]
            replay_eye(graph, alternative, trie, back)
            selected.append([v for v in variables if alternative[v] != colors[v]])
    elapsed = total_cpu() - start
    assert elapsed + initial["cpu_seconds"] + small["cpu_seconds"] < 900
    assert elapsed < 180
    record = {"catalogue": key, "menu_size": len(menu), "decided": len(rungs),
              "pinned_sites": len(pinned), "histogram": dict(sorted(histogram.items())),
              "menu_nullities": rungs, "lexicographic_best": pair, "nullity": dimension,
              "variable_count": len(variables), "independent_ranks": sorted(checked.items()),
              "replayed_vertex_switches": selected, "cpu_seconds": elapsed,
              "elapsed_seconds": monotonic() - wall}
    save(f"{key}_switches.json", record)
    print(key, len(rungs), dict(sorted(histogram.items())), "best", pair, dimension,
          "replay changes", list(map(len, selected)), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=(*RECIPES, "controls"))
    args = parser.parse_args()
    if args.case == "controls":
        controls()
    else:
        qualification = json.loads((RESULTS / "switch_controls.json").read_text())
        assert qualification["cases"] == 33 and qualification["assignments"] > 0
        inspect(args.case)


if __name__ == "__main__":
    main()
