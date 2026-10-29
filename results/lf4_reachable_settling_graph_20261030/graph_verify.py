"""Independent serialized graph validation using inverse coordinates and Tarjan."""
import json
import hashlib
from collections import deque
from itertools import product
from pathlib import Path
import engine_b as physical


def key(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


def require(test, reason):
    if not test:
        raise ValueError(reason)


def raw_map(values):
    left, right = [physical.import_state(v) for v in values]
    right_at = {site: face for face, site in right[0].items()}
    return [right_at[left[0][f]] for f in range(len(left[0]))]


def tarjan(adjacency, allowed):
    counter, numbers, low, active, active_set, groups = 0, {}, {}, [], set(), []
    for root in sorted(allowed):
        if root in numbers:
            continue
        frames = [(root, iter(adjacency[root]), None)]
        numbers[root] = low[root] = counter
        counter += 1
        active.append(root)
        active_set.add(root)
        while frames:
            u, iterator, parent = frames[-1]
            v = next(iterator, None)
            if v is None:
                frames.pop()
                if low[u] == numbers[u]:
                    group = []
                    while True:
                        w = active.pop()
                        active_set.remove(w)
                        group.append(w)
                        if w == u:
                            break
                    groups.append(sorted(group))
                if parent is not None:
                    low[parent] = min(low[parent], low[u])
            elif v in allowed:
                if v not in numbers:
                    numbers[v] = low[v] = counter
                    counter += 1
                    active.append(v)
                    active_set.add(v)
                    frames.append((v, iter(adjacency[v]), u))
                elif v in active_set:
                    low[u] = min(low[u], numbers[v])
    return sorted(groups)


def trace_from_reset(prefix, common, spec):
    state = physical.reset(spec)
    for a in prefix:
        state, _ = physical.step(state, a, spec)
    outputs = []
    for a in common:
        state, trace = physical.step(state, a, spec)
        outputs.append(trace['face'])
    return physical.export_state(state), outputs


def validate(graph, certificate, spec, prefixes=None):
    require(graph['schema'] == 1 and graph['spec'] == spec, 'schema/spec mismatch')
    require(graph['complete'] is True, 'incomplete graph')
    nodes, edges = graph['nodes'], graph['edges']
    n, A = len(nodes), spec['A']
    require([node['id'] for node in nodes] == list(range(n)), 'missing/duplicate node IDs')
    require(len({key(node['state']) for node in nodes}) == n, 'duplicate physical nodes')
    prefixes = list(product(range(A), repeat=2)) if prefixes is None else prefixes
    expected_pairs = [(list(p), list(q)) for p in prefixes for q in prefixes]
    require([(s['left'], s['right']) for s in graph['seeds']] == expected_pairs, 'false/missing seed')
    for seed in graph['seeds']:
        require(0 <= seed['node'] < n, 'seed outside graph')
        values = [trace_from_reset(p, [], spec)[0] for p in [seed['left'], seed['right']]]
        require(nodes[seed['node']]['state'] == values, 'false reachability from reset')
    outgoing, adjacency = {}, [[] for _ in nodes]
    for edge in edges:
        u, a, v = edge['source'], edge['input'], edge['target']
        require(0 <= u < n and 0 <= v < n and 0 <= a < A, 'invalid edge IDs')
        require((u, a) not in outgoing, 'duplicate edge')
        outgoing[u, a] = edge
        adjacency[u].append(v)
    require(len(edges) == n * A, 'missing edge')
    inactive_entries = 0
    for node in nodes:
        u, values = node['id'], node['state']
        for value in values:
            require(sorted(value['D']) == list(range(spec['N'])), 'invalid deck')
            require(0 <= len(value['h']) <= 3 and all(0 <= a < A for a in value['h']), 'invalid history')
            require(value['last'] in range(-1, spec['N']), 'invalid previous face')
        require(node['C'] == physical.in_C(values), 'false C flag')
        require(node['raw_map'] == raw_map(values), 'wrong map direction')
        for a in range(A):
            require((u, a) in outgoing, 'missing input edge')
            edge = outgoing[u, a]
            traces, after = [], []
            for value in values:
                state = physical.import_state(value)
                next_state, trace = physical.step(state, a, spec)
                decoded, letter = physical.inverse(state, trace['face'], spec)
                require(letter == a and physical.export_state(decoded) == physical.export_state(next_state), 'inverse failure')
                after.append(physical.export_state(next_state))
                traces.append(trace)
            require(nodes[edge['target']]['state'] == after, 'altered transition')
            require(edge['outputs'] == [t['face'] for t in traces], 'altered output')
            require(edge['guards'] == [t['guard_bank_activation'] for t in traces], 'altered guard')
            require(edge['changes'] == [t['selected_emission_change'] for t in traces], 'altered change')
            require(raw_map(after) == node['raw_map'], 'persistent map not constant')
            if node['C']:
                require(physical.in_C(after), 'C not closed')
                require(edge['outputs'][1] == node['raw_map'][edge['outputs'][0]], 'C emission covariance failure')
            if values[0]['h'] == values[1]['h'] and not any(edge['guards']):
                require(physical.in_C(after), 'jointly inactive guards do not enter C')
                inactive_entries += 1
    # Reachability is checked from reset seeds, independently of supplied parents.
    reached, queue = set(s['node'] for s in graph['seeds']), deque(s['node'] for s in graph['seeds'])
    while queue:
        for v in adjacency[queue.popleft()]:
            if v not in reached:
                reached.add(v)
                queue.append(v)
    require(reached == set(range(n)), 'unreachable node/cycle')
    require(len(graph['parents']) == n, 'missing parent proof')
    for u in range(n):
        parent = graph['parents'][u]
        if 'seed' in parent:
            require(set(parent) == {'seed'} and 0 <= parent['seed'] < len(graph['seeds']) and graph['seeds'][parent['seed']]['node'] == u, 'invalid seed parent')
        else:
            require(set(parent) == {'parent', 'input'} and 0 <= parent['parent'] < u, 'cyclic/false reachability proof')
            require(outgoing[parent['parent'], parent['input']]['target'] == u, 'false parent edge')
    nonC = {node['id'] for node in nodes if not node['C']}
    groups = tarjan(adjacency, nonC)
    require(certificate['nonC_components'] == groups, 'invalid SCC certificate')
    cyclic, conflicting, component_maps = [], [], []
    for group in groups:
        members = set(group)
        inside = [e for e in edges if e['source'] in members and e['target'] in members]
        if len(group) > 1 or any(e['source'] == e['target'] for e in inside):
            cyclic.append(group)
            bad = physical.equality_kernel([e['outputs'][0] for e in inside], [e['outputs'][1] for e in inside]) is not None
            if bad:
                conflicting.append(group)
            extension = None
            if not bad:
                extension = [-1] * spec['N']
                for edge in inside:
                    extension[edge['outputs'][0]] = edge['outputs'][1]
                unused = [f for f in range(spec['N']) if f not in extension]
                for f in range(spec['N']):
                    if extension[f] == -1:
                        extension[f] = unused.pop(0)
                require(sorted(extension) == list(range(spec['N'])), 'SCC map not a bijection')
                require(all(extension[e['outputs'][0]] == e['outputs'][1] for e in inside), 'SCC map fails internal edge')
            component_maps.append({'members': group, 'internal_edges': len(inside), 'bijection': extension})
    require(certificate['cyclic_component_maps'] == component_maps, 'invalid SCC output-map proof')
    ranks = [0 if node['C'] else None for node in nodes]
    if not cyclic:
        # Independent sink elimination on the non-C subgraph computes the ranks.
        reverse = [[] for _ in nodes]
        counts = [0] * n
        for u in nonC:
            for v in adjacency[u]:
                if v in nonC:
                    counts[u] += 1
                    reverse[v].append(u)
        queue = deque(u for u in sorted(nonC) if counts[u] == 0)
        while queue:
            u = queue.popleft()
            ranks[u] = 1 + max(ranks[v] for v in adjacency[u])
            for parent in reverse[u]:
                counts[parent] -= 1
                if counts[parent] == 0:
                    queue.append(parent)
        require(all(x is not None for x in ranks), 'rank construction failed')
    require(certificate['ranks'] == ranks, 'invalid longest-path/rank certificate')
    summary = {'complete': True, 'nodes': n, 'edges': len(edges), 'seeds': len(graph['seeds']),
               'C_nodes': n - len(nonC), 'nonC_nodes': len(nonC), 'nonC_SCCs': len(groups),
               'cyclic_nonC_SCCs': len(cyclic), 'conflicting_cyclic_SCCs': len(conflicting),
               'uniform_C_entrance': not bool(cyclic), 'maximum_ticks_to_C': max(ranks) if not cyclic else None,
               'realized_tail_refuted': bool(conflicting),
               'every_infinite_word_eventually_has_fixed_bijection': not bool(conflicting),
               'raw_map_violating_edges': sum(e['outputs'][1] != nodes[e['source']]['raw_map'][e['outputs'][0]] for e in edges),
               'stronger_map_result': 'repeated incompatible arrows on a true physical loop' if conflicting
                                      else 'not refuted by C-entrance failure alone'}
    require(certificate['summary'] == summary, 'summary mismatch')
    lasso = certificate['lasso']
    if cyclic:
        require(lasso is not None and lasso['cycle'], 'missing/empty lasso')
        require(lasso['physical_permutation_order'] == 1, 'literal graph needs a true physical loop')
        seed = graph['seeds'][lasso['seed']]
        pair = [trace_from_reset(p, lasso['stem'], spec)[0] for p in [seed['left'], seed['right']]]
        require(pair == nodes[lasso['entry']]['state'], 'false lasso reachability')
        initial, outputs, cycle_nodes = pair, [], []
        state_index = {key(node['state']): node['id'] for node in nodes}
        for _ in range(2):
            lap = []
            for a in lasso['cycle']:
                require(not physical.in_C(pair), 'lasso touches C')
                if not outputs:
                    cycle_nodes.append(state_index[key(pair)])
                after, emitted = [], []
                for value in pair:
                    next_state, trace = physical.step(physical.import_state(value), a, spec)
                    decoded, letter = physical.inverse(physical.import_state(value), trace['face'], spec)
                    require(letter == a and physical.export_state(decoded) == physical.export_state(next_state), 'lasso inverse failure')
                    after.append(physical.export_state(next_state))
                    emitted.append(trace['face'])
                pair = after
                lap.append(emitted)
            require(pair == initial, 'false physical loop (previous face/history retained)')
            outputs.append(lap)
        require(outputs[0] == outputs[1] == lasso['outputs'], 'cycle output mismatch')
        require(cycle_nodes == lasso['cycle_nodes'], 'cycle node mismatch')
        conflict_at = physical.equality_kernel([x[0] for x in outputs[0]], [x[1] for x in outputs[0]])
        if lasso['conflict'] is not None:
            require(conflict_at == lasso['conflict']['first'], 'invalid conflict certificate')
            i, j = lasso['conflict']['earlier'], lasso['conflict']['first']
            require(0 <= i < j < len(outputs[0]), 'invalid conflicting times')
            require((outputs[0][i][0] == outputs[0][j][0]) != (outputs[0][i][1] == outputs[0][j][1]), 'compatible arrows falsely called conflicting')
            require(lasso['conflict']['arrows'] == [outputs[0][i], outputs[0][j]], 'wrong conflicting arrows')
        require(not conflicting or lasso['conflict'] is not None, 'stronger conclusion lacks recurrent conflict witness')
        require(lasso['avoids_C_after_entry'] is True, 'bad lasso flag')
    else:
        require(lasso is None, 'spurious lasso')
    return {'validated': True, 'independently_replayed_edges': len(edges),
            'inverse_decodes': 2 * len(edges), 'joint_inactive_transitions': inactive_entries,
            'summary': summary}


def reload_validate(path, spec, prefixes=None):
    path = Path(path)
    manifest = json.loads((path / 'manifest.json').read_text())
    for name in ['graph.json', 'certificate.json']:
        data = (path / name).read_bytes()
        require(manifest[name] == {'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}, 'manifest mismatch')
    return validate(json.loads((path / 'graph.json').read_text()),
                    json.loads((path / 'certificate.json').read_text()), spec, prefixes)
