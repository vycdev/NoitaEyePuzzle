"""Compare separable and pair-dependent reversible flips at the 141-state cap."""

from collections import Counter, defaultdict
from itertools import combinations, product
import json
import random
import time

import audit
import local_edges
from joint import (BODY_LENGTHS, CPU_BUDGET, OUT, all_solutions, build_constraints, comparisons,
                   csv_bodies, edges_in_paths, eliminate, expand_low_pivots, fixed_nodes,
                   graph_from_prefixes, literal_machine, load_bodies, low_pivots, paths_from_reset,
                   save, shallow_words, tabulate, trie)
from reversible import check_reversibility


def mask_equations(equations):
    return [(sum(1 << v for v in terms), rhs) for terms, rhs, _ in equations]


def separable_model(nodes, graph, bad, bias, modulus, label_count):
    residues = build_constraints(nodes, bias, modulus)[0]
    masks = [0]
    for node in nodes[1:]:
        parent = node['parent']
        masks.append(masks[parent] ^ (1 << node['incoming']) ^ (1 << (label_count + residues[parent])))
    literal = audit.equations(graph, bad, ties=True)
    pin = ({label_count}, 0, None)
    rows = [(masks[u] ^ masks[v], rhs) for _, rhs, (u, v) in literal] + mask_equations([pin])

    prefixes, _, _ = graph
    supports = []
    for prefix in prefixes:
        steps = [(sum(prefix[:i]) - i * bias) % modulus for i in range(len(prefix))]
        supports.append({label_count + r for r, count in Counter(steps).items() if count % 2})
    checked = [(glyphs | (supports[u] ^ supports[v]), rhs, (u, v))
               for glyphs, rhs, (u, v) in literal] + [pin]
    assert rows == mask_equations(checked)
    return rows, checked


def local_model(nodes, graph, bad, bias, modulus):
    residues, conflicts, matches, _ = build_constraints(nodes, bias, modulus)
    pins = fixed_nodes(residues, conflicts)
    rows = [((1 << u) ^ (1 << v), 1) for u, v in conflicts]
    rows.extend(((1 << u) ^ (1 << v) ^ (1 << x) ^ (1 << y), 0) for u, v, x, y in matches)
    rows.extend((1 << u, 0) for u in sorted(pins))

    _, checked_residues, arcs = graph
    assert residues == checked_residues and set(conflicts) == bad
    first = {}
    independent = [(sum(1 << w for w in pair), 1) for pair in sorted(bad)]
    independent.extend((1 << u, 0) for u in sorted(fixed_nodes(checked_residues, bad)))
    for source, glyph, target in arcs:
        terms = {source, target}
        prior = first.setdefault((checked_residues[source], glyph), terms)
        independent.append((sum(1 << u for u in terms ^ prior), 0))
    return rows, independent, pins


def trace(graph, flips, residue_flips):
    prefixes, residues, arcs = graph
    bits = [0] * len(prefixes)
    for source, glyph, target in arcs:
        bits[target] = (bits[source] + flips[glyph] + residue_flips[residues[source]]) % 2
    return bits


def tiny_models():
    counts = Counter()
    for words in shallow_words():
        nodes = trie(words)
        for bias in range(3):
            counts['tries_at_bias'] += 1
            graph = graph_from_prefixes(words, bias, 3)
            _, residues, _ = graph
            bad, _ = comparisons(graph)
            cap = len(set(residues)) + len({residues[u] for u, _ in bad})
            separable, checked = separable_model(nodes, graph, bad, bias, 3, 3)
            residue_glyph, independent, pins = local_model(nodes, graph, bad, bias, 3)
            admissible = set()
            for f, h in product(product((0, 1), repeat=3), product((0, 1), repeat=2)):
                counts['separable_assignments'] += 1
                bits = trace(graph, f, (0, *h))
                legal, observed = literal_machine(graph, bits)
                if legal and len(set(zip(residues, bits))) == cap:
                    assert check_reversibility(observed)
                    admissible.add((*f, 0, *h))
            found_separable = set(all_solutions(separable, 6))
            assert found_separable == admissible
            cert = eliminate(separable, 6)
            if not found_separable:
                audit.xor_contradiction(checked, cert)
            orbit_count = 0
            for bits in product((0, 1), repeat=len(residues)):
                counts['local_prefix_assignments'] += 1
                if any(bits[u] for u in pins):
                    continue
                legal, observed = literal_machine(graph, bits)
                if legal and len(set(zip(residues, bits))) == cap and check_reversibility(observed):
                    orbit_count += 1
            found_local = list(all_solutions(residue_glyph, len(residues)))
            alternate = set(all_solutions(independent, len(residues)))
            assert len(found_local) == orbit_count and set(found_local) == alternate
            counts['separable_cases'] += bool(admissible)
            counts['local_cases'] += bool(orbit_count)
            counts['local_only_cases'] += bool(orbit_count) and not admissible
    return dict(counts)


