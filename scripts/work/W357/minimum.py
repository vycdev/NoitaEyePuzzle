"""Exact link and pattern costs for obstructions built from two midpoints."""

import argparse
from collections import defaultdict, deque
from itertools import combinations
import json
from math import inf
from time import process_time

from run357 import CATALOGUE_CPU, RECIPES, RESULTS, TARGET, eye_models, save
from commute_linear import BudgetReached, checkpoint
from geometry import build_geometry, consequences, independent_wedges, wedge_row
from path_closure import edge
from reset_graph import eye_inputs, replay_incidence
from short_proof import check_small_proof, direct_network, route


def midpoint_pairs(wedges):
    groups = defaultdict(list)
    for a, b, c in wedges:
        groups[('leaves', a, c)].append((a, b, c))
        groups[('center_leaf', b, a)].append((a, b, c))
        groups[('center_leaf', b, c)].append((a, b, c))
    return sorted({tuple(sorted((first, second))) for group in groups.values()
                   for first, second in combinations(group, 2)})


def leaf_equation(first, second, prime):
    a = wedge_row(first, prime)
    b = wedge_row(second, prime)
    common = sorted(a.keys() & b.keys())
    if len(common) != 2:
        return None
    scale = (-a[common[0]] * pow(b[common[0]], -1, prime)) % prime
    coefficients = {c: (a.get(c, 0) + scale * b.get(c, 0)) % prime for c in a.keys() | b.keys()}
    support = sorted(c for c, value in coefficients.items() if value)
    if len(support) != 2:
        return None
    x, y = support
    k = pow(coefficients[x], -1, prime)
    assert coefficients[y] * k % prime == prime - 1
    return ['collision', [x, y], [(('midpoint', *first), k), (('midpoint', *second), scale * k % prime)]]


def bfs(graph, source):
    parent, distances, pending = {source: None}, {source: 0}, deque([source])
    while pending:
        a = pending.popleft()
        for b in sorted(graph.get(a, ())):
            if b not in distances:
                distances[b] = distances[a] + 1
                parent[b] = a
                pending.append(b)
    return distances, parent


def joining_cost(network, terminals):
    maps = {v: bfs(network, v)[0] for v in set(terminals)}
    a, b, c, d = terminals
    get = lambda left, right: maps[left].get(right, inf)
    separate = get(a, b) + get(c, d)
    best = (separate, ((a, b), (c, d)))
    if not all(v in maps[a] for v in terminals):
        return best
    nodes = sorted(maps[a])
    for x in nodes:
        lengths, _ = bfs(network, x)
        for y in nodes:
            for i, j, k, l in ((a, b, c, d), (a, c, b, d), (a, d, b, c)):
                total = get(i, x) + get(j, x) + lengths[y] + get(k, y) + get(l, y)
                candidate = (total, ((i, x), (j, x), (x, y), (k, y), (l, y)))
                if candidate < best:
                    best = candidate
    return best


def independently_join(network, terminals):
    """Use independently computed distances and terminal-subset dynamic programming."""
    a, b, c, d = terminals
    nodes = sorted(set(network) | set(terminals))
    index = {x: i for i, x in enumerate(nodes)}
    size = len(nodes)
    distance = [[0 if x == y else 1 if y in network.get(x, ()) else inf for y in nodes] for x in nodes]
    for k in range(size):
        for i in range(size):
            first = distance[i][k]
            if first == inf:
                continue
            for j in range(size):
                distance[i][j] = min(distance[i][j], first + distance[k][j])
    separate = distance[index[a]][index[b]] + distance[index[c]][index[d]]
    if any(distance[index[a]][index[x]] == inf for x in terminals):
        return separate
    subset_values = {}
    for mask in range(1, 16):
        bit = mask & -mask
        if mask == bit:
            subset_values[mask] = distance[index[terminals[bit.bit_length() - 1]]]
            continue
        value = [inf] * size
        split = (mask - 1) & mask
        while split:
            if split & bit:
                left, right = subset_values[split], subset_values[mask ^ split]
                value = [min(v, x + y) for v, x, y in zip(value, left, right)]
            split = (split - 1) & mask
        subset_values[mask] = [min(value[j] + distance[i][j] for j in range(size)) for i in range(size)]
    return min(separate, min(subset_values[15]))


def terminals(midpoints):
    return tuple(e for a, b, c in midpoints for e in (edge(a, b), edge(b, c)))


def component_network(network, roots):
    viable = set().union(*(bfs(network, terminal)[0] for terminal in roots))
    return {u: network.get(u, {}) for u in viable}


def mask_network(model, links, signatures):
    observed = {(step.panel, step.time): step.edge for step in model.steps}
    bit = {signature: 1 << index for index, signature in enumerate(signatures)}
    mask_edges = defaultdict(int)
    for (x, y), sources in links.items():
        if x not in observed or y not in observed:
            continue
        a, b = observed[x], observed[y]
        if a != b:
            pair = tuple(sorted((a, b)))
            for signature, _ in sources:
                mask_edges[pair] |= bit[signature]
    return dict(mask_edges)


