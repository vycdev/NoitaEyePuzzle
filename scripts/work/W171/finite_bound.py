"""Screen the 83-card cap using mandatory pairwise distinctness only."""

import argparse
import json
import resource
from collections import defaultdict, deque
from itertools import combinations
from math import floor
from time import process_time

from audit import ROOT, RECIPES, action_words, build_graph, catalogue, independent_catalogue
from audit import replay_incidence, w160
from transport import breadth_first, generator_sweeps, pair, quotient, transported_pairs
from transport import trie_quotient


def adjacency(edges):
    result = defaultdict(set)
    for a, b in edges:
        result[a].add(b)
        result[b].add(a)
    return result


def peel(graph, degree_limit):
    degree = {v: len(neighbors) for v, neighbors in graph.items()}
    pending = deque(v for v, d in degree.items() if d < degree_limit)
    removed = []
    while pending:
        v = pending.popleft()
        if v not in degree:
            continue
        assert degree.pop(v) < degree_limit
        removed.append(v)
        for u in graph[v]:
            if u in degree:
                degree[u] -= 1
                if degree[u] == degree_limit - 1:
                    pending.append(u)
    # Independently replay the peeling with literal residual neighbor sets.
    replay = set(graph)
    for v in removed:
        assert len(graph[v] & replay) < degree_limit
        replay.remove(v)
    assert replay == set(degree)
    return {v: graph[v] & replay for v in replay}


def color(graph, vertices):
    uncolored = set(vertices)
    order = []
    bounds = []
    colored = {}
    rank = sorted(uncolored, key=lambda v: (-len(graph[v]), v))
    current_color = 0
    while uncolored:
        current_color += 1
        available = set(uncolored)
        for v in rank:
            if v in available:
                order.append(v)
                bounds.append(current_color)
                colored[v] = current_color
                uncolored.remove(v)
                available.difference_update(graph[v])
    assert len(colored) == len(vertices)
    assert all(c != colored.get(neighbor) for v, c in colored.items() for neighbor in graph[v])
    return order, bounds, current_color


def greedy_clique(graph):
    best = []
    seeds = sorted(graph, key=lambda v: (-len(graph[v]), v))[:64]
    for seed in seeds:
        candidates = set(graph[seed])
        selected = [seed]
        while candidates and len(selected) + len(candidates) > len(best):
            v = max(candidates, key=lambda u: (len(graph[u] & candidates), -u))
            selected.append(v)
            candidates.intersection_update(graph[v])
        if len(selected) > len(best):
            best = selected
    assert all(a in graph[b] for a, b in combinations(best, 2))
    return best


def exact_threshold(graph, target):
    nodes = set(graph)
    calls = 0

    def search(vertices, chosen):
        nonlocal calls
        calls += 1
        if len(chosen) == target:
            return chosen
        if len(chosen) + len(vertices) < target:
            return None
        order, bounds, _ = color(graph, vertices)
        for vertex, bound in reversed(tuple(zip(order, bounds))):
            if len(chosen) + bound < target:
                return None
            found = search(vertices & graph[vertex], chosen + [vertex])
            if found:
                return found
            vertices.remove(vertex)
        return None

    return search(nodes, []), calls


def screen(graph, target):
    lower = greedy_clique(graph)
    core = peel(graph, target - 1)
    _, _, colors = color(graph, graph)
    _, _, core_colors = color(core, core)
    if len(lower) >= target:
        witness, calls = lower[:target], 0
    else:
        witness, calls = (exact_threshold(core, target) if core_colors >= target else (None, 0))
    if witness:
        assert len(witness) == target and all(a in graph[b] for a, b in combinations(witness, 2))
    upper = min(colors, target - 1) if witness is None else colors
    assert upper >= len(lower)
    return {
        "lower_witness": lower,
        "upper_bound": upper,
        "degree_core_vertices": len(core),
        "greedy_colors": colors,
        "core_colors": core_colors,
        "exact_search_nodes": calls,
        "threshold_witness": witness,
    }


def control_arcs(extra_site):
    glyphs = (5, 6, 7, 8)
    # Each row is the pullback of a subset of named cards under one reset.
    # The five-site control needs one extra unobserved fifth card to complete
    # the partial resets; its four named glyphs never collapse.
    sources = ((0, 1, 2, 3), (1, 2, 3, 4), (0, 4)) if extra_site else (
        (0, 1, 2, 3), (1, 2, 3, 0), (0, 3))
    transitions = {}
    out = defaultdict(dict)
    for label, sites in enumerate(sources, 1):
        for src, dst in zip(sites, glyphs):
            transitions[src, label] = out[src][label] = dst
            transitions[dst, -label] = out[dst][-label] = src
    reached, _ = breadth_first(out, glyphs)
    independent = generator_sweeps(transitions, glyphs)
    assert reached == {pair(a, b) for a, row in independent.items() for b in row}
    sites = set(range(5 if extra_site else 4))
    assert all(pair(a, b) in reached for a, b in combinations(sites, 2))
    return adjacency(reached)


