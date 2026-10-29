"""Frozen primary automaton, physical register and exact artifacts. No Eye inputs."""
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

KS = list(range(1, 7))
TIMINGS = ['updated', 'old']
PREFIX = 24
TARGET = [True]*24 + [False]*4 + [True]*4 + [False]*4 + [True]*13
SEED = 281000000


def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')


def node(t, m, e):
    return f'{t}:{m}:{e}'


def parse(s):
    return tuple(map(int, s.split(':')))


def dag(target, k, timing, prefix):
    n = len(target)
    layers = [{node(0, 0, 0)}]
    edges = {}
    for t in range(n):
        after = set()
        for s in sorted(layers[-1], key=parse):
            _, m, e = parse(s)
            edges[s] = []
            for x in ([0] if t < prefix else [0, 1]):
                mm = ((m << 1) | x) & ((1 << k)-1)
                eq = (mm if timing == 'updated' else m) == 0
                if eq == target[t]:
                    v = node(t+1, mm, e+x)
                    edges[s].append([x, v])
                    after.add(v)
        layers.append(after)
    for s in layers[-1]:
        edges[s] = []
    live = set(layers[-1])
    for layer in reversed(layers[:-1]):
        for s in layer:
            if any(v in live for _, v in edges[s]):
                live.add(s)
    accepting = {s: [[x, v] for x, v in edges[s] if v in live]
                 for s in sorted(live, key=parse)}
    return {'n': n, 'k': k, 'timing': timing, 'prefix': prefix,
            'target': target, 'root': node(0, 0, 0),
            'forward_layers': [sorted(z, key=parse) for z in layers],
            'forward_edges': edges, 'accepting': accepting}


def summarize(d):
    n = d['n']
    g = d['accepting']
    root = d['root']
    poly = [0]*(n+1)
    incidence = [0]*n
    if root not in g:
        empty = next(i for i, layer in enumerate(d['forward_layers']) if not layer)
        return {'status': 'IMPOSSIBLE', 'total': 0, 'polynomial': poly,
                'minimum_edits': None, 'maximum_edits': None,
                'forced_edits': [], 'optional_edits': [], 'forced_agreements': [],
                'edit_incidence': incidence, 'witnesses': [],
                'empty_frontier': empty}
    counts = {root: 1}
    suffix = {}
    for s in sorted(g, key=parse, reverse=True):
        t, _, e = parse(s)
        suffix[s] = 1 if t == n else sum(suffix[v] for _, v in g[s])
    for s in sorted(g, key=parse):
        t, _, e = parse(s)
        if t == n:
            poly[e] += counts[s]
        else:
            for x, v in g[s]:
                counts[v] = counts.get(v, 0) + counts[s]
                incidence[t] += x * counts[s] * suffix[v]
    total = sum(poly)
    degrees = [i for i, c in enumerate(poly) if c]
    witnesses = []
    for goal in sorted(set([min(degrees), max(degrees)])):
        reachable = set(s for s in g if parse(s)[0] == n and parse(s)[2] == goal)
        for s in sorted(g, key=parse, reverse=True):
            if any(v in reachable for _, v in g[s]):
                reachable.add(s)
        s, bits = root, []
        while parse(s)[0] < n:
            x, s = next((x, v) for x, v in g[s] if v in reachable)
            bits.append(x)
        witnesses.append(bits)
    return {'status': 'FEASIBLE', 'total': total, 'polynomial': poly,
            'minimum_edits': min(degrees), 'maximum_edits': max(degrees),
            'forced_edits': [i+1 for i, c in enumerate(incidence) if c == total],
            'optional_edits': [i+1 for i, c in enumerate(incidence) if 0 < c < total],
            'forced_agreements': [i+1 for i, c in enumerate(incidence) if c == 0],
            'edit_incidence': incidence, 'witnesses': witnesses,
            'empty_frontier': None}


def label(state, a):
    value = 0
    for x in state:
        value = a*value+x
    return value


def unlabel(value, a, k):
    if not 0 <= value < a**k:
        raise ValueError('invalid tuple label')
    digits = []
    for _ in range(k):
        digits.append(value % a)
        value //= a
    return list(reversed(digits))


