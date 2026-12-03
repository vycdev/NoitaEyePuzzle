"""Screen shared cyclic pools with at most one omitted draw in each suffix."""

import argparse
import hashlib
import json
import random
import sys
from itertools import combinations
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from work.W019 import screen as strict

CUTOFF = 24
TARGET = 31
CPU_CAP = 600
LABELS = strict.LABELS
OUTPUT = ROOT / "results/work/W043"
CONTROL_SEEDS = ((43001, 43101, 43201), (43002, 43102, 43202), (43003, 43103, 43203))


def equal_gaps(projection):
    return [
        (left, right, label)
        for (left, label), (right, next_label) in zip(projection, projection[1:])
        if label == next_label
    ]


def incompatibility_graph(bodies, labels, cutoff):
    suffixes = [body[cutoff:] for body in bodies]
    present = list(map(set, suffixes))
    adjacency = {label: set() for label in labels}
    witnesses = {}
    for pair in combinations(labels, 2):
        a, b = pair
        for body_index, suffix in enumerate(suffixes):
            if a not in present[body_index] or b not in present[body_index]:
                continue
            projection = [
                (index, label)
                for index, label in enumerate(suffix, cutoff)
                if label in pair
            ]
            gaps = equal_gaps(projection)
            if len(gaps) >= 2:
                adjacency[a].add(b)
                adjacency[b].add(a)
                witnesses[pair] = {
                    "body": body_index,
                    "gaps": gaps[:2],
                    "firsts": [cutoff + suffix.index(label) for label in pair],
                }
                break
    return adjacency, witnesses


def dsatur(adjacency):
    """Greedily color the most constrained vertex with its first free color."""
    colors = {}
    neighbor_colors = {label: set() for label in adjacency}
    while neighbor_colors:
        label = max(
            neighbor_colors,
            key=lambda v: (len(neighbor_colors[v]), len(adjacency[v]), -v),
        )
        used = neighbor_colors.pop(label)
        color = next(c for c in range(1, len(used) + 2) if c not in used)
        colors[label] = color
        for neighbor in adjacency[label] & neighbor_colors.keys():
            neighbor_colors[neighbor].add(color)
    return colors


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def source_hashes():
    paths = (Path(__file__), Path(strict.__file__), ROOT / "scripts/cyclic_pool_pair_bound.py")
    return {str(path.resolve().relative_to(ROOT)): sha256(path.read_bytes()) for path in paths}


def write_receipt(filename, receipt):
    with (OUTPUT / filename).open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")


def omission_plant(plant_seed, omission_seed):
    bodies, pools = strict.round_robin_plant(30, plant_seed)
    rng = random.Random(omission_seed)
    pool_for = {label: i for i, pool in enumerate(pools) for label in pool}
    next_label = {
        label: pool[(i + 1) % len(pool)]
        for pool in pools
        for i, label in enumerate(pool)
    }
    observed, omissions = [], []
    for body in bodies:
        appended_pool = next(i for i in range(len(pools)) if i != pool_for[body[-1]])
        last_draw = next(label for label in reversed(body[CUTOFF:]) if pool_for[label] == appended_pool)
        full = body + [next_label[last_draw]]
        positions = [[] for _ in pools]
        for i, label in enumerate(full[CUTOFF:], CUTOFF):
            positions[pool_for[label]].append(i)
        candidates = sorted(
            i for pool_positions in positions for i in pool_positions[1:-1]
            if full[i - 1] != full[i + 1]
        )
        omitted = rng.choice(candidates)
        visible = full[:omitted] + full[omitted + 1:]
        restored = visible[:omitted] + [full[omitted]] + visible[omitted:]
        assert restored == full and strict.no_doubles(visible)
        assert visible[:CUTOFF] == body[:CUTOFF] and len(visible) == len(body)

        # Replay every activation against the fixed pool order, including the omitted draw.
        for pool_index, pool_positions in enumerate(positions):
            draws = [restored[i] for i in pool_positions]
            pool = pools[pool_index]
            phase = pool.index(draws[0])
            assert draws == [pool[(phase + step) % len(pool)] for step in range(len(draws))]
        observed.append(visible)
        omissions.append({"offset": omitted, "label": full[omitted], "eligible_draws": len(candidates)})
    return observed, pools, omissions


