"""Finite-word oracle, full physical controls and serialized semantic faults."""
import copy
import json
import time
from collections import deque
from pathlib import Path
import engine_a as a
import engine_b as b
import graph_build as build
import graph_verify as verify
import finalize


def compare_word(word, spec):
    sa, ta = a.run(word, spec)
    sb, tb = b.run(word, spec)
    assert ta == tb and a.encode(sa) == b.export_state(sb)
    inverse = b.reset(spec)
    for letter, trace in zip(word, ta):
        inverse, decoded = b.inverse(inverse, trace['face'], spec)
        assert decoded == letter and b.export_state(inverse) == trace['after']
    return ta


def witness(spec, historical_path):
    historical = json.loads(Path(historical_path).read_text())
    assert historical['job']['key']['actions'] == spec['actions']
    assert historical['job']['key']['S'] == spec['S']
    left, lp = a.run([0, 0], spec)
    right, rp = a.run([0, 1], spec)
    lend, lt = a.run([0, 0, 0, 1, 0, 1], spec, left)
    rend, rt = a.run([0, 0, 0, 1, 0, 1], spec, right)
    assert lp == historical['prefix_trace_left'] and rp == historical['prefix_trace_right']
    assert lt == historical['suffix_trace_left'] and rt == historical['suffix_trace_right']
    for name, value in [('start_left', left), ('start_right', right), ('end_left', lend), ('end_right', rend)]:
        assert a.encode(value) == historical[name]
    for word in [[0, 0, 0, 0, 0, 1, 0, 1], [0, 1, 0, 0, 0, 1, 0, 1]]:
        compare_word(word, spec)
    outputs = [[t['face'] for t in trace] for trace in [lt, rt]]
    result = {'prefixes': [[0, 0], [0, 1]], 'common': [0, 0, 0, 1, 0, 1],
              'left': outputs[0], 'right': outputs[1],
              'post_burn3_conflict': a.fixed_dictionary(outputs[0][3:], outputs[1][3:]),
              'all_historical_states_guards_banks_outputs_match': True}
    assert result['post_burn3_conflict']['arrows'] == [[1, 2], [0, 2]]
    assert b.equality_kernel(outputs[0][3:], outputs[1][3:]) == 2
    return result


def physical_controls(spec):
    counts = {'words': 0, 'ticks': 0, 'equivariance_ticks': 0,
              'absent_previous_faces': 0, 'inverse_rejections': 0, 'incompatible_previous_face_witnesses': 0}
    variants = []
    for mode in ['LF4', 'K0']:
        for guard in [False, True]:
            variant = dict(spec, mode=mode, guard=guard)
            variants.append(variant)
            for word in a.words(spec['A'], 7):
                compare_word(word, variant)
                counts['words'] += 1
                counts['ticks'] += len(word)
    noncommuting = {'N': 3, 'A': 2, 'readers': [0, 1], 'spare': 2, 'S': [0, 1, 2],
                    'actions': [[1, 2, 0], [1, 0, 2]], 'mode': 'LF4', 'guard': True}
    variants.append(noncommuting)
    for variant in variants:
        N = variant['N']
        sigma = [(face + 1) % N for face in range(N)]
        for word in a.words(variant['A'], 6):
            state, _ = a.run(word, variant)
            D, h, p = state
            relabelled = (tuple(sigma[f] for f in D), h, -1 if p == -1 else sigma[p])
            counts['absent_previous_faces'] += int(p == -1)
            assert a.in_C((state, relabelled))
            for letter in range(variant['A']):
                after, trace = a.step(state, letter, variant)
                rafter, rtrace = a.step(relabelled, letter, variant)
                bs, bt = b.step(b.import_state(a.encode(relabelled)), letter, variant)
                assert bt == rtrace and b.export_state(bs) == a.encode(rafter)
                assert rtrace['face'] == sigma[trace['face']]
                assert rtrace['guard_bank_activation'] == trace['guard_bank_activation']
                assert rafter == (tuple(sigma[f] for f in after[0]), after[1], sigma[after[2]])
                assert a.in_C((after, rafter))
                counts['equivariance_ticks'] += 1
            if p != -1:
                wrong = (relabelled[0], h, p)
                if not a.in_C((state, wrong)) and any(a.step(wrong, letter, variant)[1]['face'] != sigma[a.step(state, letter, variant)[1]['face']] for letter in range(variant['A'])):
                    counts['incompatible_previous_face_witnesses'] += 1
    # Sentinel is explicit: only two absent registers are compatible.
    origin = a.reset(spec)
    assert a.in_C((origin, origin))
    assert not a.in_C((origin, (origin[0], (), 0)))
    for face in range(spec['N']):
        if face not in [0, 1]:
            try:
                b.inverse(b.reset(spec), face, spec)
            except ValueError:
                counts['inverse_rejections'] += 1
            else:
                raise AssertionError('invalid inverse face accepted')
    assert counts['incompatible_previous_face_witnesses'] > 0
    return counts, noncommuting


