"""Enumerate and test the five simple seven-chart graph templates."""

import argparse
import json
import random
import subprocess
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path
from time import process_time

from run import DOMAIN_SIZES, load_eye, save
from verify import inverse, replay


GENERATED = Path("generated/work_W075")
BINARY = GENERATED / "fixed_graph"


def graph_representatives(vertices, edges):
    all_pairs = tuple(combinations(range(vertices), 2))
    remaining = set(combinations(all_pairs, edges))
    relabelings = list(permutations(range(vertices)))
    while remaining:
        candidate = min(remaining)
        equivalent = {tuple(sorted(tuple(sorted((perm[x], perm[y]))) for x, y in candidate))
                      for perm in relabelings}
        assert equivalent <= remaining
        remaining -= equivalent
        yield candidate, len(equivalent)


def check_deletion_classes(representatives):
    def degrees(edges):
        degree = [0] * 7
        for x, y in edges:
            degree[x] += 1
            degree[y] += 1
        return tuple(sorted(degree, reverse=True))

    by_degrees = Counter(map(degrees, combinations(tuple(combinations(range(7), 2)), 3)))
    assert len(by_degrees) == len(representatives) == 5
    assert all(by_degrees[degrees(deleted)] == orbit for deleted, orbit in representatives)
    assert sum(by_degrees.values()) == 1330
    return by_degrees


def native(size, charts, slots, maps, budget):
    assert len(slots) == len(maps)
    lines = [f"{size} {charts} {len(maps)} {budget}"]
    lines += [f"{x} {y}" for x, y in slots]
    for arrows in maps:
        lines += [str(len(arrows))] + [f"{x} {y}" for x, y in arrows]
    completed = subprocess.run([BINARY], input="\n".join(lines) + "\n", text=True,
                               capture_output=True, check=True, timeout=budget + 60)
    result = json.loads(completed.stdout)
    if result["status"] == "SAT":
        result["replayed_arrows"] = replay(size, maps, result["witness"])
        assert sorted(tuple(sorted(pair)) for pair in result["witness"]["pairs"]) == list(slots)
    return result


def toy_oracle(slots, maps):
    """Exhaustive direct charts followed by exhaustive map-to-slot assignments."""
    perms = list(permutations(range(4)))
    wanted = [(dict(arrows), {y: x for x, y in arrows}) for arrows in maps]
    orders = list(permutations(range(len(maps))))
    for rest in product(perms, repeat=3):
        charts = (perms[0],) + rest
        inverses = [inverse(chart) for chart in charts]
        transitions = [[inverses[j][charts[i][x]] for x in range(4)] for i, j in slots]
        for order in orders:
            if all(any(all(transition[x] == y for x, y in restriction.items())
                       for restriction in wanted[index])
                   for index, transition in zip(order, transitions)):
                return "SAT"
    return "UNSAT"


def planted_maps(slots, sizes, charts, rng, shared_colors=False):
    labels = len(charts[0])
    inverses = [inverse(chart) for chart in charts]
    pairs = list(slots)
    rng.shuffle(pairs)
    pairs = [(j, i) if rng.getrandbits(1) else (i, j) for i, j in pairs]
    colors = rng.sample(range(labels), labels)
    maps = []
    for (i, j), size in zip(pairs, sizes):
        selected = colors[:size] if shared_colors else rng.sample(range(labels), size)
        maps.append(tuple(sorted((inverses[i][c], inverses[j][c]) for c in selected)))
    return maps, {"pairs": pairs, "charts": charts}


def run_controls(first_template):
    rng = random.Random(75085)
    counts = Counter()
    native_cpu = 0.0
    graph_count = 0
    for count in range(4):
        for slots, _ in graph_representatives(4, count):
            graph_count += 1
            for trial in range(12):
                charts = [list(range(4))] + [rng.sample(range(4), 4) for _ in range(3)]
                if trial < 6:
                    maps, witness = planted_maps(slots, [rng.randrange(2, 5) for _ in slots], charts, rng)
                    replay(4, maps, witness)
                else:
                    maps = [tuple(enumerate(rng.sample(range(4), 4))) for _ in slots]
                expected = toy_oracle(slots, maps)
                result = native(4, 4, slots, maps, 2)
                assert result["status"] == expected, (slots, maps, result, expected)
                counts[expected] += 1
                native_cpu += result["cpu_s"]
    full_rng = random.Random(75085)
    full_charts = [list(range(83))] + [full_rng.sample(range(83), 83) for _ in range(6)]
    maps, planted = planted_maps(first_template, DOMAIN_SIZES, full_charts, full_rng, shared_colors=True)
    arrows = replay(83, maps, planted)
    found = native(83, 7, first_template, maps, 30)
    assert found["status"] == "SAT" and found["replayed_arrows"] == arrows
    return {"seed": 75085, "small_graphs": graph_count, "small_rows": dict(counts), "full": found,
            "native_cpu_s": native_cpu + found["cpu_s"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    start = process_time()
    deleted = list(graph_representatives(7, 3))
    orbit_sizes = check_deletion_classes(deleted)
    complete = set(combinations(range(7), 2))
    templates = [tuple(sorted(complete - set(missing))) for missing, _ in deleted]
    if args.stage == "controls":
        results = run_controls(templates[0])
        results["python_cpu_s"] = process_time() - start
        save("seven_controls.json", results)
        print(results["small_graphs"], results["small_rows"], results["full"]["status"],
              f"CPU {results['native_cpu_s'] + results['python_cpu_s']:.3f}s", flush=True)
        return

    controls = json.loads(Path("results/work/W075/seven_controls.json").read_text())
    assert controls["full"]["status"] == "SAT" and controls["small_rows"]["UNSAT"] > 0
    maps, hashes = load_eye()
    results = []
    for ((missing, orbit), slots) in zip(deleted, templates):
        result = native(83, 7, slots, maps, 120)
        row = {"deleted_edges": missing, "labeled_graphs_in_orbit": orbit, **result}
        results.append(row)
        receipt = {"input_sha256": hashes, "degree_classes": len(orbit_sizes), "total_labeled_graphs": 1330,
                   "rows": results, "python_cpu_s": process_time() - start}
        save("seven_eye.json", receipt)
        print(missing, f"orbit={orbit}", result["status"], f"nodes={result['nodes']}",
              f"fixed={result['max_fixed']}", f"leaves={result['color_leaves']}",
              f"CPU={result['cpu_s']:.3f}s", flush=True)
        if result["status"] == "SAT":
            break


if __name__ == "__main__":
    main()
