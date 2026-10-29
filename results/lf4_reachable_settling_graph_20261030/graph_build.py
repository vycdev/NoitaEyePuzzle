"""Literal BFS plus iterative Kosaraju analysis; engines are newly written."""
import json
import hashlib
import time
from collections import deque
from itertools import product
from pathlib import Path
import engine_a as physical


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


def construct(spec, caps, prefixes=None, node_limit=None):
    began = time.monotonic()
    alphabet = range(spec['A'])
    prefixes = list(product(alphabet, repeat=2)) if prefixes is None else prefixes
    starts = {p: physical.run(p, spec)[0] for p in prefixes}
    nodes, edges, seeds, parents, index = [], [], [], [], {}

    def insert(pair, parent):
        if pair not in index:
            if len(nodes) >= caps['states']:
                raise RuntimeError('state cap; no completeness claim')
            index[pair] = len(nodes)
            nodes.append(pair)
            parents.append(parent)
        return index[pair]

    for p in prefixes:
        for q in prefixes:
            sid = len(seeds)
            node = insert((starts[p], starts[q]), {'seed': sid})
            seeds.append({'left': list(p), 'right': list(q), 'node': node})
    cursor = 0
    while cursor < len(nodes):
        if node_limit is not None and cursor >= node_limit:
            break
        if time.monotonic() - began > caps['seconds']:
            raise RuntimeError('graph time cap; no completeness claim')
        pair = nodes[cursor]
        for a in alphabet:
            left, lt = physical.step(pair[0], a, spec)
            right, rt = physical.step(pair[1], a, spec)
            target = insert((left, right), {'parent': cursor, 'input': a})
            edges.append({'source': cursor, 'input': a, 'target': target,
                          'outputs': [lt['face'], rt['face']],
                          'guards': [lt['guard_bank_activation'], rt['guard_bank_activation']],
                          'changes': [lt['selected_emission_change'], rt['selected_emission_change']]})
        cursor += 1
    packet = {'schema': 1, 'spec': spec, 'seeds': seeds,
              'nodes': [{'id': i, 'state': physical.pair_encode(p), 'C': physical.in_C(p),
                         'raw_map': list(physical.raw_map(p))}
                        for i, p in enumerate(nodes)],
              'edges': edges, 'parents': parents, 'complete': cursor == len(nodes)}
    size = len(canonical(packet).encode())
    if size > caps['storage_bytes']:
        raise RuntimeError('serialized storage cap; no completeness claim')
    return packet, {'seconds': time.monotonic() - began, 'serialized_bytes': size,
                    'processed_nodes': cursor, 'discovered_nodes': len(nodes)}