def exhaustive_oracle(spec):
    began, paths, ticks = time.monotonic(), 0, 0
    conflict_counts = {'0': 0, '3': 0}
    leaf_conflicts = {'0': 0, '3': 0}
    prefixes = list(a.words(spec['A'], 2))[-4:]
    for lp in prefixes:
        for rp in prefixes:
            left, _ = a.run(lp, spec)
            right, _ = a.run(rp, spec)
            for word in a.words(spec['A'], 10):
                _, lt = a.run(word, spec, left)
                _, rt = a.run(word, spec, right)
                bl, bt = b.run(tuple(lp) + tuple(word), spec)
                br, bu = b.run(tuple(rp) + tuple(word), spec)
                assert lt == bt[2:] and rt == bu[2:]
                assert a.encode(a.run(word, spec, left)[0]) == b.export_state(bl)
                assert a.encode(a.run(word, spec, right)[0]) == b.export_state(br)
                x, y = [t['face'] for t in lt], [t['face'] for t in rt]
                for burn in [0, 3]:
                    first = a.fixed_dictionary(x[burn:], y[burn:])
                    kernel = b.equality_kernel(x[burn:], y[burn:])
                    assert (first['first'] if first else None) == kernel
                    conflict_counts[str(burn)] += int(first is not None)
                    if len(word) == 10:
                        leaf_conflicts[str(burn)] += int(first is not None)
                paths += 1
                ticks += 2 * len(word)
    return {'prefix_pairs': 16, 'maximum_word_length': 10, 'includes_empty_word': True,
            'paths': paths, 'paired_physical_ticks': ticks, 'conflict_paths': conflict_counts,
            'length10_conflicts': leaf_conflicts, 'both_engines_and_both_tests_agree': True,
            'seconds': time.monotonic() - began}


def find_dropped_face_loop(graph):
    nodes, edges = graph['nodes'], graph['edges']
    adjacency = [[] for _ in nodes]
    for e in edges:
        adjacency[e['source']].append(e)

    def projected(node):
        return [(v['D'], v['h']) for v in nodes[node]['state']]

    for start in range(len(nodes)):
        if nodes[start]['C']:
            continue
        queue, visited = deque([(start, [])]), {start}
        while queue:
            u, walk = queue.popleft()
            if len(walk) == 8:
                continue
            for edge in adjacency[u]:
                v, path = edge['target'], walk + [edge]
                if v != start and projected(v) == projected(start) and not nodes[v]['C']:
                    seed, stem = build.root_path(graph, start)
                    return {'seed': seed, 'stem': stem, 'entry': start, 'target': v,
                            'cycle': [e['input'] for e in path],
                            'cycle_nodes': [e['source'] for e in path],
                            'outputs': [e['outputs'] for e in path],
                            'physical_permutation_order': 1, 'conflict': None,
                            'avoids_C_after_entry': True,
                            'entry_state': nodes[start]['state'], 'actual_end_state': nodes[v]['state']}
                if v not in visited and not nodes[v]['C']:
                    visited.add(v)
                    queue.append((v, path))
    raise AssertionError('no false projected-loop control found')


