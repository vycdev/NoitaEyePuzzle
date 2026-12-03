"""Screen all nine-chart graph shapes containing the compatible four-clique."""

import json
import random
from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations
from time import process_time

from run import DOMAIN_SIZES, load_eye, save
from seven import planted_maps
from triangles import RESULTS, catalog
from verify import replay


CORE = tuple(combinations(range(4), 2))
OUTSIDE = tuple(combinations(range(4, 9), 2))
NINE_TRIANGLES = tuple(tuple(combinations(triple, 2)) for triple in combinations(range(9), 3))


def graph_triangles(edges):
    return tuple(triangle for triangle in NINE_TRIANGLES if all(edge in edges for edge in triangle))


def graph_shapes(core, allowed):
    fixed_maps = set(core.values())
    neighborhoods = [group for count in range(5) for group in combinations(range(4), count)
                     if all(any(core[pair] in trio and not (set(trio) - {core[pair]}) & fixed_maps
                                for trio in allowed) for pair in combinations(group, 2))]
    for outside_sets in combinations_with_replacement(neighborhoods, 5):
        cross = {(a, b) for b, adjacent in enumerate(outside_sets, 4) for a in adjacent}
        internal_count = 12 - len(cross)
        if not 0 <= internal_count <= len(OUTSIDE):
            continue
        partial = set(CORE) | cross
        for internal in combinations(OUTSIDE, internal_count):
            yield partial | set(internal)


def exact_triangles(triangles, core, allowed):
    options = sorted({order for triple in allowed for order in permutations(triple)})

    def search(mapping, used, pending):
        if not pending:
            return mapping
        best = None
        selected = None
        for index, triangle in enumerate(pending):
            fits = []
            for choice in options:
                if all(mapping[edge] == value if edge in mapping else value not in used
                       for edge, value in zip(triangle, choice)):
                    fits.append(choice)
            if not fits:
                return None
            if best is None or len(fits) < len(best):
                best, selected = fits, index
        triangle = pending[selected]
        rest = pending[:selected] + pending[selected + 1:]
        for choice in best:
            answer = search({**mapping, **dict(zip(triangle, choice))}, used | set(choice), rest)
            if answer is not None:
                return answer
        return None

    return search(core, set(core.values()), triangles)


def synthetic():
    rng = random.Random(75095)
    graph = set(CORE) | {(0, 4), (1, 4), (2, 5), (3, 6), (2, 7), (3, 8)}
    graph |= {(a, b) for a in (4, 5) for b in (6, 7, 8)}
    charts = [list(range(83))] + [rng.sample(range(83), 83) for _ in range(8)]
    maps, planted = planted_maps(sorted(graph), DOMAIN_SIZES, charts, rng)
    replay(83, maps, planted)
    return graph, maps, planted


def planted_control():
    graph, maps, planted = synthetic()
    embed = {tuple(sorted(pair)): i for i, pair in enumerate(planted["pairs"])}
    core = {slot: embed[slot] for slot in CORE}
    allowed, _, _, _ = catalog(83, maps)
    tris = graph_triangles(graph)
    assert all(tuple(sorted(embed[slot] for slot in triangle)) in allowed for triangle in tris)
    assert exact_triangles(tris, core, allowed) is not None
    ordering = sorted(range(4, 9), key=lambda x: (len([a for a in range(4) if (a, x) in graph]),
                                                    [a for a in range(4) if (a, x) in graph]))
    renamed = {i: i for i in range(4)} | {v: i for i, v in enumerate(ordering, 4)}
    graph = {tuple(sorted((renamed[a], renamed[b]))) for a, b in graph}
    assert graph in graph_shapes(core, allowed)
    return len(tris)


def main():
    start = process_time()
    control = planted_control()
    _, hashes = load_eye()
    rows = json.loads((RESULTS / "four_chart_cliques.json").read_text())["rows"]
    assert len(rows) == 1 and rows[0]["status"] == "SAT"
    clique = rows[0]
    core = {tuple(sorted(pair)): i for i, pair in zip(clique["maps"], clique["witness"]["pairs"])}
    table = json.loads((RESULTS / "triangles.json").read_text())
    allowed = {tuple(row["maps"]) for row in table["triples"]}
    core_triangles = graph_triangles(set(CORE))
    direct = {order for order in permutations(clique["maps"])
              if all(tuple(sorted(order[CORE.index(slot)] for slot in triangle)) in allowed
                     for triangle in core_triangles)}
    renamings = set()
    for labels in permutations(range(4)):
        renamed = {tuple(sorted((labels[a], labels[b]))): map_id for (a, b), map_id in core.items()}
        renamings.add(tuple(renamed[slot] for slot in CORE))
    assert direct == renamings

    caps = sorted(table["capacities_by_map"])
    packing_limit = len(json.loads((RESULTS / "triangle_replay.json").read_text())["largest_packing"])
    counts = Counter()
    survived = Counter()
    samples = []
    eye_start = process_time()
    capped = False
    for graph in graph_shapes(core, allowed):
        if process_time() - eye_start >= 60:
            capped = True
            break
        counts["topologies"] += 1
        tris = graph_triangles(graph)
        if len(tris) > packing_limit:
            counts["triangle_count_fail"] += 1
            continue
        incidence = Counter(edge for triangle in tris for edge in triangle)
        if any(degree > supply for degree, supply in zip(sorted(incidence[edge] for edge in graph), caps)):
            counts["capacity_fail"] += 1
            continue
        outside_triangles = tuple(triangle for triangle in tris if any(edge not in core for edge in triangle))
        result = exact_triangles(outside_triangles, core, allowed)
        if result is None:
            counts["triangle_assignment_fail"] += 1
            continue
        assert len(set(result.values())) == len(result)
        assert all(tuple(sorted(result[edge] for edge in triangle)) in allowed for triangle in tris)
        counts["survived"] += 1
        survived[len(tris)] += 1
        if len(samples) < 12:
            samples.append({"edges": sorted(graph), "edge_maps": [(*edge, i) for edge, i in sorted(result.items())]})
    save("clique_extension.json", {"input_sha256": hashes, "control_triangles": control,
                                   "clique_slot_assignments": len(direct), "counts": dict(counts),
                                   "survivors_by_triangles": dict(survived), "samples": samples,
                                   "capped": capped, "eye_cpu_s": process_time() - eye_start,
                                   "python_cpu_s": process_time() - start})
    print("Triangle-only clique extensions", dict(counts), "survivors", dict(survived), "capped", capped)


if __name__ == "__main__":
    main()
