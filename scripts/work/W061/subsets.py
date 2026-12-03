"""Certify the one-omission exclusion on retained sets of Eye bodies."""

import json
from itertools import combinations
from time import perf_counter, process_time

import screen

CPU_CAP = 60
PER_EXACT_TARGET = 0.1


def graph_for(tables, retained, labels):
    return screen.strict_graph([tables[body] for body in retained], labels)


def classify(graph, target, deadline):
    order = screen.strict.degree_order(graph)
    clique = screen.strict.greedy_clique(graph, order)
    if len(clique) >= target:
        return {"status": "clique", "clique": clique}
    coloring = screen.relaxed.dsatur(graph)
    if max(coloring.values()) < target:
        return {"status": "coloring", "colors": [coloring[v] for v in sorted(graph)]}
    cap = min(PER_EXACT_TARGET, deadline - process_time())
    if cap <= 0:
        return {"status": "capped", "greedy_size": len(clique)}
    status, found, nodes, cpu = screen.strict.exact_clique(graph, order, target, cap)
    if status == "found":
        return {"status": "clique", "clique": found, "exact_cpu_seconds": cpu, "exact_nodes": nodes}
    return {"status": status, "greedy_size": len(clique), "exact_cpu_seconds": cpu, "exact_nodes": nodes}


def controls():
    started = perf_counter()
    labels = (0, 1, 2)
    bodies = [(0, 0, 1, 1, 2), (0, 1, 2, 0, 1, 2), (0, 0)]
    tables = [screen.BodyRules(body, labels, 0) for body in bodies]
    deadline = process_time() + 15
    strongest = classify(graph_for(tables, (0,), labels), 3, deadline)
    assert strongest == {"status": "clique", "clique": [0, 1, 2]}
    outside = classify(graph_for(tables, (1, 2), labels), 3, deadline)
    assert outside == {"status": "coloring", "colors": [1, 1, 1]}
    assert classify(graph_for(tables, (0, 1, 2), labels), 3, deadline) == strongest

    plants = []
    for index in range(1, 4):
        stems = 61_500 + index, 61_600 + index
        bodies, pools, omissions = screen.relaxed.omission_plant(*stems)
        tables = [screen.BodyRules(body, screen.LABELS, screen.CUTOFF) for body in bodies]
        same_pool_pairs = screen.partition_pairs(pools)
        verified = 0
        for table, omission in zip(tables, omissions):
            for pair in same_pool_pairs:
                faulty = table.faults.get(pair, ())
                if faulty:
                    assert len(faulty) == 1
                    assert omission["label"] in pair
                    left, right, needed = faulty[0]
                    assert needed == omission["label"] and left < omission["offset"] <= right
                    verified += 1
        plants.append({
            "seeds": stems, "strict_same_pool_faults_verified": verified,
            "body_subsets_covered_by_restriction": (1 << len(bodies)) - 1,
        })
    screen.write_receipt("subset_controls.json", {
        "hand_triangle": strongest, "clean_and_absent_partner": outside,
        "plants": plants, "wall_seconds": perf_counter() - started,
    })
    print(f"Verified the hand control and {len(plants)} planted subset packets")


def target():
    wall_start, cpu_start = perf_counter(), process_time()
    eye = json.loads((screen.OUTPUT / "eye.json").read_text())
    bodies, digest = screen.strict.load_csv()
    assert digest == eye["csv_sha256"]
    tables = [screen.BodyRules(body, screen.LABELS, screen.CUTOFF) for body in bodies]
    deadline = cpu_start + CPU_CAP
    outcomes = []
    for size in range(1, len(bodies) + 1):
        for retained in combinations(range(len(bodies)), size):
            target_size = 31 + size
            if process_time() >= deadline:
                result = {"status": "unprocessed"}
            else:
                graph = graph_for(tables, retained, screen.LABELS)
                result = classify(graph, target_size, deadline)
            outcomes.append({"retained": retained, "target_size": target_size, **result})
    screen.write_receipt("subsets.json", {
        "outcomes": outcomes, "cutoff": screen.CUTOFF, "body_names": eye["body_names"],
        "cpu_cap": CPU_CAP, "exact_seconds_per_subset": PER_EXACT_TARGET,
        "wall_seconds": perf_counter() - wall_start, "cpu_seconds": process_time() - cpu_start,
    })
    print(f"Screened {len(outcomes)} retained-body subsets")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("controls", "eye"))
    args = parser.parse_args()
    (controls if args.phase == "controls" else target)()