def direct_options(states, glyph, shift, modulus, fixed_flips=None):
    return [(u, v) for u, (r, bit) in enumerate(states) for v, (dest, next_bit) in enumerate(states)
            if (r + shift) % modulus == dest and u != v
            and (fixed_flips is None or bit ^ next_bit == fixed_flips[r][glyph])]


def legal_subset(subset, states):
    if len({u for edge in subset for u in edge}) != 2 * len(subset):
        return False
    swaps = {}
    return all(swaps.setdefault(states[u][0], states[u][1] ^ states[v][1]) == states[u][1] ^ states[v][1]
               for u, v in subset)


def tiny_edges():
    rng = random.Random(96101)
    counts = Counter()
    for case in range(256):
        states = [(0, 0), *((r, bit) for r in range(3) for bit in (0, 1)
                            if (r, bit) != (0, 0) and rng.randrange(2))]
        bias = case % 3
        weights = [rng.randrange(7) for _ in states]
        fixed = [[rng.randrange(2) for _ in range(3)] for _ in range(3)]
        for restricted in (None, fixed):
            for glyph in range(3):
                counts['weighted_cases'] += 1
                shift = (glyph - bias) % 3
                options = direct_options(states, glyph, shift, 3, restricted)
                shuffled = list(options)
                rng.shuffle(shuffled)
                supplied = []
                for edge in shuffled:
                    if legal_subset([*supplied, edge], states):
                        supplied.append(edge)
                pins = [rng.choice(supplied)] if supplied and case % 2 else []
                observed = {(states[u], glyph): states[v] for u, v in pins}
                found, edges = local_edges.maximum(
                    local_edges.blocks(states, observed, bias, 3, 3, restricted)[glyph], weights)
                assert legal_subset(edges.items(), states)
                assert all(edges[u] == v for u, v in pins)
                assert set(edges.items()) <= set(options)
                assert found == sum(weights[u] for u in edges)
                expected = 0
                for n in range(len(options) + 1):
                    for subset in combinations(options, n):
                        counts['literal_subsets'] += 1
                        if all(edge in subset for edge in pins) and legal_subset(subset, states):
                            expected = max(expected, sum(weights[u] for u, _ in subset))
                assert expected == found
    return dict(counts)


def full_control(deadline):
    states = [(r, bit) for r in range(101) for bit in (0, 1) if (r, bit) != (0, 1)]
    available = set(states)

    def role(r, c):
        pair = 2 * (r % 41)
        return c % 2 ^ int(c in (pair, pair + 1))

    table = {}
    for source in states:
        r, bit = source
        targets = []
        for c in range(83):
            if role(r, c) == bit:
                dest = (r + c - 100) % 101
                target = dest, 1 - role(dest, c)
                if target in available:
                    targets.append((c, target))
        assert len(targets) >= 30
        table.update(((source, c), dst) for c, dst in targets[:30])
    flips = defaultdict(set)
    for (source, c), target in table.items():
        flips[c].add(source[1] ^ target[1])
    varies = sorted(c for c, values in flips.items() if len(values) > 1)
    assert varies
    paths, by_source = paths_from_reset(table)
    assert set(paths) == available
    words = list(paths.values())
    rng = random.Random(96110)
    for length in BODY_LENGTHS:
        state = (0, 0)
        word = []
        for _ in range(length):
            glyph, state = rng.choice(by_source[state])
            word.append(glyph)
        words.append(word)
    observed = edges_in_paths(table, words)
    replay = audit.replay(states, tabulate(table), words, 101, 100, 30, observed)
    found = local_edges.complete(states, observed, 100, 101, 83, 30, deadline)
    assert found['status'] == 'SAT'
    recovered = audit.replay(states, found.pop('rows'), words, 101, 100, 30, observed)
    return {'supplied': replay, 'varying_labels': varies, 'completion': dict(found, replay=recovered)}


