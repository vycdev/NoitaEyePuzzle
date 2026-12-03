"""Compare the shared-flip extra-state cost with two matched shuffle laws."""

from collections import Counter, defaultdict
from itertools import product
import json
import random
import time

from classes import reduced
from joint import (CPU_BUDGET, OUT, build_constraints, csv_bodies, eliminate, expand_low_pivots,
                   load_bodies, low_pivots, save, shallow_words, trie)
from nulls import draw, lcp_profile, no_double


def prefix_terms(nodes):
    depth, total, masks = [0], [0], [0]
    for node in nodes[1:]:
        parent, c = node['parent'], node['incoming']
        depth.append(depth[parent] + 1)
        total.append((total[parent] + c) % 101)
        masks.append(masks[parent] ^ (1 << c))
    return depth, total, masks


def menu(nodes, depth, total):
    arrivals = defaultdict(list)
    departures = defaultdict(list)
    for u, node in enumerate(nodes):
        if node['incoming'] is not None:
            arrivals[node['incoming']].append(u)
        for c in node['children']:
            departures[c].append(u)
    by_bias = [set() for _ in range(101)]
    always = set()
    inverse = [0] + [pow(x, -1, 101) for x in range(1, 101)]
    for glyph, arrived in arrivals.items():
        for u in arrived:
            for v in departures[glyph]:
                assert u != v
                gap = (depth[u] - depth[v]) % 101
                difference = (total[u] - total[v]) % 101
                if gap:
                    by_bias[difference * inverse[gap] % 101].add((min(u, v), max(u, v)))
                elif not difference:
                    always.add((min(u, v), max(u, v)))
    bounds = []
    for bias, ambiguous in enumerate(by_bias):
        pairs = ambiguous | always
        residues = [(value - d * bias) % 101 for value, d in zip(total, depth)]
        split = {residues[u] for u, _ in pairs}
        bounds.append((len(set(residues)) + len(split), bias, residues, pairs))
    return bounds


def groups_of_ties(residues, pairs, masks):
    split = {residues[u] for u, _ in pairs}
    first = {}
    groups = defaultdict(set)
    for u, r in enumerate(residues):
        if r not in split:
            v = first.setdefault(r, u)
            groups[r].add(masks[u] ^ masks[v])
    return list(groups.values())


def truth_minimum(groups, free):
    n = 1 << len(free)
    full = (1 << n) - 1
    columns = {}
    for i, bit in enumerate(free):
        run = 1 << i
        pattern = (1 << run) - 1
        columns[bit] = sum(pattern << offset for offset in range(run, n, 2 * run))
    truth = {(0, 0): 0, (0, 1): full}
    planes = []
    for terms in groups:
        split = 0
        for form in terms:
            if form not in truth:
                mask, value = form
                characteristic = full if value else 0
                while mask:
                    bit = mask & -mask
                    characteristic ^= columns[bit]
                    mask ^= bit
                truth[form] = characteristic
            split |= truth[form]
        carry = split
        for i in range(len(planes)):
            previous = planes[i]
            planes[i] ^= carry
            carry &= previous
            if not carry:
                break
        if carry:
            planes.append(carry)
    eligible = full
    minimum = 0
    for i, plane in reversed(list(enumerate(planes))):
        smaller = eligible & ~plane
        if smaller:
            eligible = smaller
        else:
            minimum |= 1 << i
    return minimum


def costs(residues, pairs, masks, columns, seed, direct=False):
    rows = [(masks[u] ^ masks[v], 1) for u, v in sorted(pairs)]
    basis = low_pivots(rows)
    if basis is None:
        proof = eliminate(rows, columns)
        lhs = rhs = 0
        for i in proof['xor_rows']:
            lhs ^= rows[i][0]
            rhs ^= rows[i][1]
        assert not lhs and rhs == 1
        return {'lower': 'inf', 'upper': 'inf', 'free': None}
    raw = groups_of_ties(residues, pairs, masks)
    groups = [{reduced(mask, 0, basis, preserve_free=True) for mask in ties} for ties in raw]
    free = [1 << i for i in range(columns) if (1 << i) not in basis]
    if len(free) <= 12:
        exact = truth_minimum(groups, free)
        if direct:
            brute = len(raw)
            for bits in product((0, 1), repeat=len(free)):
                value = expand_low_pivots(basis, sum(column for column, bit in zip(free, bits) if bit))
                assert all(bin(value & mask).count('1') % 2 == required for mask, required in rows)
                cost = sum(any(bin(value & mask).count('1') % 2 for mask in ties) for ties in raw)
                brute = min(brute, cost)
            assert exact == brute
        return {'lower': exact, 'upper': exact, 'free': len(free)}
    lower = sum(low_pivots(sorted(terms)) is None for terms in groups)
    rng = random.Random(seed)
    upper = len(raw)
    for _ in range(64):
        value = sum(bit for bit in free if rng.randrange(2))
        cost = sum(any((bin(value & mask).count('1') + sign) % 2 for mask, sign in forms) for forms in groups)
        upper = min(upper, cost)
        if upper == lower:
            break
    assert lower <= upper
    return {'lower': lower, 'upper': upper, 'free': len(free)}


