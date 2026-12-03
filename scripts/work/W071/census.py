"""Count minimum-state partitions up to a renaming of states at each residue."""

from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import time

from reversible import eliminate
from screen import RESULT, load_bodies, shallow_words
from verify import check_certificate, comparisons, graph_from_prefixes, literal_machine, signed_components

OUTPUT = Path(RESULT).with_name('census.json')


def mod2(n):
    return bin(n).count('1') % 2


def fixed_nodes(residues, conflicts):
    first = {}
    for i, residue in enumerate(residues):
        first.setdefault(residue, i)
    split = {residues[u] for u, _ in conflicts}
    return set(first.values()) | {i for i, residue in enumerate(residues) if residue not in split}


def forbidden_events(components, colors, implications):
    def equation(u, v, parity):
        left = 0 if components[u] is None else 1 << components[u]
        right = 0 if components[v] is None else 1 << components[v]
        return left ^ right, colors[u] ^ colors[v] ^ parity

    events = set()
    for u, v, x, y in implications:
        equal = equation(u, v, 0)
        different = equation(x, y, 1)
        if (0, 1) in (equal, different):
            continue
        if equal[0] == different[0] and equal[1] != different[1]:
            continue
        event = tuple(sorted({equal, different} - {(0, 0)}))
        events.add(event)
    return sorted(events)


def factors(variable_count, events):
    # Each forbidden event couples all variables used by either affine equation.
    links = [set() for _ in range(variable_count)]
    support = []
    for event in events:
        symbols = [i for i in range(variable_count) if any(mask & (1 << i) for mask, _ in event)]
        support.append(symbols)
        for u in symbols:
            links[u].update(symbols)
    seen = set()
    for u in range(variable_count):
        if u in seen:
            continue
        stack = [u]
        connected = {u}
        while stack:
            v = stack.pop()
            unseen = links[v] - connected
            connected.update(unseen)
            stack.extend(unseen)
        seen.update(connected)
        events_here = [event for event, symbols in zip(events, support) if symbols[0] in connected]
        yield sorted(connected), events_here


def enumerate_factor(symbols, events, weights, deadline):
    if len(symbols) > 20 or len(events) > 20:
        raise TimeoutError('factor cap')
    local = [tuple((sum(1 << i for i, u in enumerate(symbols) if mask & (1 << u)), parity)
                   for mask, parity in event) for event in events]
    counts = 0
    low = high = None
    for mask in range(1 << len(symbols)):
        if time.monotonic() >= deadline:
            raise TimeoutError('certificate deadline')
        if any(all(mod2(mask & term) == parity for term, parity in event) for event in local):
            continue
        counts += 1
        score = sum(weights[u] for i, u in enumerate(symbols) if mask & (1 << i))
        value = (score, mask)
        low = value if low is None else min(low, value)
        high = value if high is None else max(high, value)

    alternate = 0
    for subset in range(1 << len(local)):
        if time.monotonic() >= deadline:
            raise TimeoutError('certificate deadline')
        eqs = [row for i, event in enumerate(local) if subset & (1 << i) for row in event]
        row = eliminate(eqs, len(symbols))
        if row['status'] == 'SAT':
            sign = -1 if mod2(subset) else 1
            alternate += sign * (1 << row['free_bits'])
    assert counts == alternate
    return counts, low, high


