"""Independent window/backtracking, full DAG traversal and physical replay."""
import json
import math
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path


def constraints(target, k, timing, prefix):
    n = len(target)
    forbidden = set(range(1, min(prefix, n)+1))
    reasons = {i: 'copied-prefix' for i in forbidden}
    windows = []
    for t, eq in enumerate(target, 1):
        end = t if timing == 'updated' else t-1
        w = set(range(max(1, end-k+1), end+1))
        windows.append(w)
        if eq:
            forbidden |= w
            for i in w:
                reasons[i] = f'equality-output-{t}'
    clauses = []
    certificate = None
    for t, (eq, w) in enumerate(zip(target, windows), 1):
        if not eq:
            allowed = w-forbidden
            clauses.append(frozenset(allowed))
            if not allowed and certificate is None:
                certificate = {'kind': 'empty-inequality-window', 'output_position': t,
                               'window': sorted(w),
                               'forbidden_reasons': {str(i): reasons[i] for i in sorted(w)}}
    variables = frozenset(range(1, n+1))-forbidden
    return variables, tuple(sorted(set(clauses), key=lambda z: tuple(sorted(z)))), certificate


def independent_counts(target, k, timing, prefix):
    n = len(target)
    variables, clauses, cert = constraints(target, k, timing, prefix)

    @lru_cache(None)
    def search(vs, cs):
        if frozenset() in cs:
            return ()
        if not cs:
            return tuple(math.comb(len(vs), e) for e in range(len(vs)+1))
        # Branch on a variable in the shortest unsatisfied positive clause.
        v = min(min(cs, key=lambda z: (len(z), tuple(sorted(z)))))
        rest = vs-{v}
        zero_cs = tuple(sorted(set(c-{v} for c in cs), key=lambda z: tuple(sorted(z))))
        one_cs = tuple(c for c in cs if v not in c)
        p0 = search(rest, zero_cs)
        p1 = search(rest, one_cs)
        out = [0]*max(len(p0), len(p1)+1)
        for e, c in enumerate(p0):
            out[e] += c
        for e, c in enumerate(p1):
            out[e+1] += c
        while out and out[-1] == 0:
            out.pop()
        return tuple(out)

    p = list(search(variables, clauses))
    p += [0]*(n+1-len(p))
    incidence = []
    for v in range(1, n+1):
        if v not in variables:
            incidence.append(0)
        else:
            after = tuple(c for c in clauses if v not in c)
            incidence.append(sum(search(variables-{v}, after)))
    return {'polynomial': p, 'total': sum(p), 'edit_incidence': incidence,
            'certificate': cert, 'backtrack_states': search.cache_info().currsize}


def window_outputs(bits, k, timing):
    result = []
    for t in range(len(bits)):
        end = t+1 if timing == 'updated' else t
        result.append(all(x == 0 for x in bits[max(0,end-k):end]))
    return result


def dag_traversal(d, target, k, timing, prefix):
    n = len(target)
    assert d['n'] == n and d['k'] == k and d['timing'] == timing
    assert d['prefix'] == prefix and d['target'] == target and d['root'] == '0:0:0'
    layers = [{'0:0:0'}]
    expected_edges = {}
    # Decode the memory to a list and physically shift the list of relation bits.
    for t in range(n):
        next_layer = set()
        for key in layers[-1]:
            tt, memory, edits = map(int, key.split(':'))
            assert tt == t and 0 <= memory < 2**k
            state = [int(x) for x in f'{memory:0{k}b}']
            arcs = []
            for bit in range(1 if t < prefix else 2):
                shifted = state[1:]+[bit]
                observed = all(v == 0 for v in (shifted if timing == 'updated' else state))
                if observed == target[t]:
                    newmem = int(''.join(map(str, shifted)), 2)
                    child = f'{t+1}:{newmem}:{edits+bit}'
                    arcs.append([bit, child])
                    next_layer.add(child)
            expected_edges[key] = arcs
        layers.append(next_layer)
    for key in layers[-1]:
        expected_edges[key] = []
    assert len(d['forward_layers']) == n+1
    assert all(len(got) == len(set(got)) and set(got) == want
               for got, want in zip(d['forward_layers'], layers))
    assert d['forward_edges'] == expected_edges

    @lru_cache(None)
    def visit(key):
        t, _, edits = map(int, key.split(':'))
        if t == n:
            return {edits: 1}, (0,)*n
        p, counts = Counter(), [0]*n
        for bit, child in expected_edges[key]:
            q, inc = visit(child)
            p.update(q)
            for j, c in enumerate(inc):
                counts[j] += c
            counts[t] += bit*sum(q.values())
        return dict(p), tuple(counts)

    p, incidence = visit('0:0:0')
    live = {key for layer in layers for key in layer if sum(visit(key)[0].values())}
    expected_live = {key: [[bit, child] for bit, child in expected_edges[key] if child in live]
                     for key in live}
    assert d['accepting'] == expected_live
    polynomial = [p.get(i, 0) for i in range(n+1)]
    empty = next((t for t, layer in enumerate(layers) if not layer), None)
    return {'polynomial': polynomial, 'edit_incidence': list(incidence),
            'empty_frontier': empty, 'visited_nodes': visit.cache_info().currsize}