def samples(rows, size, cert):
    first = tuple(map(int, cert['variables']))
    emitted = {first}
    yield first
    pivots = low_pivots(rows)
    free = [1 << i for i in range(size) if (1 << i) not in pivots]
    rng = random.Random(96020)
    for _ in range(32):
        trial = sum(bit for bit in free if rng.randrange(2))
        answer = expand_low_pivots(pivots, trial)
        values = tuple((answer >> i) & 1 for i in range(size))
        if values not in emitted:
            emitted.add(values)
            yield values
        if len(emitted) == 5:
            break


def run():
    start = time.process_time()
    primary = json.loads((OUT / 'screen.json').read_text())
    frontier = json.loads((OUT / 'frontier.json').read_text())
    remaining = CPU_BUDGET - primary['cpu_seconds'] - frontier['cpu_seconds']
    deadline = start + min(60, remaining)
    checked = {'model_controls': tiny_models(), 'edge_controls': tiny_edges(),
               'full_control': full_control(deadline)}
    checked['cpu_seconds'] = time.process_time() - start
    print(checked, flush=True)

    words = csv_bodies()
    assert words == load_bodies()
    bias = 83
    nodes = trie(words)
    graph = graph_from_prefixes(words, bias, 101)
    prefixes, residues, _ = graph
    bad, _ = comparisons(graph)
    separable, checked_rows = separable_model(nodes, graph, bad, bias, 101, 83)
    local, independent, pins = local_model(nodes, graph, bad, bias, 101)
    outcomes = {}
    for name, rows, width in [('separable', separable, 184), ('residue_glyph', local, len(prefixes))]:
        cert = eliminate(rows, width)
        alternate = low_pivots(independent if name == 'residue_glyph' else mask_equations(checked_rows))
        assert (alternate is None) == (cert['status'] == 'UNSAT')
        outcome = {'linear': cert, 'status': cert['status'], 'settings': []}
        if cert['status'] == 'UNSAT':
            if name == 'separable':
                audit.xor_contradiction(checked_rows, cert)
                outcome['contradiction'] = [
                    {'row': i, 'variables': sorted(checked_rows[i][0]), 'parity': checked_rows[i][1],
                     'prefix_nodes': checked_rows[i][2]} for i in cert['xor_rows']]
        else:
            assert len(alternate) == cert['rank']
            outcome['affine_solutions'] = str(1 << cert['free_bits'])
            outcome['status'] = 'UNKNOWN'
            for i, values in enumerate(samples(rows, width, cert)):
                if time.process_time() >= deadline:
                    break
                if name == 'residue_glyph':
                    bits, fixed = values, None
                    assert all(bits[u] == 0 for u in pins)
                else:
                    f, h = values[:83], values[83:]
                    assert h[0] == 0
                    bits = trace(graph, f, h)
                    fixed = [[a ^ b for a in f] for b in h]
                states = sorted(set(zip(residues, bits)))
                legal, observed = literal_machine(graph, bits)
                assert len(states) == 141 and legal and check_reversibility(observed)
                found = local_edges.complete(states, observed, bias, 101, 83, 30, deadline, fixed)
                if found['status'] == 'SAT':
                    evidence = audit.replay(states, found['rows'], words, 101, bias, 30, observed)
                    assert evidence['reached'] == 141
                    if fixed is not None:
                        assert all(fixed[r][c] == a ^ b for r, a, c, _, b in found['rows'])
                    found['replay'] = evidence
                    found['occupied_states'] = states
                    found['values'] = ''.join(map(str, values))
                    outcome['status'] = 'SAT'
                outcome['settings'].append(dict(found, representative=i))
                if outcome['status'] == 'SAT':
                    break
        outcomes[name] = outcome
    save('local', {'bias': bias, 'controls': checked, 'outcomes': outcomes,
                   'cpu_seconds': time.process_time() - start})
    for name, outcome in outcomes.items():
        print(name, {k: v for k, v in outcome['linear'].items() if k != 'variables'},
              outcome['status'], [{k: v for k, v in result.items() if k not in ('rows', 'occupied_states', 'values')}
                                  for result in outcome['settings']])


if __name__ == '__main__':
    run()