def barrier(spec, caps, directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    _, noncommuting = physical_controls(spec)
    cases = [('tiny_absorbing', dict(spec, guard=False), [()]),
             ('absorbing_rank', dict(spec, guard=False), [(0, 0), (0, 1)]),
             ('baseline_recurrent', spec, [(0, 0), (0, 1)]),
             ('bad_recurrent_control', noncommuting, [(0, 0), (0, 1), (1, 1)]),
             ('mixed_history_lengths', dict(spec, guard=False), [(), (0,), (0, 1)])]
    packets, receipts = {}, {}
    for name, law, prefixes in cases:
        graph, timing = build.construct(law, caps, prefixes)
        certificate = build.analyze(graph)
        build.write_packet(directory / name, graph, certificate)
        receipt = finalize.finish(directory / name, law, prefixes)
        receipts[name] = dict(receipt, timing=timing)
        packets[name] = (graph, certificate, law, prefixes)
    assert receipts['tiny_absorbing']['summary']['maximum_ticks_to_C'] == 0
    assert receipts['absorbing_rank']['summary']['maximum_ticks_to_C'] == 4
    assert receipts['bad_recurrent_control']['summary']['realized_tail_refuted']
    faults = []

    def reject(name, case, mutate):
        graph, certificate, law, prefixes = copy.deepcopy(packets[case])
        mutate(graph, certificate)
        target = directory / ('fault_' + name)
        build.write_packet(target, graph, certificate)  # hashes intentionally recomputed
        try:
            finalize.finish(target, law, prefixes)
        except (ValueError, KeyError, IndexError, TypeError) as error:
            faults.append({'name': name, 'rehashed': True, 'rejected': True, 'reason': str(error)})
        else:
            raise AssertionError('semantic fault accepted: ' + name)

    reject('altered_transition', 'baseline_recurrent', lambda g, c: g['edges'][0].update(target=(g['edges'][0]['target'] + 1) % len(g['nodes'])))
    reject('altered_output', 'baseline_recurrent', lambda g, c: g['edges'][0]['outputs'].__setitem__(0, 5))
    reject('false_reachability', 'baseline_recurrent', lambda g, c: g['seeds'][0].update(node=2))
    def reverse_map(graph, certificate):
        node = next(n for n in graph['nodes'] if any(n['raw_map'][n['raw_map'][i]] != i for i in range(3)))
        node['raw_map'] = [node['raw_map'].index(i) for i in range(3)]
    reject('wrong_map_direction', 'bad_recurrent_control', reverse_map)
    reject('missing_node', 'baseline_recurrent', lambda g, c: g['nodes'].pop())
    reject('duplicate_node', 'baseline_recurrent', lambda g, c: g['nodes'].append(copy.deepcopy(g['nodes'][0])))
    reject('duplicate_physical_state', 'baseline_recurrent', lambda g, c: g['nodes'][1].update(state=copy.deepcopy(g['nodes'][0]['state'])))
    reject('missing_edge', 'baseline_recurrent', lambda g, c: g['edges'].pop())
    reject('duplicate_edge', 'baseline_recurrent', lambda g, c: g['edges'].__setitem__(1, copy.deepcopy(g['edges'][0])))
    reject('false_lasso_word', 'bad_recurrent_control', lambda g, c: c['lasso']['cycle'].__setitem__(0, 1 - c['lasso']['cycle'][0]))
    reject('false_lasso_reachability', 'bad_recurrent_control', lambda g, c: c['lasso'].update(stem=[]))
    reject('false_conflict', 'bad_recurrent_control', lambda g, c: c['lasso']['conflict'].update(earlier=c['lasso']['conflict']['first']))
    reject('false_rank', 'absorbing_rank', lambda g, c: c['ranks'].__setitem__(next(i for i, r in enumerate(c['ranks']) if r == 4), 3))
    reject('false_SCC', 'baseline_recurrent', lambda g, c: c['nonC_components'].pop())
    reject('false_SCC_output_map', 'baseline_recurrent', lambda g, c: c['cyclic_component_maps'][0]['bijection'].reverse())
    reject('false_uniform_conclusion', 'baseline_recurrent', lambda g, c: c['summary'].update(uniform_C_entrance=True))
    reject('unlifted_quotient_cycle', 'baseline_recurrent', lambda g, c: c['lasso'].update(physical_permutation_order=2))
    reject('false_parent_proof', 'baseline_recurrent', lambda g, c: g['parents'][-1].update(parent=len(g['nodes']) - 1))
    # A physically closed component with extra face relabelling is valid locally,
    # but unreachable from every specified identity reset prefix. It must be rejected.
    def add_unreachable(graph, certificate):
        other = copy.deepcopy(graph)
        offset = len(graph['nodes'])
        for node in other['nodes']:
            node['id'] += offset
            for value in node['state']:
                value['D'] = [(f + 1) % spec['N'] for f in value['D']]
                if value['last'] != -1:
                    value['last'] = (value['last'] + 1) % spec['N']
            node['raw_map'] = verify.raw_map(node['state'])
        for edge in other['edges']:
            edge['source'] += offset
            edge['target'] += offset
            edge['outputs'] = [(f + 1) % spec['N'] for f in edge['outputs']]
        graph['nodes'] += other['nodes']
        graph['edges'] += other['edges']
        graph['parents'] += copy.deepcopy(other['parents'])
    reject('unreachable_cycle', 'baseline_recurrent', add_unreachable)
    false_loop = find_dropped_face_loop(packets['baseline_recurrent'][0])
    (directory / 'FALSE_DROPPED_FACE_LOOP.json').write_text(json.dumps(false_loop, indent=2) + '\n')
    reject('dropped_previous_face_loop', 'baseline_recurrent', lambda g, c: c.update(lasso={k: v for k, v in false_loop.items() if k not in ['target', 'entry_state', 'actual_end_state']}))
    return {'cases': receipts, 'faults': faults, 'false_loop_control': false_loop,
            'semantic_faults_rejected': len(faults), 'all_rehashed': True}