def exact_edit_controls():
    minima = {}
    for length in range(16):
        for phase in (0, 1):
            for kept in range(min(length, 8) + 1):
                for positions in combinations(range(length), kept):
                    word = tuple((phase + i) % 2 for i in positions)
                    minima.setdefault(word, length - kept)
    assert len(minima) == 511
    cutoff_checks = 0
    for word, minimum in minima.items():
        assert len(equal_gaps(list(enumerate(word)))) == minimum
        for later in range(len(word)):
            suffix = word[later:]
            if len(set(suffix)) == 2 and minima[suffix] >= 2:
                for earlier in range(later + 1):
                    longer = word[earlier:]
                    assert len(set(longer)) == 2 and minima[longer] >= 2
                    cutoff_checks += 1
    return len(minima), cutoff_checks


def graph_controls():
    vertices = tuple(range(4))
    edges = list(combinations(vertices, 2))
    cases = 0
    for mask in range(1 << len(edges)):
        graph = {label: set() for label in vertices}
        for edge_index, (a, b) in enumerate(edges):
            if mask & (1 << edge_index):
                graph[a].add(b)
                graph[b].add(a)
        order = strict.degree_order(graph)
        for coloring in (dict(strict.color_order(graph, order, set(vertices))), dsatur(graph)):
            assert set(coloring) == set(vertices)
            assert all(coloring[a] != coloring[b] for a in graph for b in graph[a])
        for target in range(2, 5):
            exists = any(
                all(b in graph[a] for a, b in combinations(candidate, 2))
                for candidate in combinations(vertices, target)
            )
            status, found, _, _ = strict.exact_clique(graph, order, target, CPU_CAP)
            assert status == ("found" if exists else "exhausted")
            if exists:
                assert len(set(found)) == target
                assert all(b in graph[a] for a, b in combinations(found, 2))
            cases += 1
    assert strict.exact_clique(graph, order, 3, 0)[0] == "capped"
    return cases


def controls():
    start = perf_counter()
    prefix = [2] * CUTOFF
    pair = (0, 1)
    two = [0, 2, 0, 2, 0, 2, 1]
    one = two[1:]
    expected = {"body": 0, "gaps": [(24, 26, 0), (26, 28, 0)], "firsts": [24, 30]}
    _, hand = incompatibility_graph([prefix + two], pair, CUTOFF)
    assert hand == {pair: expected}
    for negative in ([one], [two[:-1], [1]], [one, one]):
        assert not incompatibility_graph([prefix + row for row in negative], pair, CUTOFF)[1]
    restored_one = one[:3] + [1] + one[3:]
    assert [label for label in restored_one if label in pair] == [0, 1, 0, 1]
    _, strict_one = strict.incompatibility_graph([prefix + one], pair, CUTOFF)
    assert strict_one[pair] == {"body": 0, "left": 25, "right": 27, "repeated": 0, "other": 29}
    exact_words, cutoff_checks = exact_edit_controls()
    search_checks = graph_controls()

    plants = []
    for plant_seed, omission_seed, shuffle_seed in CONTROL_SEEDS:
        observed, pools, omissions = omission_plant(plant_seed, omission_seed)
        assert {label for body in observed for label in body[CUTOFF:]} == set(LABELS)
        adjacency, witnesses = incompatibility_graph(observed, LABELS, CUTOFF)
        _, strict_witnesses = strict.incompatibility_graph(observed, LABELS, CUTOFF)
        same_pool_pairs = {pair for pool in pools for pair in combinations(sorted(pool), 2)}
        strict_false_edges = same_pool_pairs & strict_witnesses.keys()
        assert same_pool_pairs.isdisjoint(witnesses)
        greedy_size = len(strict.greedy_clique(adjacency, strict.degree_order(adjacency)))
        assert greedy_size <= 30

        shuffled, attempts = strict.no_double_shuffle(observed, shuffle_seed)
        assert len(shuffled) == len(observed)
        assert all(
            original[:CUTOFF] == other[:CUTOFF]
            and sorted(original[CUTOFF:]) == sorted(other[CUTOFF:])
            and strict.no_doubles(other)
            for original, other in zip(observed, shuffled)
        )
        shuffled_graph, shuffled_witnesses = incompatibility_graph(shuffled, LABELS, CUTOFF)
        plants.append({
            "seeds": {"plant": plant_seed, "omission": omission_seed, "shuffle": shuffle_seed},
            "omissions": omissions,
            "true_within_pool_pairs": len(same_pool_pairs),
            "strict_false_edges": sorted(strict_false_edges),
            "relaxed_false_edges": 0,
            "plant_edges": len(witnesses),
            "plant_greedy_clique": greedy_size,
            "shuffle_edges": len(shuffled_witnesses),
            "shuffle_greedy_clique": len(strict.greedy_clique(shuffled_graph, strict.degree_order(shuffled_graph))),
            "shuffle_draws": attempts,
        })
    assert any(plant["strict_false_edges"] for plant in plants)
    write_receipt("controls.json", {
        "status": "pass",
        "source_sha256": source_hashes(),
        "two_fault_hand_witness": expected,
        "three_negative_hand_controls": "pass",
        "strict_one_fault_hand_witness": strict_one[pair],
        "exact_binary_words": exact_words,
        "tiny_cutoff_checks": cutoff_checks,
        "exhaustive_small_graph_targets": search_checks,
        "zero_budget_search": "pass",
        "plants_and_shuffles": plants,
        "wall_seconds": perf_counter() - start,
    })
    print(f"Controls passed: {len(plants)} plants and shuffles, {exact_words} exact words, {search_checks} graph checks")


