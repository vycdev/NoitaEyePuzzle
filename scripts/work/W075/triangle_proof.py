"""Check the eight-chart obstruction with a second graph enumeration."""

import argparse
import json
import subprocess
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
from time import process_time

from run import save
from triangles import GENERATED, RESULTS, native as incidence_native


def native(vertices, edges, max_triangles, capacities):
    binary = GENERATED / "triangle_replay"
    args = f"{vertices} {edges} {max_triangles} 60\n" + " ".join(map(str, capacities)) + "\n"
    output = subprocess.run([binary], input=args, text=True, capture_output=True, check=True, timeout=100)
    nodes, excluded, survived, capped, cpu = output.stdout.split()
    result = {"vertices": vertices, "edges": edges, "max_triangles": max_triangles, "nodes": int(nodes),
              "excluded": int(excluded), "survived": int(survived), "capped": bool(int(capped)), "cpu_s": float(cpu)}
    if not result["capped"]:
        assert result["excluded"] + result["survived"] == comb(comb(vertices, 2), edges)
    return result


def packing(triples):
    labels = [tuple(combinations(triple, 2)) for triple in triples]
    best = None
    counts = {}
    for count in range(len(triples) + 1):
        count_valid = 0
        for subset in combinations(range(len(triples)), count):
            pairs = {pair for index in subset for pair in labels[index]}
            if len(pairs) == 3 * count:
                best = subset
                count_valid += 1
        counts[count] = count_valid
    return [triples[i] for i in best], counts


def profiles():
    start = process_time()
    catalog = json.loads((RESULTS / "triangles.json").read_text())
    proof = json.loads((RESULTS / "triangle_replay.json").read_text())
    capacity = catalog["capacities_by_map"]
    maximum = len(proof["largest_packing"])
    row, survivors = incidence_native(8, 18, maximum, [6] * 18)
    replayed = native(8, 18, maximum, [6] * 18)
    assert not row["capped"] and not replayed["capped"] and row["passed"] == replayed["survived"]
    slots = list(combinations(range(8), 2))
    distribution = Counter()
    for mask in survivors:
        adjacency = [set() for _ in range(8)]
        active = [edge for i, edge in enumerate(slots) if mask & (1 << i)]
        for a, b in active:
            adjacency[a].add(b)
            adjacency[b].add(a)
        incidences = tuple(sorted(len(adjacency[a] & adjacency[b]) for a, b in active))
        assert sum(incidences) <= 3 * maximum
        distribution[incidences] += 1
    result = []
    for incidence, count in sorted(distribution.items()):
        discrepancies = [(t, sum(x >= t for x in incidence), sum(x >= t for x in capacity)) for t in range(1, 7)]
        violated = [{"at_least_triangles": threshold, "required_edges": needed, "eligible_maps": available}
                    for threshold, needed, available in discrepancies if needed > available]
        assert violated
        result.append({"incidence_counts": dict(sorted(Counter(incidence).items())),
                       "labeled_graphs": count, "capacity_conflicts": violated})
    save("eight_chart_profiles.json", {"input_sha256": catalog["input_sha256"], "profiles": result,
                                       "direct": row, "recursive": replayed, "python_cpu_s": process_time() - start})
    print(row["passed"], "labeled graphs", len(result), "profiles")
    for profile in result:
        print(profile)


def bipartite_shape():
    start = process_time()
    checked = json.loads((RESULTS / "eight_chart_profiles.json").read_text())
    graphs = set()
    distribution = Counter()
    for left_three in combinations(range(1, 8), 3):
        left = (0,) + left_three
        right = tuple(i for i in range(8) if i not in left)
        cross = {tuple(sorted((a, b))) for a in left for b in right}
        inside = list(combinations(left, 2)) + list(combinations(right, 2))
        for additions in combinations(inside, 2):
            graph = frozenset(cross | set(additions))
            assert len(graph) == 18 and graph not in graphs
            graphs.add(graph)
            triangles = [triple for triple in combinations(range(8), 3)
                         if all(edge in graph for edge in combinations(triple, 2))]
            assert len(triangles) == 8
            distribution[tuple(sorted(Counter(sum(set(edge) <= set(triple) for triple in triangles)
                                               for edge in graph).items()))] += 1
    expected = {tuple((int(i), n) for i, n in profile["incidence_counts"].items()): profile["labeled_graphs"]
                for profile in checked["profiles"]}
    assert dict(distribution) == expected
    assert len(graphs) == checked["direct"]["passed"] == checked["recursive"]["survived"]
    result = {"input_sha256": checked["input_sha256"], "balanced_bipartitions": comb(7, 3),
              "two_internal_edges_per_partition": comb(12, 2), "distinct_graphs": len(graphs),
              "triangles_per_graph": 8, "python_cpu_s": process_time() - start}
    save("eight_chart_shape.json", result)
    print(len(graphs), "distinct K4,4 plus two-edge graphs account for every eight-chart profile graph")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--profiles", action="store_true")
    options.add_argument("--shape", action="store_true")
    args = parser.parse_args()
    if args.profiles:
        profiles()
        return
    if args.shape:
        bipartite_shape()
        return
    start = process_time()
    controls = json.loads((RESULTS / "triangle_graph_controls.json").read_text())
    checked = []
    for row in controls["rows"]:
        vertices, edges = row["vertices"], row["edges"]
        capacities = [i % max(1, vertices - 2) for i in range(edges)]
        result = native(vertices, edges, edges // 3, capacities)
        assert not result["capped"] and result["survived"] == row["passed"]
        checked.append(result)

    catalog = json.loads((RESULTS / "triangles.json").read_text())
    triples = [row["maps"] for row in catalog["triples"]]
    best, counts = packing(triples)
    capacities = catalog["capacities_by_map"]
    result = native(8, len(capacities), len(best), capacities)
    receipt = {"input_sha256": catalog["input_sha256"], "largest_packing": best, "packings_by_size": counts,
               "controls": checked, "eight_charts": result, "python_cpu_s": process_time() - start}
    save("triangle_replay.json", receipt)
    print(f"Checked {sum(row['excluded'] + row['survived'] for row in checked)} small graphs. "
          f"Largest packing of map triangles: {len(best)}; eight-chart replay {result}")


if __name__ == "__main__":
    main()