def controls():
    vertices = range(5)
    possible = tuple(combinations(vertices, 2))
    for bits in range(1 << len(possible)):
        edges = {edge for i, edge in enumerate(possible) if bits & (1 << i)}
        graph = adjacency(edges)
        for target in (3, 4, 5):
            expected = any(set(combinations(group, 2)) <= edges
                           for group in combinations(vertices, target))
            assert bool(screen(graph, target)["threshold_witness"]) == expected

    legal = screen(control_arcs(extra_site=False), 5)
    planted = screen(control_arcs(extra_site=True), 5)
    assert (len(legal["lower_witness"]), legal["upper_bound"], legal["threshold_witness"]) == (
        4, 4, None)
    assert set(planted["threshold_witness"]) == set(vertices)
    return {"graph_masks": 1 << len(possible), "threshold_checks": 3 << len(possible),
            "legal_four_sites": legal, "planted_five_sites": planted}


def threshold_proof(witness, outgoing, cards):
    _, parents = breadth_first(outgoing, cards.values(), keep_parents=True)
    proof = []
    needed = {pair(a, b) for a, b in combinations(witness, 2)}
    checked = set()
    while needed:
        image = min(needed)
        needed.remove(image)
        premise = parents[image]
        if premise is not None:
            (a, b), label = premise
            assert pair(outgoing[a][label], outgoing[b][label]) == image
            if (a, b) not in checked:
                needed.add((a, b))
        else:
            assert set(image) <= set(cards.values())
        proof.append((image, premise))
        checked.add(image)
    return proof


def check_arm(framed, bodies, patterns, alt, prefix, literal):
    primary = build_graph(framed, patterns, "all", w160.TARGET, prefix, literal=literal)
    independent = replay_incidence(framed, alt, "all", w160.TARGET, prefix, literal=literal)
    assert primary.labels == independent.labels
    words = action_words(framed, primary.labels)
    folded, outgoing, cards = quotient(words, bodies)
    trie = trie_quotient(action_words(framed, independent.labels), bodies)
    pairs, rounds = transported_pairs(folded, trie, outgoing, cards)
    card_nodes = set(cards.values())
    assert all((a in card_nodes) == (b in card_nodes) for a, b in pairs)
    site_edges = {(a, b) for a, b in pairs if a not in card_nodes}
    graph = adjacency(site_edges)
    result = screen(graph, 84)
    witness = result["threshold_witness"]
    return {"quotient_vertices": folded.class_count, "site_vertices_with_inequalities": len(graph),
            "trie_passes": rounds, "all_pairs": len(pairs), "site_pairs": len(site_edges),
            "site_bound": result, "proof": threshold_proof(witness, outgoing, cards) if witness else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    start = process_time()
    if args.controls_only:
        resource.setrlimit(resource.RLIMIT_CPU, (30, 31))
    else:
        primary = json.loads((ROOT / "results/work/W171/closure.json").read_text())
        repairs = json.loads((ROOT / "results/work/W171/repairs.json").read_text())
        prior_cpu = primary["cpu_seconds"] + repairs["cpu_seconds"]
        # Reserve 90 seconds for the standalone controls and final audit.
        limit = floor(2400 - prior_cpu - 90)
        assert limit > 0
        resource.setrlimit(resource.RLIMIT_CPU, (limit, limit + 1))
    checks = controls()
    print("qualified controls", checks, flush=True)
    if args.controls_only:
        return
    framed = w160.load_rows()
    bodies = tuple(row[1:] for row in framed)
    assert max(map(lambda row: len(set(row)), bodies)) <= 83
    results = []
    for key, recipe in RECIPES.items():
        patterns, _ = catalogue(framed, recipe)
        alt, _, _ = independent_catalogue(framed, recipe)
        assert patterns == alt
        arms = [(False, False), (True, False)]
        if key == "constructive_100_2":
            arms.append((False, True))
        for prefix, literal in arms:
            arm = check_arm(framed, bodies, patterns, alt, prefix, literal)
            results.append({"catalogue": key, "prefix": prefix, "literal": literal, **arm})
            stats = arm["site_bound"]
            print(key, f"prefix={prefix}", f"literal={literal}", arm["site_pairs"],
                  len(stats["lower_witness"]), stats["upper_bound"], flush=True)
    payload = {"controls": checks, "arms": results, "cpu_seconds": process_time() - start}
    output = ROOT / "results/work/W171/finite_bound.json"
    content = json.dumps(payload, separators=(",", ":")) + "\n"
    assert len(content.encode("utf-8")) < 1024 ** 2
    output.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
