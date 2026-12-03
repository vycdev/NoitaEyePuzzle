"""W019's cutoff-24 cyclic-pool incompatibility graph and clique search."""

import argparse
import csv
import hashlib
import io
import json
import random
import sys
from itertools import combinations
from pathlib import Path
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from cyclic_pool_pair_bound import pair_witness

NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LABELS = tuple(range(83))
CUTOFF = 24
TARGET = 31
CPU_CAP = 1200
INPUT = ROOT / "data/derived/trigrams.csv"
OUTPUT = ROOT / "results/work/W019"
CONTROL_SEEDS = ((27, 19027, 19127), (29, 19029, 19129), (30, 19030, 19130))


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
            hit = pair_witness([suffix], a, b)
            if hit is None:
                continue
            adjacency[a].add(b)
            adjacency[b].add(a)
            witnesses[pair] = {
                "body": body_index,
                "left": cutoff + hit["left"],
                "right": cutoff + hit["right"],
                "repeated": hit["repeated"],
                "other": cutoff + suffix.index(hit["absent"]),
            }
            break
    return adjacency, witnesses


def degree_order(adjacency):
    return sorted(adjacency, key=lambda label: (-len(adjacency[label]), label))


def greedy_clique(adjacency, order):
    cliques = []
    for first in order:
        clique = [first]
        available = adjacency[first].copy()
        for label in order:
            if label in available:
                clique.append(label)
                available.intersection_update(adjacency[label])
        cliques.append(sorted(clique))
    return min(cliques, key=lambda clique: (-len(clique), clique))


def color_order(adjacency, order, candidates):
    """List vertices by color, with a clique upper bound for each prefix."""
    remaining = candidates.copy()
    colored = []
    color = 0
    while remaining:
        color += 1
        available = remaining.copy()
        for label in order:
            if label in available:
                colored.append((label, color))
                remaining.remove(label)
                available.difference_update(adjacency[label])
    return colored


def exact_clique(adjacency, order, target, cap):
    start = process_time()
    nodes = 0

    def search(clique, candidates):
        nonlocal nodes
        if process_time() - start >= cap:
            raise TimeoutError
        nodes += 1
        if len(clique) == target:
            return clique
        if len(clique) + len(candidates) < target:
            return None

        for label, bound in reversed(color_order(adjacency, order, candidates)):
            if len(clique) + bound < target:
                break
            result = search(clique + [label], candidates & adjacency[label])
            if result is not None:
                return result
            candidates.remove(label)
        return None

    try:
        found = search([], set(order))
        status = "found" if found is not None else "exhausted"
    except TimeoutError:
        status, found = "capped", None
    return status, sorted(found) if found else None, nodes, process_time() - start


def sample_except(rng, previous, labels):
    return rng.choice([label for label in labels if label != previous])


def no_doubles(row):
    return all(a != b for a, b in zip(row, row[1:]))


def round_robin_plant(pool_count, seed):
    rng = random.Random(seed)
    shuffled = list(LABELS)
    rng.shuffle(shuffled)
    base, extra = divmod(len(shuffled), pool_count)
    pools = []
    for pool_index in range(pool_count):
        size = base + (pool_index < extra)
        pools.append(shuffled[:size])
        del shuffled[:size]

    bodies = []
    for body_index, length in enumerate(LENGTHS):
        phase = [rng.randrange(len(pool)) for pool in pools]
        schedule = []
        while len(schedule) < length - CUTOFF:
            schedule.extend(rng.sample(range(pool_count), pool_count))
        suffix = []
        for pool_index in schedule[: length - CUTOFF]:
            pool = pools[pool_index]
            suffix.append(pool[phase[pool_index]])
            phase[pool_index] = (phase[pool_index] + 1) % len(pool)

        a, b = pools[0][:2]
        prefix = [a, pools[1][0], a, b] if body_index == 0 else [rng.choice(LABELS)]
        while len(prefix) < CUTOFF - 1:
            prefix.append(sample_except(rng, prefix[-1], LABELS))
        prefix.append(sample_except(rng, prefix[-1], [x for x in LABELS if x != suffix[0]]))
        bodies.append(prefix + suffix)
    return bodies, pools


def no_double_shuffle(bodies, seed):
    rng = random.Random(seed)
    matched, attempts = [], []
    for body in bodies:
        prefix, suffix = body[:CUTOFF], body[CUTOFF:]
        for draws in range(1, 10001):
            rng.shuffle(suffix)
            if prefix[-1] != suffix[0] and no_doubles(suffix):
                matched.append(prefix + suffix)
                attempts.append(draws)
                break
        else:
            raise RuntimeError("No-double shuffle exceeded its draw cap")
    return matched, attempts


def write_receipt(filename, receipt):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with (OUTPUT / filename).open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")