def components(nodes, edges, allowed):
    adjacency, reverse = [[] for _ in nodes], [[] for _ in nodes]
    for edge in edges:
        u, v = edge['source'], edge['target']
        if u in allowed and v in allowed:
            adjacency[u].append(v)
            reverse[v].append(u)
    seen, order = set(), []
    for start in sorted(allowed):
        if start in seen:
            continue
        seen.add(start)
        stack = [(start, 0)]
        while stack:
            u, i = stack[-1]
            if i == len(adjacency[u]):
                order.append(u)
                stack.pop()
            else:
                v = adjacency[u][i]
                stack[-1] = (u, i + 1)
                if v not in seen:
                    seen.add(v)
                    stack.append((v, 0))
    seen, result = set(), []
    for start in reversed(order):
        if start in seen:
            continue
        group, stack = [], [start]
        seen.add(start)
        while stack:
            u = stack.pop()
            group.append(u)
            for v in reverse[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        result.append(sorted(group))
    return sorted(result)


def path_within(start, goal, members, edges):
    outgoing = {u: [] for u in members}
    for edge in edges:
        if edge['source'] in members and edge['target'] in members:
            outgoing[edge['source']].append(edge)
    queue, seen = deque([start]), {start: None}
    while queue:
        u = queue.popleft()
        if u == goal:
            break
        for edge in outgoing[u]:
            v = edge['target']
            if v not in seen:
                seen[v] = edge
                queue.append(v)
    assert goal in seen
    result, u = [], goal
    while u != start:
        edge = seen[u]
        result.append(edge)
        u = edge['source']
    return result[::-1]


def root_path(graph, node):
    result = []
    while 'parent' in graph['parents'][node]:
        item = graph['parents'][node]
        result.append(item['input'])
        node = item['parent']
    return graph['parents'][node]['seed'], result[::-1]


def analyze(graph):
    assert graph['complete']
    nodes, edges = graph['nodes'], graph['edges']
    nonC = {n['id'] for n in nodes if not n['C']}
    groups = components(nodes, edges, nonC)
    cyclic, conflicting, lasso, component_maps = [], [], None, []
    for group in groups:
        members = set(group)
        inside = [e for e in edges if e['source'] in members and e['target'] in members]
        if len(group) == 1 and not any(e['source'] == e['target'] for e in inside):
            continue
        cyclic.append(group)
        conflict = physical.fixed_dictionary([e['outputs'][0] for e in inside],
                                             [e['outputs'][1] for e in inside])
        extension = None
        if conflict is None:
            partial = {e['outputs'][0]: e['outputs'][1] for e in inside}
            unused = iter(sorted(set(range(graph['spec']['N'])) - set(partial.values())))
            extension = [partial[f] if f in partial else next(unused) for f in range(graph['spec']['N'])]
        component_maps.append({'members': group, 'internal_edges': len(inside), 'bijection': extension})
        if conflict:
            conflicting.append(group)
            if lasso is None:
                first, second = inside[conflict['earlier']], inside[conflict['first']]
                walk = [first] + path_within(first['target'], second['source'], members, edges)
                walk += [second] + path_within(second['target'], first['source'], members, edges)
                seed, stem = root_path(graph, first['source'])
                outputs = [e['outputs'] for e in walk]
                lasso = {'seed': seed, 'stem': stem, 'entry': first['source'],
                         'cycle': [e['input'] for e in walk], 'cycle_nodes': [e['source'] for e in walk],
                         'outputs': outputs, 'physical_permutation_order': 1,
                         'conflict': physical.fixed_dictionary([x[0] for x in outputs], [x[1] for x in outputs]),
                         'avoids_C_after_entry': True}
    # A cyclic SCC with a compatible map still witnesses failure of entrance in C.
    if lasso is None and cyclic:
        group = cyclic[0]
        members = set(group)
        first = next(e for e in edges if e['source'] in members and e['target'] in members)
        walk = [first] + path_within(first['target'], first['source'], members, edges)
        seed, stem = root_path(graph, first['source'])
        outputs = [e['outputs'] for e in walk]
        lasso = {'seed': seed, 'stem': stem, 'entry': first['source'],
                 'cycle': [e['input'] for e in walk], 'cycle_nodes': [e['source'] for e in walk],
                 'outputs': outputs, 'physical_permutation_order': 1,
                 'conflict': None, 'avoids_C_after_entry': True}
    ranks = [0 if node['C'] else None for node in nodes]
    if not cyclic:
        remaining = set(nonC)
        while remaining:
            ready = []
            for u in sorted(remaining):
                successors = [e['target'] for e in edges if e['source'] == u]
                if all(ranks[v] is not None for v in successors):
                    ranks[u] = 1 + max(ranks[v] for v in successors)
                    ready.append(u)
            assert ready
            remaining.difference_update(ready)
    summary = {'complete': True, 'nodes': len(nodes), 'edges': len(edges),
               'seeds': len(graph['seeds']), 'C_nodes': len(nodes) - len(nonC),
               'nonC_nodes': len(nonC), 'nonC_SCCs': len(groups),
               'cyclic_nonC_SCCs': len(cyclic), 'conflicting_cyclic_SCCs': len(conflicting),
               'uniform_C_entrance': not bool(cyclic),
               'maximum_ticks_to_C': max(ranks) if not cyclic else None,
               'realized_tail_refuted': bool(conflicting),
               'every_infinite_word_eventually_has_fixed_bijection': not bool(conflicting),
               'raw_map_violating_edges': sum(e['outputs'][1] != nodes[e['source']]['raw_map'][e['outputs'][0]] for e in edges),
               'stronger_map_result': 'repeated incompatible arrows on a true physical loop' if conflicting
                                      else 'not refuted by C-entrance failure alone'}
    return {'summary': summary, 'nonC_components': groups, 'cyclic_component_maps': component_maps,
            'ranks': ranks, 'lasso': lasso}


def write_packet(path, graph, certificate):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    (path / 'graph.json').write_text(canonical(graph) + '\n')
    (path / 'certificate.json').write_text(canonical(certificate) + '\n')
    manifest = {name: {'sha256': hashlib.sha256((path / name).read_bytes()).hexdigest(),
                       'bytes': (path / name).stat().st_size}
                for name in ['graph.json', 'certificate.json']}
    (path / 'manifest.json').write_text(canonical(manifest) + '\n')
    return {'graph_bytes': (path / 'graph.json').stat().st_size}