def census(graph, deadline):
    _, residues, _ = graph
    bad, match = comparisons(graph)
    pins = fixed_nodes(residues, bad)
    zero = len(residues)
    signed = [(u, v, 1) for u, v in bad] + [(u, zero, 0) for u in pins]
    parity = signed_components(zero + 1, signed)
    if parity is None:
        return {'status': 'EXACT', 'count': '0'}
    component, colors = parity
    free = {}
    local = []
    baseline = []
    for u in range(zero):
        if component[u] == component[zero]:
            local.append(None)
            baseline.append(colors[u] ^ colors[zero])
        else:
            local.append(free.setdefault(component[u], len(free)))
            baseline.append(colors[u])
    events = forbidden_events(local, baseline, match)
    if () in events:
        return {'status': 'EXACT', 'count': '0'}
    weights = defaultdict(int)
    for variable, value in zip(local, baseline):
        if variable is not None:
            weights[variable] += 1 if value == 0 else -1
    count = 1
    min_state, max_state = [0] * len(free), [0] * len(free)
    factors_found = []
    for symbols, constraints in factors(len(free), events):
        n, low, high = enumerate_factor(symbols, constraints, weights, deadline)
        if n == 0:
            return {'status': 'EXACT', 'count': '0'}
        count *= n
        _, low_mask = low
        _, high_mask = high
        for i, u in enumerate(symbols):
            min_state[u] = (low_mask >> i) & 1
            max_state[u] = (high_mask >> i) & 1
        factors_found.append({'variables': len(symbols), 'events': len(constraints), 'count': n})

    def expand(assignment):
        return ''.join(str(base ^ (assignment[u] if u is not None else 0)) for u, base in zip(local, baseline))

    minimum, maximum = expand(min_state), expand(max_state)
    return {'status': 'EXACT', 'count': str(count), 'independent_parity_bits': len(free),
            'fixed_nodes': len(pins), 'factors': factors_found,
            'min_ones': minimum.count('1'), 'max_ones': maximum.count('1'),
            'different_nodes': sum(a != b for a, b in zip(minimum, maximum)),
            'min_ones_witness': minimum, 'max_ones_witness': maximum}


def oracle(words, bias, modulus, counts, deadline):
    graph = graph_from_prefixes(words, bias, modulus)
    _, residues, _ = graph
    bad, _ = comparisons(graph)
    pins = fixed_nodes(residues, bad)
    allowed = 0
    smallest, largest = len(residues), 0
    for bits in product(range(2), repeat=len(residues)):
        counts['assignments'] += 1
        if not any(bits[u] for u in pins) and literal_machine(graph, bits)[0]:
            allowed += 1
            smallest = min(smallest, sum(bits))
            largest = max(largest, sum(bits))
    result = census(graph, deadline)
    assert int(result['count']) == allowed
    if allowed:
        assert (result['min_ones'], result['max_ones']) == (smallest, largest)
    counts['positive' if allowed else 'empty'] += 1


def controls(deadline):
    counts = Counter()
    for words in shallow_words():
        for bias in range(3):
            oracle(words, bias, 3, counts, deadline)
            counts['shallow_cases'] += 1
    tight = json.loads(OUTPUT.with_name('tightness.json').read_text())
    for cases in tight['controls']['enumerated'].values():
        for case in cases:
            oracle(case['words'], case['bias'], 5, counts, deadline)
            counts['deeper_cases'] += 1
    return dict(counts)


def main():
    started = time.monotonic()
    deadline = started + 180
    checked = controls(deadline)
    tight = json.loads(OUTPUT.with_name('tightness.json').read_text())
    global_min = min(r['min_bounds'][0] for r in tight['bound_rows'])
    assert all(r['min_bounds'][0] == r['min_bounds'][1] for r in tight['bound_rows'])
    words = load_bodies()
    output = []
    for row in tight['bound_rows']:
        if row['min_bounds'][0] != global_min:
            continue
        bias = row['bias']
        graph = graph_from_prefixes(words, bias, 101)
        _, residues, _ = graph
        bad, _ = comparisons(graph)
        assert len(set(residues)) + len({residues[u] for u, _ in bad}) == global_min
        try:
            result = census(graph, deadline)
        except TimeoutError as error:
            output.append({'bias': bias, 'status': 'UNKNOWN', 'reason': str(error)})
            continue
        assert int(result['count']) > 0
        for key in ('min_ones_witness', 'max_ones_witness'):
            bits = result[key]
            assert all(bits[u] == '0' for u in fixed_nodes(residues, bad))
            check_certificate(words, bias, 101, {'status': 'SAT', 'bits': bits, 'states': global_min})
        output.append(dict(result, bias=bias))
    receipt = {'seconds': time.monotonic() - started, 'controls': checked, 'global_min': global_min, 'rows': output}
    with OUTPUT.open('x') as out:
        out.write(json.dumps(receipt, separators=(',', ':')) + '\n')
    for row in output:
        print({k: v for k, v in row.items() if not k.endswith('witness') and k != 'factors'})
        print(Counter((f['variables'], f['events'], f['count']) for f in row.get('factors', ())))


if __name__ == '__main__':
    main()
