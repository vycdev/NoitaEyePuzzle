"""Seven-bit certificates based only on the atlas's physical endpoint geometry."""

from collections import Counter, defaultdict
from itertools import product
import random
import resource
from time import monotonic, process_time

from algebra import Arrow, xor_columns, xor_rows
from inputs import ATLAS, GLYPHS, atlas_passages, save
from scopes import components, template


def panel_parts(layout):
    links = defaultdict(set)
    for _, _, ((a, _), (b, _)) in layout:
        links[a].add(b)
        links[b].add(a)
    parts = []
    remaining = set(links)
    while remaining:
        first = min(remaining)
        remaining.remove(first)
        stack, part = [first], {first}
        while stack:
            a = stack.pop()
            for b in sorted(links[a] & remaining):
                remaining.remove(b)
                stack.append(b)
                part.add(b)
        parts.append(part)
    return parts


def part_packing(edges):
    groups = components(edges)
    rows = sorted({row for row, _, _ in edges})
    graph = defaultdict(list)
    for row, _, (a, b) in edges:
        graph[a].append((b, row))
        graph[b].append((a, row))

    trials = 0
    for low_bits in (0, 1):
        possible_low = 1 << low_bits
        if len(groups) * possible_low > 128:
            continue
        for direction in product(range(possible_low), repeat=len(rows)):
            trials += 1
            masks = dict(zip(rows, direction))
            data = {}
            feasible = True
            for index, group in enumerate(groups):
                root = group[0]
                data[root] = index * possible_low
                queue = [root]
                while queue:
                    a = queue.pop()
                    for b, row in graph[a]:
                        expected = data[a] ^ masks[row]
                        if b not in data:
                            data[b] = expected
                            queue.append(b)
                        elif data[b] != expected:
                            feasible = False
                panel_tags = {(p, data[p, i]) for p, i in group}
                if len(panel_tags) != len(group):
                    feasible = False
                if not feasible:
                    break
            if feasible:
                return {"nodes": data, "masks": masks, "base_count": len(groups),
                        "low_bits": low_bits, "trials": trials}
    return None


def two_routes(layout):
    all_nodes, all_masks, signatures = {}, {}, []
    for panels in panel_parts(layout):
        within = [e for e in layout if e[2][0][0] in panels]
        certificate = part_packing(within)
        if certificate is None:
            return None
        all_nodes.update(certificate["nodes"])
        all_masks.update(certificate["masks"])
        signatures.append({"panels": sorted(panels),
                           **{key: certificate[key] for key in ("base_count", "low_bits", "trials")}})
    return all_nodes, all_masks, signatures


def literal_replay(arrows, tags, masks):
    used = set()
    for row, _, (left, right) in arrows:
        used.update((left, right))
        assert tags[left] ^ masks[row] == tags[right]
    assert set(tags) == used
    assert all(0 <= value < 128 for value in [*tags.values(), *masks.values()])
    assert len({(p, tags[p, i]) for p, i in used}) == len(used)
    return len(arrows)