def mask_support(network, mask, candidates):
    adjacency = defaultdict(set)
    for (a, b), origin in network.items():
        if origin & mask:
            adjacency[a].add(b)
            adjacency[b].add(a)
    for a, b, c, d in candidates:
        if b in bfs(adjacency, a)[0] and d in bfs(adjacency, c)[0]:
            return True
    return False


def alternate_support(network, mask, candidates):
    groups = []
    for (a, b), origin in network.items():
        if not origin & mask:
            continue
        entering, independent = {a, b}, []
        for group in groups:
            if entering & group:
                entering |= group
            else:
                independent.append(group)
        groups = [*independent, entering]
    return any(any({a, b} <= group for group in groups) and any({c, d} <= group for group in groups)
               for a, b, c, d in candidates)


def controls():
    possible = tuple(combinations(range(5), 2))
    pairs = ((0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2))
    costs = {}
    for mask in range(1 << len(possible)):
        active = [pair for i, pair in enumerate(possible) if mask & (1 << i)]
        graph = defaultdict(set)
        for a, b in active:
            graph[a].add(b)
            graph[b].add(a)
        shortest = [inf] * len(pairs)
        for index, (a, b, c, d) in enumerate(pairs):
            if b in bfs(graph, a)[0] and d in bfs(graph, c)[0]:
                shortest[index] = len(active)
            for i in range(len(possible)):
                if mask & (1 << i):
                    shortest[index] = min(shortest[index], costs[mask - (1 << i)][index])
            assert joining_cost(graph, pairs[index])[0] == shortest[index]
            assert independently_join(graph, pairs[index]) == shortest[index]
        costs[mask] = shortest
    sample = {0: {1}, 1: {0, 2}, 2: {1}}
    assert joining_cost(sample, (0, 1, 1, 2))[0] == independently_join(sample, (0, 1, 1, 2)) == 2
    return {'five_vertex_graphs': len(costs), 'terminal_pairings_per_graph': len(pairs), 'overlap_examples': 1}


def run(name):
    start = process_time()
    suffixes = ('', '_paths', '_short', '_sensitivity', '_integer', '_quadratic', '_cubic', '_torsion')
    prior = sum(json.loads((RESULTS / f'{name}{suffix}.json').read_text())['cpu_seconds']
                for suffix in suffixes if (RESULTS / f'{name}{suffix}.json').exists())
    budget = min(18, CATALOGUE_CPU - prior - 8)
    primary, independent, graph, catalogue, _ = eye_models(name)
    _, csv = eye_inputs()
    incidence = replay_incidence(csv, catalogue, 'all', TARGET, False)
    alt_links = defaultdict(set)
    for key, column in incidence.columns.items():
        for a, b in combinations(sorted(column), 2):
            alt_links[a, b].add(key)
    assert graph.edges == alt_links
    _, wedges = consequences(primary, build_geometry(primary))
    selected = midpoint_pairs(wedges)
    other = independent_wedges(independent)
    assert selected == [(a, b) for a, b in combinations(other, 2) if leaf_equation(a, b, 83)]
    main_net, alt_net = direct_network(primary, graph.edges), direct_network(independent, alt_links)
    results = []
    for pair in selected:
        stops = terminals(pair)
        main = component_network(main_net, stops)
        alternate = component_network(alt_net, stops)
        size, paths = joining_cost(main, stops)
        assert size == independently_join(alternate, stops)
        support = {link for a, b in paths for link in route(main, a, b)}
        assert len(support) == size
        proof = {'links': sorted(support), 'proof': leaf_equation(*pair, 83)}
        details = check_small_proof(independent, proof, incidence.origins)
        results.append({'midpoints': pair, 'minimum_links': size, 'proof': proof, 'replay': details})
    patterns = {'tested': 0, 'minimum': None, 'smallest_pattern_ids': None, 'lower_sizes_completed': 0}
    if selected:
        signature = tuple(pattern.signature for pattern in catalogue)
        right = mask_network(independent, alt_links, signature)
        left = mask_network(primary, graph.edges, signature)
        assert left == right
        targets = [terminals(pair) for pair in selected]
        try:
            for size in range(1, len(signature) + 1):
                for indices in combinations(range(len(signature)), size):
                    checkpoint(start + budget - 1)
                    mask = sum(1 << i for i in indices)
                    a = mask_support(left, mask, targets)
                    b = alternate_support(right, mask, targets)
                    assert a == b
                    patterns['tested'] += 1
                    if a:
                        patterns['minimum'] = size
                        patterns['smallest_pattern_ids'] = indices
                        patterns['selected_signatures'] = [signature[i] for i in indices]
                        break
                if patterns['minimum'] is not None:
                    break
                patterns['lower_sizes_completed'] = size
        except BudgetReached:
            patterns['status'] = 'UNKNOWN'
    elapsed = process_time() - start
    assert elapsed < budget
    save(f'{name}_minimum', {'catalogue': name, 'candidates': results, 'pattern_cost': patterns, 'cpu_seconds': elapsed})
    print(name, [(r['midpoints'], r['minimum_links']) for r in results], patterns, elapsed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', *RECIPES))
    name = parser.parse_args().stage
    if name == 'controls':
        save('minimum_controls', controls())
    else:
        run(name)


if __name__ == '__main__':
    main()