def decode_label(y, a, k):
    assert type(y) is int and 0 <= y < a**k
    digits = [0]*k
    for j in range(k-1, -1, -1):
        y, digits[j] = divmod(y, a)
    return digits


def witness_check(w, target, k, timing, prefix):
    a, n = w['A'], len(target)
    assert a in [2, 3]
    initial, left, right, bits = w['initial'], w['left'], w['right'], w['edits']
    assert len(initial) == k and len(left) == len(right) == len(bits) == n
    assert all(type(v) is int and 0 <= v < a for v in initial+left+right)
    assert bits == [int(x != y) for x, y in zip(left, right)]
    assert all(x == 0 for x in bits[:prefix])
    outputs = []
    for side in ['left', 'right']:
        text = w[side]
        state, result, trace = initial[:], [], []
        for t, value in enumerate(text, 1):
            before = state[:]
            state.pop(0)
            state.append(value)
            emitted = before if timing == 'old' else state
            y = sum(v*a**j for j, v in enumerate(reversed(emitted)))
            trace.append({'position': t, 'before': before, 'input': value,
                          'after': state[:], 'label': y})
            result.append(y)
        assert result == w[side+'_outputs'] and trace == w[side+'_trace']
        assert state == w[side+'_final']
        assert decode_label(w[side+'_flush_label'], a, k) == state
        if timing == 'updated':
            recovered = [decode_label(y, a, k)[-1] for y in result]
        elif result:
            recovered = [decode_label(y, a, k)[-1] for y in result[1:]] + [state[-1]]
            # Flush-only and final-state-only routes agree.
            assert recovered[-1] == decode_label(w[side+'_flush_label'], a, k)[-1]
        else:
            recovered = []
        assert recovered == text
        outputs.append(result)
    assert [x == y for x, y in zip(*outputs)] == target
    assert window_outputs(bits, k, timing) == target
    return sum(bits)


def validate_dataset(directory, targets):
    root = Path(directory)
    rows = json.loads((root/'CELLS.json').read_text())
    expected = {(name, k, timing): (target, prefix)
                for name, target, prefix in targets for k in range(1,7)
                for timing in ['updated', 'old']}
    assert len(rows) == len(expected)
    seen, receipts = set(), []
    for row in rows:
        name = row['id'].rsplit('_k', 1)[0]
        key = name, row['k'], row['timing']
        assert key in expected and key not in seen
        seen.add(key)
        target, prefix = expected[key]
        k, timing = row['k'], row['timing']
        assert row['n'] == len(target) and row['prefix'] == prefix and row['target'] == target
        assert row['id'] == f'{name}_k{k}_{timing}'
        d = json.loads((root/(row['id']+'.dag.json')).read_text())
        route1 = dag_traversal(d, target, k, timing, prefix)
        route2 = independent_counts(target, k, timing, prefix)
        for field in ['polynomial', 'edit_incidence']:
            assert row[field] == route1[field] == route2[field], (key, field)
        poly, total = route2['polynomial'], route2['total']
        assert row['total'] == total and row['status'] == ('FEASIBLE' if total else 'IMPOSSIBLE')
        assert row['empty_frontier'] == route1['empty_frontier']
        assert row['dag_nodes'] == len(d['accepting'])
        assert row['dag_edges'] == sum(map(len, d['accepting'].values()))
        inc = route2['edit_incidence']
        assert row['forced_edits'] == ([i+1 for i,c in enumerate(inc) if c == total] if total else [])
        assert row['optional_edits'] == [i+1 for i,c in enumerate(inc) if 0 < c < total]
        assert row['forced_agreements'] == ([i+1 for i,c in enumerate(inc) if c == 0] if total else [])
        degrees = [e for e,c in enumerate(poly) if c]
        assert row['minimum_edits'] == (min(degrees) if total else None)
        assert row['maximum_edits'] == (max(degrees) if total else None)
        assert len(set(row['witness_files'])) == len(row['witness_files'])
        witnessed = set()
        for fn in row['witness_files']:
            assert Path(fn).name == fn and fn.startswith(row['id']+'.witness')
            packet = json.loads((root/fn).read_text())
            assert [w['A'] for w in packet] == [2,3]
            assert packet[0]['edits'] == packet[1]['edits']
            for w in packet:
                witnessed.add(witness_check(w, target, k, timing, prefix))
        assert witnessed == (set([min(degrees), max(degrees)]) if total else set())
        cert = json.loads((root/(row['id']+'.certificate.json')).read_text())
        assert cert == route2['certificate']
        if total == 0:
            assert cert is not None, 'empty language needs direct checked contradiction'
        free = max(0, len(target)-prefix)
        for a in [2,3]:
            legal = sum(c*(a-1)**e for e,c in enumerate(poly))
            assert row['right_string_counts'][str(a)] == legal
            assert row['iid_uniform_right_probabilities'][str(a)] == str(Fraction(legal, a**free))
        assert row['uniform_edit_mask_probability'] == str(Fraction(total, 2**free))
        receipts.append({'id': row['id'], 'status': 'PASS', 'dag_recursive_nodes': route1['visited_nodes'],
                         'backtrack_states': route2['backtrack_states'],
                         'contradiction': cert, 'witness_degrees': sorted(witnessed)})
    assert seen == set(expected)
    return receipts