def cube_counterexample():
    forms = list(range(16)) + [j << 4 for j in range(1, 16)]
    chart = forms + sorted(set(range(256)) - set(forms))[:GLYPHS - len(forms)]
    index = {x: i for i, x in enumerate(forms)}
    arrows = []
    edge_from = {}
    for base in (0, 4):
        cube = [j << base for j in range(16)]
        for direction in range(base, base + 4):
            bit = 1 << direction
            for point in cube:
                if not point & bit:
                    off = len(arrows)
                    arrows.append(Arrow(direction, off, index[point], index[point ^ bit]))
                    edge_from[point, direction] = off
    assert len(chart) == len(set(chart)) == GLYPHS
    assert all(chart[a.source] ^ (1 << a.row) == chart[a.target] for a in arrows)

    ids = list(range(len(arrows)))
    rank, classes, _ = xor_rows(arrows, GLYPHS, ids)
    assert (rank, classes) == xor_columns(arrows, GLYPHS, 8, ids[::-1])
    assert not classes
    paths = {}
    for point in forms:
        partial = 0
        traces = []
        glyphs, directions = Counter(), Counter()
        for direction in range(8):
            if point & (1 << direction):
                edge = edge_from[partial, direction]
                a = arrows[edge]
                glyphs.update((a.source, a.target))
                directions[a.row] += 1
                partial ^= 1 << direction
                traces.append(edge)
        assert partial == point
        assert {g for g, count in glyphs.items() if count % 2} == ({0, index[point]} if point else set())
        assert {d for d, count in directions.items() if count % 2} == {
            d for d in range(8) if point & (1 << d)
        }
        paths[point] = traces
    differences = {a ^ b for a in range(16) for b in range(0, 256, 16)}
    assert differences == set(range(256))
    return {"core_glyphs": len(forms), "unused_glyphs": GLYPHS - len(forms), "graph_arrows": len(arrows),
            "independent_nonzero_differences": len(differences) - 1, "rank": rank,
            "eight_bit_naming": chart, "original_arrows": arrows, "origin_to_point_proofs": paths}


def geometry_qualification():
    rng = random.Random(2026120429610)
    counts = Counter()
    for _ in range(24):
        a, b, c = rng.sample("ABCDEFGHI", 3)
        pa, pb, pc = [rng.randrange(10, 100) for _ in range(3)]
        one = [(0, 0, ((a, pa), (b, pb))),
               (1, 0, ((b, pb), (c, pc))),
               (2, 0, ((a, pa + 1), (c, pc)))]
        two = one + [(0, 1, ((a, pa + 1), (b, pb + 1))),
                     (1, 1, ((b, pb + 1), (c, pc + 1))),
                     (2, 1, ((a, pa + 2), (c, pc + 1)))]
        positive = two_routes(one)
        assert positive is not None
        tags, masks, stats = positive
        assert sum(s["low_bits"] for s in stats) == 1
        counts["one_lap_replay_cells"] += literal_replay(one, tags, masks)
        assert two_routes(two) is None
        counts["one_and_two_lap_pairs"] += 1
    return dict(counts)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 301))
    wall, cpu = monotonic(), process_time()
    q = geometry_qualification()
    cube = cube_counterexample()
    passages = atlas_passages(ATLAS.read_text())
    layout = template(passages)
    branches = []
    for trim in (0, 4):
        for omitted in range(-1, len(passages)):
            edges = [e for e in layout if e[0] != omitted and trim <= e[1] < passages[e[0]].length - trim]
            report = {"trim_from_each_end": trim,
                      "omitted_row": None if omitted < 0 else passages[omitted].name}
            packing = two_routes(edges)
            report["witnessed"] = packing is not None
            if packing is not None:
                tags, masks, stats = packing
                # Check using separate interval-pair reconstruction, without the packing graph.
                direct = [(row, t, ((p.left, x), (p.right, y)))
                          for row, p in enumerate(passages) if row != omitted
                          for t, (x, y) in enumerate(zip(
                              range(p.left_start + trim, p.left_start + p.length - trim),
                              range(p.right_start + trim, p.right_start + p.length - trim),
                          ), trim)]
                report["checked_aligned_incidences"] = literal_replay(direct, tags, masks)
                report["tags"] = [(*key, tags[key]) for key in sorted(tags)]
                report["row_masks"] = masks
                report["parts"] = stats
            branches.append(report)
    store = {"qualification": q, "finite_width_counterexample": cube, "atlas_geometry_only": branches,
             "time": {"seconds": monotonic() - wall, "cpu_seconds": process_time() - cpu}}
    save("geometry_width.json", store)
    print(q, "witnessed", sum(b["witnessed"] for b in branches), store["time"])


if __name__ == "__main__":
    main()