def encode(text, initial, a, timing):
    state = list(initial)
    outputs, trace = [], []
    for t, x in enumerate(text, 1):
        before = state[:]
        state = state[1:] + [x]
        out = label(state if timing == 'updated' else before, a)
        outputs.append(out)
        trace.append({'position': t, 'before': before, 'input': x,
                      'after': state[:], 'label': out})
    return outputs, state, trace


def decode(outputs, initial, a, timing, final=None, flush=None):
    k = len(initial)
    if not outputs:
        if final is not None and final != initial:
            raise ValueError('empty final state')
        return []
    tuples = [unlabel(y, a, k) for y in outputs]
    if timing == 'updated':
        text = [q[-1] for q in tuples]
    else:
        if flush is not None:
            f = unlabel(flush, a, k)
            if final is not None and f != final:
                raise ValueError('flush/final conflict')
            final = f
        if final is None:
            raise ValueError('OLD final symbol requires final state or flush')
        text = [q[-1] for q in tuples[1:]] + [final[-1]]
    check, ending, _ = encode(text, initial, a, timing)
    if check != outputs or (final is not None and final != ending):
        raise ValueError('nonphysical emission or final state')
    return text


def physical_witness(bits, k, timing, a):
    # Deterministic varied left letters; differing value is a legal +1, not a fit.
    initial = [(j+1) % a for j in range(k)]
    left = [(t*t+2*t+1) % a for t in range(len(bits))]
    right = [(v+b) % a for v, b in zip(left, bits)]
    lo, lf, lt = encode(left, initial, a, timing)
    ro, rf, rt = encode(right, initial, a, timing)
    assert decode(lo, initial, a, timing, final=lf) == left
    assert decode(ro, initial, a, timing, flush=label(rf, a)) == right
    return {'A': a, 'initial': initial, 'left': left, 'right': right,
            'edits': bits, 'left_outputs': lo, 'right_outputs': ro,
            'left_final': lf, 'right_final': rf,
            'left_flush_label': label(lf, a), 'right_flush_label': label(rf, a),
            'left_trace': lt, 'right_trace': rt}


def cell(target, k, timing, prefix):
    d = dag(target, k, timing, prefix)
    s = summarize(d)
    free = max(0, len(target)-prefix)
    s.update({'k': k, 'timing': timing, 'n': len(target), 'prefix': prefix,
              'target': target, 'dag_nodes': len(d['accepting']),
              'dag_edges': sum(map(len, d['accepting'].values()))})
    s['right_string_counts'] = {str(a): sum(c*(a-1)**e for e, c in enumerate(s['polynomial']))
                                for a in [2, 3]}
    s['iid_uniform_right_probabilities'] = {
        str(a): str(Fraction(s['right_string_counts'][str(a)], a**free)) for a in [2, 3]}
    s['uniform_edit_mask_probability'] = str(Fraction(s['total'], 2**free))
    return d, s


def artificial_targets():
    patterns = [[], [25], [25,26,27,28,33,34,35,36], [25,31,37,43,49]]
    out = []
    for i, edits in enumerate(patterns):
        b = [int(t in edits) for t in range(1, 50)]
        target = [not any(b[max(0,t-2):t+1]) for t in range(49)]
        out.append((f'artificial_{i}', target, 24))
    out.append(('artificial_impossible', [False]+[True]*48, 24))
    return out


def export_dataset(directory, targets):
    root = Path(directory)
    root.mkdir(parents=True, exist_ok=False)
    rows = []
    for name, target, prefix in targets:
        for k in KS:
            for timing in TIMINGS:
                d, s = cell(target, k, timing, prefix)
                key = f'{name}_k{k}_{timing}'
                s['id'] = key
                dump(root/(key+'.dag.json'), d)
                s['witness_files'] = []
                for i, bits in enumerate(s.pop('witnesses')):
                    fn = f'{key}.witness{i}.json'
                    dump(root/fn, [physical_witness(bits, k, timing, a) for a in [2, 3]])
                    s['witness_files'].append(fn)
                rows.append(s)
    dump(root/'CELLS.json', rows)
    return rows