def tiny():
    checks = Counter()
    for words in shallow_words():
        nodes = trie(words)
        _, _, masks = prefix_terms(nodes)
        for bias in range(3):
            residues, pairs, _, _ = build_constraints(nodes, bias, 3)
            outcome = costs(residues, pairs, masks, 3, 0, direct=True)
            checks['bias_cases'] += 1
            checks['inconsistent'] += outcome['lower'] == 'inf'
    return dict(checks)


def screen(words, seed, deep_audit=False):
    nodes = trie(words)
    depth, total, masks = prefix_terms(nodes)
    bounds = menu(nodes, depth, total)
    if deep_audit:
        for cap, bias, residues, pairs in bounds:
            other, bad, _, split = build_constraints(nodes, bias, 101)
            assert residues == other and pairs == set(bad) and cap == len(set(other)) + split
    minimum = min(row[0] for row in bounds)
    costs_at_min = []
    for cap, bias, residues, pairs in bounds:
        if cap == minimum:
            result = costs(residues, pairs, masks, 83, seed + bias, direct=deep_audit)
            costs_at_min.append(dict(result, bias=bias))
    finite = [r for r in costs_at_min if r['lower'] != 'inf']
    if finite:
        lo = min(r['lower'] for r in finite)
        hi = min(r['upper'] for r in finite)
    else:
        lo = hi = 'inf'
    return {'minimum_pair_bound': minimum, 'by_bias': costs_at_min, 'lower': lo, 'upper': hi}


def main():
    start = time.process_time()
    checks = tiny()
    prior = ('screen', 'frontier', 'local', 'grouped', 'classes', 'occupancy', 'boundary')
    already = sum(json.loads((OUT / (name + '.json')).read_text())['cpu_seconds'] for name in prior)
    deadline = start + min(480, CPU_BUDGET - already - 260)
    words = csv_bodies()
    assert words == load_bodies()
    eye = screen(words, 0, deep_audit=True)
    assert (eye['minimum_pair_bound'], eye['lower'], eye['upper']) == (141, 54, 54)
    cuts = [25, 25, 25, 6, 10, 6, 21, 21]
    summary = {}
    for arm, base in [('label', 985000), ('suffix', 985200)]:
        rows = []
        audit_set = set()
        audited_tail = 0
        for i in range(199):
            if time.process_time() >= deadline:
                break
            seed = base + i
            packet, attempts = draw(arm, seed, words, cuts)
            if packet is None:
                rows.append({'seed': seed, 'attempts': attempts, 'status': 'UNKNOWN'})
                continue
            assert lcp_profile(packet) == lcp_profile(words)
            assert all(no_double(word) for word in packet)
            if arm == 'suffix':
                assert all(Counter(a) == Counter(b) and a[:n] == b[:n] for a, b, n in zip(packet, words, cuts))
                assert sum(n['incoming'] for n in trie(packet)[1:]) == sum(n['incoming'] for n in trie(words)[1:])
            else:
                renamed = {}
                for source, target in zip(words, packet):
                    for a, b in zip(source, target):
                        assert renamed.setdefault(a, b) == b
                assert len(set(renamed.values())) == len(renamed)
            found = screen(packet, seed)
            high = found['lower'] == 'inf' or found['lower'] >= 54
            if i < 5 or (high and audited_tail < 8):
                manual = screen(packet, seed, deep_audit=True)
                assert found == manual
                audit_set.add(i)
                audited_tail += high
            rows.append(dict(found, seed=seed, attempts=attempts))
        definite = sum(r.get('lower') == 'inf' or r.get('lower', -1) >= 54 for r in rows)
        low = sum(isinstance(r.get('upper'), int) and r['upper'] < 54 for r in rows)
        possible = 199 - low
        summary[arm] = {'definite_tail': definite, 'possible_tail': possible, 'audited_tail': audited_tail,
                        'audited_indices': sorted(audit_set),
                        'corrected_upper_p': min(1.0, 2 * (1 + possible) / 200),
                        'intervals_exact': sum(r.get('lower', -1) == r.get('upper', -2) for r in rows),
                        'rows': rows}
        print(arm, {k: v for k, v in summary[arm].items() if k != 'rows'}, flush=True)
    save('null_cost', {'eye': eye, 'tiny': checks, 'arms': summary,
                       'cpu_seconds': time.process_time() - start})


if __name__ == '__main__':
    main()
