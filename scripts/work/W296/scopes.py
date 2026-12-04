"""Recheck each atlas configuration with panel and occurrence-specific variables."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import random
import resource
from time import monotonic, process_time

from algebra import Arrow, cancel_witness, set_bits, xor_columns, xor_rows
from inputs import GLYPHS, PANELS, configurations, eyes, save


def template(passages):
    return [(row, j, ((p.left, p.left_start + j), (p.right, p.right_start + j)))
            for row, p in enumerate(passages) for j in range(p.length)]


def labelled(layout, data):
    return [(row, offset, [(*key, data[key]) for key in address]) for row, offset, address in layout]


def lift(records, scope):
    known = {}
    refs = []
    for row, offset, cells in records:
        keys = []
        for panel, position, label in cells:
            key = (panel, label if scope == "panel" else position)
            assert known.setdefault(key, label) == label
            keys.append(key)
        refs.append((row, offset, *keys))
    ordered = sorted(known)
    to_id = {key: i for i, key in enumerate(ordered)}
    nodes = [(panel, address, known[panel, address]) for panel, address in ordered]
    return [Arrow(row, offset, to_id[u], to_id[v]) for row, offset, u, v in refs], nodes


def scoped_check(arrows, physical, nodes, row_count, ids):
    rank, classes, supports = xor_rows(arrows, len(nodes), ids)
    assert (rank, classes) == xor_columns(physical, len(nodes), row_count, ids[::-1])
    per_scope = []
    pair_total = 0
    kept = set(ids)
    for group, traces in zip(classes, supports):
        by_panel = defaultdict(list)
        for node, trace in zip(group, [0, *traces]):
            by_panel[nodes[node][0]].append((node, trace))
        for members in by_panel.values():
            if len({nodes[node][2] for node, _ in members}) < 2:
                continue
            for (a, u), (b, v) in combinations(members, 2):
                if nodes[a][2] != nodes[b][2]:
                    cancel_witness(physical, kept, list(set_bits(u ^ v)), (a, b))
                    pair_total += 1
            base_node, base = members[0]
            paths = [list(set_bits(base ^ trace)) for node, trace in members[1:]]
            # The stored anchor routes reconstruct all earlier direct pair checks.
            for (node, _), path in zip(members[1:], paths):
                cancel_witness(physical, kept, path, (base_node, node))
            per_scope.append({"nodes": [node for node, _ in members], "anchor_paths": paths})
    return {"rank": rank, "within_panel_distinct_label_pairs": pair_total, "classes": per_scope}


def components(layout):
    links = defaultdict(set)
    for _, _, (a, b) in layout:
        links[a].add(b)
        links[b].add(a)
    out = []
    visited = set()
    for start in sorted(links):
        if start in visited:
            continue
        visited.add(start)
        stack = [start]
        cluster = []
        while stack:
            a = stack.pop()
            cluster.append(a)
            for neighbour in sorted(links[a]):
                if neighbour not in visited:
                    visited.add(neighbour)
                    stack.append(neighbour)
        out.append(sorted(cluster))
    return out


def component_stats(layout, labels):
    clusters = components(layout)
    return {
        "components": len(clusters),
        "trigrams": sum(map(len, clusters)),
        "components_with_two_positions_in_one_panel": sum(
            len({p for p, _ in cluster}) != len(cluster) for cluster in clusters
        ),
        "components_with_distinct_labels_in_one_panel": sum(
            len({(p, labels[p, i]) for p, i in cluster}) > len({p for p, _ in cluster})
            for cluster in clusters
        ),
    }


def tiny_control():
    charts = list(permutations(range(4), 2))
    source = [(row, x * 2 + y, [(a, x, x), (b, y, y)])
              for row, (a, b) in enumerate(("AB", "BC", "AC"))
              for x, y in product(range(2), repeat=2)]
    arrows, nodes = lift(source, "panel")
    layouts = 1 << len(arrows)
    good = bytearray(layouts)
    literal_draws = 0
    for chart in product(charts, repeat=3):
        coords = [c for panel in chart for c in panel]
        support = [[0] * 4 for _ in range(3)]
        for i, a in enumerate(arrows):
            support[a.row][coords[a.source] ^ coords[a.target]] |= 1 << i
        for first, second, third in product(range(4), repeat=3):
            good[support[0][first] | support[1][second] | support[2][third]] = 1
            literal_draws += 1
    for mask in range(layouts - 1, -1, -1):
        if good[mask]:
            for i in set_bits(mask):
                good[mask ^ (1 << i)] = 1

    legal, collisions = 0, 0
    for mask, expected in enumerate(good):
        report = scoped_check(arrows, arrows, nodes, 3, list(set_bits(mask)))
        count = report["within_panel_distinct_label_pairs"]
        assert bool(expected) == (count == 0)
        legal += expected
        collisions += count
    return {"menu": layouts, "literal_chart_mask_assignments": literal_draws,
            "legal": legal, "excluded": layouts - legal, "collision_pairs": collisions}


def random_charts(rng, panels):
    maps = {}
    inverse = {}
    shifts = {}
    for panel in panels:
        basis = list(range(GLYPHS))
        rng.shuffle(basis)
        shifts[panel] = rng.randrange(128)
        maps[panel] = [x ^ shifts[panel] for x in basis]
        inverse[panel] = {base: glyph for glyph, base in enumerate(basis)}
        assert len(set(maps[panel])) == GLYPHS
    return maps, inverse, shifts


def qualify_full(passages):
    seed = 2026120429605
    rng = random.Random(seed)
    atlas_layout = template(passages)
    clusters = components(atlas_layout)
    short_layout = []
    for row, panel, other, left, right in ((0, "A", "B", 0, 0), (1, "B", "C", 0, 0),
                                           (2, "A", "C", 1, 0)):
        short_layout.extend((row, j, ((panel, left + j), (other, right + j))) for j in range(2))
    counts = Counter()

    def compare(records, masks, chart, row_count, planted_bad=None):
        if planted_bad is None:
            for row, _, ((p, _, x), (q, _, y)) in records:
                assert chart[p][x] ^ masks[row] == chart[q][y]
                counts["valid_incidence_replays"] += 1
        for scope in ("panel", "physical"):
            arrows, nodes = lift(records, scope)
            r = scoped_check(arrows, arrows, nodes, row_count, list(range(len(arrows))))
            if planted_bad is None:
                assert not r["within_panel_distinct_label_pairs"]
            else:
                want = {(planted_bad[0], label) for label in planted_bad[1:]}
                assert any(want <= {(nodes[i][0], nodes[i][2]) for i in e["nodes"]}
                           for e in r["classes"])
                assert r["within_panel_distinct_label_pairs"]
                counts[scope + "_mutated_collision_pairs"] += r["within_panel_distinct_label_pairs"]
            counts[scope + "_cases"] += 1

    for _ in range(24):
        chart, inverse, shifts = random_charts(rng, PANELS)
        labels = {}
        for cluster in clusters:
            coordinate = rng.randrange(GLYPHS)
            for p, i in cluster:
                labels[p, i] = inverse[p][coordinate]
        masks = [shifts[p.left] ^ shifts[p.right] for p in passages]
        compare(labelled(atlas_layout, labels), masks, chart, len(passages))
        counts["atlas_geometric_positives"] += 1

        chart, inverse, shifts = random_charts(rng, "ABC")
        first, second, wrong = rng.sample(range(GLYPHS), 3)
        labels = {key: inverse[key[0]][first if key[1] % 2 == 0 else second]
                  for _, _, edge in short_layout for key in edge}
        masks = [shifts["A"] ^ shifts["B"], shifts["B"] ^ shifts["C"],
                 shifts["A"] ^ shifts["C"] ^ first ^ second]
        compare(labelled(short_layout, labels), masks, chart, 3)
        expected = ("A", labels["A", 0], inverse["A"][wrong])
        labels["A", 2] = expected[-1]
        assert sum(("A", 2) in edge for _, _, edge in short_layout) == 1
        compare(labelled(short_layout, labels), masks, chart, 3, expected)
        counts["shifted_triangle_pairs"] += 1
    return {"seed": seed, "counts": dict(counts)}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 301))
    wall, cpu = monotonic(), process_time()
    tiny = tiny_control()
    # Read atlas offsets alone for the full qualification before opening the tapes.
    from inputs import ATLAS, atlas_passages
    full = qualify_full(atlas_passages(ATLAS.read_text()))

    passages, primary, _, catalogue = eyes()
    layout = template(passages)
    names = {p.name: r for r, p in enumerate(passages)}
    original = [(names[item["row"]], item["offset"],
                 [(cell["panel"], cell["trigram"] - 1, cell["label"]) for cell in item["cells"]])
                for item in catalogue["incidences_by_id"]]
    labels = {}
    for a, (_, _, endpoints) in zip(primary, layout):
        for (p, i), label in zip(endpoints, (a.source, a.target)):
            assert labels.setdefault((p, i), label) == label
    registered = labelled(layout, labels)
    assert registered == original

    arms = {}
    for scope in ("panel", "physical"):
        a, nodes = lift(registered, scope)
        b, grid_nodes = lift(original, scope)
        assert a == b and nodes == grid_nodes
        cases = []
        for trim, removed, ids in configurations(a, passages):
            result = scoped_check(a, b, nodes, len(passages), ids)
            case = {"trim_from_each_end": trim, "omitted_row": None if removed < 0 else passages[removed].name,
                    **result}
            if scope == "physical":
                case["position_graph"] = component_stats([layout[i] for i in ids], labels)
                # Components with one trigram per panel cannot yield scoped ties.
                if case["position_graph"]["components_with_distinct_labels_in_one_panel"] == 0:
                    assert result["within_panel_distinct_label_pairs"] == 0
            cases.append(case)
        arms[scope] = {"nodes": nodes, "cases": cases}

    result = {"tiny": tiny, "shape_controls": full, "eye": arms,
              "time": {"seconds": monotonic() - wall, "cpu_seconds": process_time() - cpu}}
    save("scopes.json", result)
    print(tiny, full, result["time"])


if __name__ == "__main__":
    main()
