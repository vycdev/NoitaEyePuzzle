"""Independent triangle certificates and simple graph capacity enumeration."""

import argparse
import json
import subprocess
from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb
from pathlib import Path
from time import process_time

from reverse_pairs import independent_matching, largest_matching
from run import load_eye, save
from verify import replay


RESULTS = Path("results/work/W075")
GENERATED = Path("generated/work_W075")
TRIANGLE = ((0, 1), (1, 2), (0, 2))


def equality_components(length, arrows_by_slot):
    adjacency = [[] for _ in range(3 * length)]
    for (i, j), arrows in zip(TRIANGLE, arrows_by_slot):
        for x, y in arrows:
            a, b = i * length + x, j * length + y
            adjacency[a].append(b)
            adjacency[b].append(a)
    seen = set()
    groups = []
    for vertex in range(len(adjacency)):
        if vertex in seen:
            continue
        stack = [vertex]
        seen.add(vertex)
        group = {}
        while stack:
            at = stack.pop()
            chart, label = divmod(at, length)
            if chart in group:
                return None
            group[chart] = label
            for other in adjacency[at]:
                if other not in seen:
                    seen.add(other)
                    stack.append(other)
        groups.append(group)
    return groups


def complete(length, groups):
    if sum(len(group) > 1 for group in groups) > length:
        return None
    colors = [set(range(length)) for _ in range(3)]
    charts = [[-1] * length for _ in range(3)]
    free = []
    for group in groups:
        if 0 not in group:
            free.append(group)
            continue
        color = group[0]
        for chart, label in group.items():
            colors[chart].remove(color)
            charts[chart][label] = color
    for group in sorted(free, key=len, reverse=True):
        color = min(set.intersection(*(colors[chart] for chart in group)))
        for chart, label in group.items():
            colors[chart].remove(color)
            charts[chart][label] = color
    return charts


def catalog(length, maps):
    inverse = [tuple((y, x) for x, y in arrows) for arrows in maps]
    triples = defaultdict(list)
    collision_free = 0
    for indices in combinations(range(len(maps)), 3):
        for signs in product(range(2), repeat=3):
            directed = [(inverse if flipped else maps)[i] for i, flipped in zip(indices, signs)]
            groups = equality_components(length, directed)
            if groups is None:
                continue
            collision_free += 1
            charts = complete(length, groups)
            if charts is None:
                continue
            assert replay(length, directed, {"pairs": TRIANGLE, "charts": charts}) == sum(map(len, directed))
            triples[indices].append(signs)
    capacity, examples = [], []
    for index in range(len(maps)):
        pairs = [tuple(i for i in triple if i != index) for triple in triples if index in triple]
        witness = largest_matching(len(maps), pairs)
        assert independent_matching(pairs) == len(witness)
        capacity.append(len(witness))
        examples.append(witness)
    return triples, capacity, examples, collision_free


def native(vertices, edge_count, max_triangles, capacities):
    binary = GENERATED / "triangle_graphs"
    settings = f"{vertices} {edge_count} {max_triangles} 60\n" + " ".join(map(str, capacities)) + "\n"
    result = subprocess.run([binary], input=settings, text=True, capture_output=True, check=True, timeout=100)
    data = result.stdout.splitlines()
    tag, total, triangle_fail, capacity_fail, passed, minimum, capped, cpu = data[-1].split()
    assert tag == "total"
    if not int(capped):
        assert int(total) == comb(comb(vertices, 2), edge_count)
    assert int(total) == int(triangle_fail) + int(capacity_fail) + int(passed)
    survivors = [int(line.split()[1]) for line in data[:-1]]
    assert len(survivors) == int(passed) == len(set(survivors))
    return {"total": int(total), "triangle_count_failed": int(triangle_fail),
            "map_capacity_failed": int(capacity_fail), "passed": int(passed),
            "minimum_triangles": int(minimum), "capped": bool(int(capped)),
            "cpu_s": float(cpu)}, survivors


def python_check(vertices, edge_count, max_triangles, capacities, native_result, survivors, exhaustive):
    slots = list(combinations(range(vertices), 2))
    indices = {edge: i for i, edge in enumerate(slots)}
    triangle_masks = [sum(1 << indices[edge] for edge in combinations(triple, 2))
                      for triple in combinations(range(vertices), 3)]
    caps = sorted(capacities)
    counts = Counter()
    minimum = max_triangles + 100
    if exhaustive:
        tests = (sum(1 << index for index in choice)
                 for choice in combinations(range(len(slots)), edge_count))
    else:
        tests = iter(survivors)
    passed = set()
    for mask in tests:
        triangles = [triangle for triangle in triangle_masks if mask & triangle == triangle]
        minimum = min(minimum, len(triangles))
        if len(triangles) > max_triangles:
            counts["triangle_count_failed"] += 1
            continue
        counts_by_edge = [sum(bool(triangle & (1 << i)) for triangle in triangles)
                          for i in range(len(slots)) if mask & (1 << i)]
        assert len(counts_by_edge) == edge_count
        if any(need > have for need, have in zip(sorted(counts_by_edge), caps)):
            counts["map_capacity_failed"] += 1
        else:
            passed.add(mask)
    assert passed == set(survivors)
    if exhaustive:
        assert all(counts[reason] == native_result[reason]
                   for reason in ("triangle_count_failed", "map_capacity_failed"))
        assert minimum == native_result["minimum_triangles"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    start = process_time()
    results = []
    if args.stage == "controls":
        for vertices in (4, 6):
            for edges in range(comb(vertices, 2) + 1):
                capacities = [i % max(1, vertices - 2) for i in range(edges)]
                row, survivors = native(vertices, edges, edges // 3, capacities)
                python_check(vertices, edges, edges // 3, capacities, row, survivors, True)
                results.append({"vertices": vertices, "edges": edges, **row})
        save("triangle_graph_controls.json", {"rows": results, "python_cpu_s": process_time() - start})
        print("Exhaustively checked", sum(row["total"] for row in results), "small graphs")
        return

    checked = json.loads((RESULTS / "triangle_graph_controls.json").read_text())
    assert not any(row["capped"] for row in checked["rows"])
    maps, hashes = load_eye()
    triples, capacities, matchings, collision_free = catalog(83, maps)
    earlier = json.loads((RESULTS / "seven_eye.json").read_text())
    assert all(collision_free * 6 == row["triangle_tuples"] for row in earlier["rows"])
    print("Triples", len(triples), "collision-free orientations", collision_free, "capacities", capacities, flush=True)
    for vertices in (7, 8):
        row, survivors = native(vertices, len(maps), len(triples), capacities)
        python_check(vertices, len(maps), len(triples), capacities, row, survivors, vertices == 7)
        if survivors:
            (GENERATED / f"triangle_survivors_{vertices}.txt").write_text("\n".join(map(str, survivors)) + "\n")
        results.append({"vertices": vertices, **row})
        print(vertices, row, flush=True)
    save("triangles.json", {"input_sha256": hashes, "collision_free_orientation_representatives": collision_free,
                            "triples": [{"maps": key, "flipped": value} for key, value in triples.items()],
                            "capacities_by_map": capacities, "capacity_matching_witnesses": matchings,
                            "graphs": results, "python_cpu_s": process_time() - start})


if __name__ == "__main__":
    main()