def controls():
    start = perf_counter()
    plants = []
    for pool_count, plant_seed, shuffle_seed in CONTROL_SEEDS:
        bodies, pools = round_robin_plant(pool_count, plant_seed)
        assert {label for body in bodies for label in body[CUTOFF:]} == set(LABELS)
        assert all(map(no_doubles, bodies))
        adjacency, witnesses = incompatibility_graph(bodies, LABELS, CUTOFF)
        same_pool_pairs = [pair for pool in pools for pair in combinations(sorted(pool), 2)]
        assert all(pair not in witnesses for pair in same_pool_pairs)
        pair = tuple(sorted(pools[0][:2]))
        _, warmup_witnesses = incompatibility_graph(bodies, pair, 0)
        assert (warmup_witnesses[pair]["left"], warmup_witnesses[pair]["right"]) == (0, 2)
        greedy_size = len(greedy_clique(adjacency, degree_order(adjacency)))
        assert greedy_size <= pool_count

        shuffled, attempts = no_double_shuffle(bodies, shuffle_seed)
        assert len(bodies) == len(shuffled)
        assert all(u[:CUTOFF] == v[:CUTOFF] and sorted(u[CUTOFF:]) == sorted(v[CUTOFF:])
                   for u, v in zip(bodies, shuffled))
        assert all(map(no_doubles, shuffled))
        matched_graph, matched_witnesses = incompatibility_graph(shuffled, LABELS, CUTOFF)
        plants.append({
            "pool_count": pool_count,
            "plant_seed": plant_seed,
            "shuffle_seed": shuffle_seed,
            "true_pairs_checked": len(same_pool_pairs),
            "plant_edges": len(witnesses),
            "plant_greedy_clique": greedy_size,
            "shuffle_edges": len(matched_witnesses),
            "shuffle_greedy_clique": len(greedy_clique(matched_graph, degree_order(matched_graph))),
            "shuffle_draws": attempts,
        })

    prefix = [2] * CUTOFF
    legal = [0, 2, 1, 2, 0, 2, 1, 2, 0]
    broken = legal.copy()
    broken[2] = 3
    _, legal_witnesses = incompatibility_graph([prefix + legal], (0, 1, 2, 3), CUTOFF)
    _, broken_witnesses = incompatibility_graph([prefix + broken], (0, 1, 2, 3), CUTOFF)
    expected = {"body": 0, "left": 24, "right": 28, "repeated": 0, "other": 30}
    assert (0, 1) not in legal_witnesses and broken_witnesses[(0, 1)] == expected
    _, separated = incompatibility_graph([prefix + [0, 2, 0], prefix + [1]], (0, 1), CUTOFF)
    assert not separated

    points = tuple(range(4))
    edges = list(combinations(points, 2))
    cases = 0
    for mask in range(1 << len(edges)):
        graph = {label: set() for label in points}
        for edge_index, (a, b) in enumerate(edges):
            if mask & (1 << edge_index):
                graph[a].add(b)
                graph[b].add(a)
        for target in range(2, 5):
            expected_found = any(all(b in graph[a] for a, b in combinations(candidate, 2))
                                 for candidate in combinations(points, target))
            status, found, _, _ = exact_clique(graph, degree_order(graph), target, CPU_CAP)
            assert status == ("found" if expected_found else "exhausted")
            if found is not None:
                assert len(set(found)) == target
                assert all(b in graph[a] for a, b in combinations(found, 2))
            cases += 1
    assert exact_clique(graph, degree_order(graph), 3, 0)[0] == "capped"
    write_receipt("controls.json", {
        "status": "pass",
        "screen_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "plants_and_no_double_shuffles": plants,
        "broken_pair_witness": expected,
        "absent_partner_control": "pass",
        "exhaustive_graph_controls": cases,
        "zero_budget_control": "pass",
        "wall_seconds": perf_counter() - start,
    })
    print(f"Controls passed: {len(plants)} plants, {len(plants)} shuffles, {cases} exact-search checks")


def load_csv():
    raw = INPUT.read_bytes()
    rows = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"), newline="")):
        values = rows[row["message"]]
        assert int(row["index"]) == len(values)
        values.append(int(row["value"]))
    assert all(values[1] == 66 for values in rows.values())
    bodies = [values[1:] for values in rows.values()]
    assert tuple(map(len, bodies)) == LENGTHS
    assert {label for body in bodies for label in body} == set(LABELS)
    return bodies, hashlib.sha256(raw).hexdigest()


def eye():
    start = perf_counter()
    control_receipt = json.loads((OUTPUT / "controls.json").read_text(encoding="utf-8"))
    assert control_receipt["status"] == "pass"
    assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest() == control_receipt["screen_sha256"]
    bodies, input_sha = load_csv()
    adjacency, witnesses = incompatibility_graph(bodies, LABELS, CUTOFF)
    order = degree_order(adjacency)
    greedy = greedy_clique(adjacency, order)
    exact = {"status": "unneeded", "nodes": 0, "cpu_seconds": 0.0, "cpu_cap_seconds": CPU_CAP}
    coloring = None
    clique = greedy
    if len(greedy) < TARGET:
        status, found, nodes, cpu_seconds = exact_clique(adjacency, order, TARGET, CPU_CAP)
        exact.update(status=status, nodes=nodes, cpu_seconds=cpu_seconds)
        if found is not None:
            clique = found
        else:
            coloring = dict(color_order(adjacency, order, set(order)))
    clique_witnesses = [{"pair": pair, **witnesses[pair]} for pair in combinations(clique, 2)]
    write_receipt("eye.json", {
        "input": str(INPUT.relative_to(ROOT)),
        "input_sha256": input_sha,
        "body_names": NAMES,
        "body_lengths": LENGTHS,
        "body_sha256": [hashlib.sha256(bytes(body)).hexdigest() for body in bodies],
        "cutoff": CUTOFF,
        "suffix_lengths": [len(body) - CUTOFF for body in bodies],
        "labels": LABELS,
        "pairs": len(LABELS) * (len(LABELS) - 1) // 2,
        "incompatible_edges": len(witnesses),
        "edge_pairs": list(witnesses),
        "greedy_starts": len(order),
        "greedy_clique": greedy,
        "exact_search": exact,
        "coloring_if_no_target_clique": coloring,
        "certificate": clique,
        "primary_certificate": clique[:TARGET] if len(clique) >= TARGET else None,
        "certificate_witnesses": clique_witnesses,
        "wall_seconds": perf_counter() - start,
    })
    print(f"Eye graph: {len(witnesses)} edges, clique size {len(clique)}, exact search {exact['status']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    stage = parser.parse_args().stage
    {"controls": controls, "eye": eye}[stage]()
