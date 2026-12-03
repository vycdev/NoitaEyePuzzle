"""Verify an occupancy-only upper bound and shape-matched supplied controls."""

from collections import Counter
from itertools import combinations
import json
import random
import time

import audit
import local_edges
import matching
from joint import (BODY_LENGTHS, CPU_BUDGET, OUT, comparisons, complete, csv_bodies, edges_in_paths,
                   geometry, graph_from_prefixes, load_bodies, paths_from_reset, save, tabulate, trie)
from local import direct_options, legal_subset


def count_cycle(capacities, shift, minimum):
    p = len(capacities)
    if not shift:
        counts = [capacity // 2 for capacity in capacities]
        assert all(wanted <= count for wanted, count in zip(minimum, counts))
        return sum(counts)
    cycle = [(t * shift) % p for t in range(p)]
    assert len(set(cycle)) == p
    optimum = -1
    for inbound in range(capacities[0] + 1):
        counts = {inbound: 0}
        for r in cycle:
            next_counts = {}
            for previous, total in counts.items():
                for n in range(minimum[r], capacities[r] - previous + 1):
                    next_counts[n] = max(next_counts.get(n, -1), n + total)
            counts = next_counts
        optimum = max(optimum, counts.get(inbound, -1))
    assert optimum >= 0
    return optimum


def tiny():
    rng = random.Random(97051)
    subsets = 0
    for case in range(256):
        p = 3
        states = [(0, 0), *((r, bit) for r in range(p) for bit in (0, 1)
                            if (r, bit) != (0, 0) and rng.randrange(2))]
        capacity = [sum(residue == r for residue, _ in states) for r in range(p)]
        bias, glyph = divmod(case % 9, 3)
        shift = (glyph - bias) % p
        options = direct_options(states, glyph, shift, p)
        rng.shuffle(options)
        picked = []
        for edge in options:
            if rng.randrange(2) and legal_subset([*picked, edge], states):
                picked.append(edge)
        counts = Counter(states[u][0] for u, _ in picked)
        floors = [counts[r] for r in range(p)]
        expected = 0
        for n in range(len(options) + 1):
            for subset in combinations(options, n):
                subsets += 1
                used = Counter(states[u][0] for u, _ in subset)
                if all(used[r] >= floors[r] for r in range(p)) and legal_subset(subset, states):
                    expected = max(expected, len(subset))
        menus = local_edges.blocks(states, {}, bias, p, p, minimum={(r, glyph): f for r, f in enumerate(floors)})
        result = local_edges.maximum(menus[glyph], [1] * len(states))[0]
        assert result == count_cycle(capacity, shift, floors) == expected
    return {'cases': 256, 'literal_subsets': subsets}


def numeric_bound(capacity, graph, bias):
    _, residues, arcs = graph
    seen = {(residues[u], c): 1 for u, c, _ in arcs}
    states = [(r, bit) for r, count in enumerate(capacity) for bit in range(count)]
    results = {}
    for name, pins in [('geometry', {}), ('observed_departures', seen)]:
        menus = local_edges.blocks(states, {}, bias, 101, 83, minimum=pins)
        counts = []
        for c, setup in enumerate(menus):
            bound = count_cycle(capacity, (c - bias) % 101, [pins.get((r, c), 0) for r in range(101)])
            alternate, edges = local_edges.maximum(setup, [1] * len(states))
            assert alternate == bound and len(edges) == alternate and legal_subset(edges.items(), states)
            counts.append(bound)
        results[name] = {'per_glyph': counts, 'total_edges': sum(counts),
                         'upper_minimum_degree': sum(counts) // len(states)}
    return results


def rows_to_table(rows):
    return {((r, bit), c): (dest, next_bit) for r, bit, c, dest, next_bit in rows}


def matched(capacity, deadline):
    positive = None
    for seed in range(97000, 97016):
        if time.process_time() >= deadline:
            break
        rng = random.Random(seed)
        states = sorted((r, bit) for r, count in enumerate(capacity)
                        for bit in ((0, 1) if count == 2 else ((rng.randrange(2) if r else 0),)))
        flips = [rng.randrange(2) for _ in range(83)]
        table, _ = matching.improve(states, matching.prepare(states, {}, flips, 83, 101),
                                    30, deadline)
        if table is None:
            continue
        paths, by_source = paths_from_reset(rows_to_table(table))
        if set(paths) != set(states):
            continue
        words = list(paths.values())
        for length in BODY_LENGTHS:
            source = (0, 0)
            word = []
            for _ in range(length):
                glyph, source = rng.choice(by_source[source])
                word.append(glyph)
            words.append(word)
        observed = edges_in_paths(rows_to_table(table), words)
        replay = audit.replay(states, table, words, 101, 83, 30, observed, flips)
        assert replay['reached'] == 141
        positive = {'status': 'SAT', 'seed': seed, 'states': states, 'flips': flips,
                    'rows': table, 'words': words, 'replay': replay}
        break
    if positive is None:
        return {'positive': {'status': 'UNKNOWN'}, 'negative': {'status': 'UNKNOWN'}}

    states = positive['states']
    r_sink = capacity.index(1)
    sink = next(state for state in states if state[0] == r_sink)
    arrivals = {}
    arrival_flips = []
    for glyph in range(54):
        residue = (r_sink - glyph + 83) % 101
        source = min(state for state in states if state[0] == residue)
        arrivals[source, glyph] = sink
        arrival_flips.append(source[1] ^ sink[1])
    assert len(arrivals) == 54
    for seed in range(97020, 97036):
        if time.process_time() >= deadline:
            break
        rng = random.Random(seed)
        flips = arrival_flips + [rng.randrange(2) for _ in range(29)]
        _, candidates = matching.prepare(states, {}, flips, 83, 101)
        navigation = {}
        for c in range(54, 83):
            parts = list(matching.components(candidates[c]))
            weights = [rng.randint(1, 5) for _ in states]
            _, choices = matching.best_matching(parts, weights)
            navigation.update(((states[u], c), states[candidates[c][u]]) for u in choices)
        paths, _ = paths_from_reset(navigation)
        if set(paths) != set(states):
            continue
        table = {**navigation, **arrivals}
        words = [*paths.values(), *((*paths[source], c) for source, c in arrivals)]
        observed = edges_in_paths(table, words)
        assert arrivals.items() <= observed.items()
        replay = audit.replay(states, tabulate(table), words, 101, 83, required=observed, flips=flips)
        result = complete(states, observed, flips, 83, 101, 30, deadline)
        assert result['status'] == 'UNSAT' and result['reason'] == 'endpoint_bound'
        assert result['bounds']['row_degree_bound'] <= 29 and result['bounds']['overfull_mandatory'] <= 30
        negative = {'seed': seed, 'arrivals': len(arrivals), 'sink': sink, 'flips': flips,
                    'rows': tabulate(table), 'words': words, 'replay': replay, 'completion': result}
        return {'positive': positive, 'negative': dict(negative, status='UNSAT')}
    return {'positive': positive, 'negative': {'status': 'UNKNOWN'}}


def main():
    start = time.process_time()
    checked = tiny()
    print(checked, flush=True)
    names = ('screen', 'frontier', 'local', 'grouped', 'classes')
    already = sum(json.loads((OUT / (name + '.json')).read_text())['cpu_seconds'] for name in names)
    deadline = start + min(120, CPU_BUDGET - already)
    words = csv_bodies()
    assert words == load_bodies()
    r, split, _, _ = geometry(trie(words), 83, 101)
    graph = graph_from_prefixes(words, 83, 101)
    bad, _ = comparisons(graph)
    assert r == graph[1] and split == {r[u] for u, _ in bad}
    capacity = [1 + (residue in split) for residue in range(101)]
    assert sum(capacity) == 141
    upper = numeric_bound(capacity, graph, 83)
    shape = matched(capacity, deadline)
    save('occupancy', {'bias': 83, 'capacity': capacity, 'bounds': upper,
                       'tiny_controls': checked, 'matched_controls': shape,
                       'cpu_seconds': time.process_time() - start})
    print('bounds', [(k, v['upper_minimum_degree'], v['total_edges']) for k, v in upper.items()])
    print('matched', {k: (v['status'], v.get('seed'), v.get('replay')) for k, v in shape.items()})


if __name__ == '__main__':
    main()