def eye():
    start = perf_counter()
    controls_raw = (OUTPUT / "controls.json").read_bytes()
    control_receipt = json.loads(controls_raw)
    assert control_receipt["status"] == "pass" and control_receipt["source_sha256"] == source_hashes()
    bodies, input_sha = strict.load_csv()
    adjacency, witnesses = incompatibility_graph(bodies, LABELS, CUTOFF)
    order = strict.degree_order(adjacency)
    greedy = strict.greedy_clique(adjacency, order)
    search = {"status": "unneeded", "nodes": 0, "cpu_seconds": 0.0, "cpu_cap_seconds": CPU_CAP}
    coloring = None
    color_counts = {}
    clique = greedy
    if len(clique) < TARGET:
        for method, candidate in (
            ("W019 greedy", dict(strict.color_order(adjacency, order, set(order)))),
            ("DSATUR", dsatur(adjacency)),
        ):
            color_counts[method] = len(set(candidate.values()))
            if color_counts[method] <= 30:
                coloring = candidate
                break
        if coloring is None:
            status, found, nodes, cpu_seconds = strict.exact_clique(adjacency, order, TARGET, CPU_CAP)
            search.update(status=status, nodes=nodes, cpu_seconds=cpu_seconds)
            if found is not None:
                clique = found

    write_receipt("eye.json", {
        "input": str(strict.INPUT.relative_to(ROOT)),
        "input_sha256": input_sha,
        "controls_sha256": sha256(controls_raw),
        "body_names": strict.NAMES,
        "body_lengths": list(map(len, bodies)),
        "body_sha256": [sha256(bytes(body)) for body in bodies],
        "cutoff": CUTOFF,
        "suffix_lengths": [len(body) - CUTOFF for body in bodies],
        "labels": LABELS,
        "pairs": len(LABELS) * (len(LABELS) - 1) // 2,
        "edge_pairs": list(witnesses),
        "greedy_starts": len(order),
        "greedy_clique": greedy,
        "color_counts": color_counts,
        "coloring": coloring,
        "exact_search": search,
        "clique": clique,
        "clique_witnesses": [{"pair": pair, **witnesses[pair]} for pair in combinations(clique, 2)],
        "wall_seconds": perf_counter() - start,
    })
    print(f"Eye graph: {len(witnesses)} edges, clique size {len(clique)}, exact search {search['status']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    {"controls": controls, "eye": eye}[parser.parse_args().stage]()
