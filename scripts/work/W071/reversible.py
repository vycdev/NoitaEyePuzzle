"""Exact GF(2) certificates for two reversible checksum-state restrictions."""

from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import random
import time

from screen import RESULT, build_constraints, load_bodies, shallow_words, trie
from verify import check_certificate, comparisons, csv_bodies, graph_from_prefixes, literal_machine

OUTPUT = Path(RESULT).with_name('reversible.json')
ARMS = ('residue_glyph', 'glyph_only')


def eliminate(equations, width):
    pivots = {}
    for i, (lhs, rhs) in enumerate(equations):
        provenance = 1 << i
        while lhs:
            column = lhs.bit_length() - 1
            if column not in pivots:
                pivots[column] = (lhs, rhs, provenance)
                break
            row, value, inputs = pivots[column]
            lhs ^= row
            rhs ^= value
            provenance ^= inputs
        else:
            if rhs:
                used = [j for j in range(i + 1) if provenance & (1 << j)]
                return {'status': 'UNSAT', 'equations': len(equations), 'xor_rows': used}
    solution = 0
    for column in sorted(pivots):
        lhs, desired, _ = pivots[column]
        if bin(lhs & solution).count('1') % 2 != desired:
            solution |= 1 << column
    return {'status': 'SAT', 'equations': len(equations), 'rank': len(pivots),
            'free_bits': width - len(pivots),
            'variables': ''.join(str((solution >> k) & 1) for k in range(width))}


def screen_arm(nodes, bias, modulus, label_count, arm):
    _, pairs, successors, _ = build_constraints(nodes, bias, modulus)
    if arm == 'glyph_only':
        generation = [0] * len(nodes)
        for u, node in enumerate(nodes[1:], 1):
            generation[u] = generation[node['parent']] ^ (1 << node['incoming'])
        equations = [(generation[u] ^ generation[v], 1) for u, v in sorted(pairs)]
        return eliminate(equations, label_count)
    equations = [((1 << u) ^ (1 << v), 1) for u, v in sorted(pairs)]
    equations.extend(((1 << u) ^ (1 << v) ^ (1 << x) ^ (1 << y), 0)
                     for u, v, x, y in sorted(successors))
    return eliminate(equations, len(nodes))


def audited_equations(graph, arm):
    prefixes, _, _ = graph
    bad, match = comparisons(graph)
    if arm == 'glyph_only':
        parity = [{c for c, count in Counter(word).items() if count % 2} for word in prefixes]
        return [(parity[u] ^ parity[v], 1) for u, v in sorted(bad)]
    equations = [({u, v}, 1) for u, v in sorted(bad)]
    for terms in sorted(match):
        odd_terms = {u for u, count in Counter(terms).items() if count % 2}
        equations.append((odd_terms, 0))
    return equations


def check_reversibility(delta):
    inverse = {}
    flip_by_residue_glyph = {}
    for (state, glyph), target in delta.items():
        if inverse.setdefault((target, glyph), state) != state:
            return False
        key = (state[0], glyph)
        flip = state[1] ^ target[1]
        if flip_by_residue_glyph.setdefault(key, flip) != flip:
            return False
    return True


def prefix_bits(prefixes, flips):
    return tuple(sum(flips[c] for c in word) % 2 for word in prefixes)


def audit(words, bias, modulus, label_count, arm, receipt):
    graph = graph_from_prefixes(words, bias, modulus)
    prefixes, _, _ = graph
    equations = audited_equations(graph, arm)
    assert receipt['equations'] == len(equations)
    if receipt['status'] == 'UNSAT':
        terms = set()
        constant = 0
        rows = receipt['xor_rows']
        assert len(rows) == len(set(rows))
        for i in rows:
            assert 0 <= i < len(equations)
            variables, rhs = equations[i]
            terms.symmetric_difference_update(variables)
            constant ^= rhs
        assert not terms and constant == 1
        return None
    assert receipt['status'] == 'SAT'
    values = tuple(map(int, receipt['variables']))
    assert set(values) <= {0, 1}
    if arm == 'glyph_only':
        assert len(values) == label_count
        bits = prefix_bits(prefixes, values)
    else:
        assert len(values) == len(prefixes)
        bits = values
    assert all(sum(values[u] for u in terms) % 2 == rhs for terms, rhs in equations)
    legal, table = literal_machine(graph, bits)
    assert legal and check_reversibility(table)
    for (state, glyph), target in table.items():
        if arm == 'glyph_only':
            assert state[1] ^ target[1] == values[glyph]
    witness = check_certificate(words, bias, modulus, {'status': 'SAT', 'bits': ''.join(map(str, bits))})
    assert witness['steps'] == sum(map(len, words))
    return witness


def exhaustive_case(words, bias, modulus, counts):
    nodes = trie(words)
    graph = graph_from_prefixes(words, bias, modulus)
    prefixes, _, _ = graph
    for arm in ARMS:
        receipt = screen_arm(nodes, bias, modulus, modulus, arm)
        audit(words, bias, modulus, modulus, arm, receipt)
        witness_count = 0
        choices = len(nodes) if arm == 'residue_glyph' else modulus
        rule_rows = audited_equations(graph, arm)
        for values in product(range(2), repeat=choices):
            bits = values if arm == 'residue_glyph' else prefix_bits(prefixes, values)
            legal, table = literal_machine(graph, bits)
            agrees = legal and check_reversibility(table)
            eq_pass = all(sum(values[u] for u in terms) % 2 == rhs for terms, rhs in rule_rows)
            assert agrees == eq_pass
            witness_count += agrees
            counts[f'{arm}_assignments'] += 1
        assert (receipt['status'] == 'SAT') == bool(witness_count)
        counts[f'{arm}_{receipt["status"].lower()}'] += 1


def supplied_machine(arm, seed, lengths):
    rng = random.Random(seed)
    bias = rng.randrange(101)
    table = defaultdict(dict)
    states = [(residue, bit) for residue in range(101) for bit in (0, 1)]
    for glyph in range(83):
        if arm == 'glyph_only':
            flip = [rng.randrange(2)] * 101
        else:
            flip = [rng.randrange(2) for _ in range(101)]
        order = states.copy()
        rng.shuffle(order)
        occupied = set()
        for source in order:
            r, bit = source
            target = ((r + glyph - bias) % 101, bit ^ flip[r])
            if source != target and source not in occupied and target not in occupied:
                table[source][glyph] = target
                occupied.update((source, target))
    edges = {(state, c): dst for state, legal in table.items() for c, dst in legal.items()}
    assert check_reversibility(edges)
    assert all((dst, glyph) not in edges and (dst[0] - state[0] + bias) % 101 == glyph
               for (state, glyph), dst in edges.items())
    if arm == 'glyph_only':
        by_glyph = defaultdict(set)
        for (src, c), dst in edges.items():
            by_glyph[c].add(src[1] ^ dst[1])
        assert all(len(flips) == 1 for flips in by_glyph.values())
    words = []
    for length in lengths:
        word = []
        state = (0, 0)
        for _ in range(length):
            glyph = rng.choice(list(table[state]))
            word.append(glyph)
            state = table[state][glyph]
        words.append(word)
    for word in words:
        state = (0, 0)
        for glyph in word:
            state = edges[state, glyph]
    return words, bias, len(edges)


def controls():
    counts = Counter()
    for words in shallow_words():
        for bias in range(3):
            exhaustive_case(words, bias, 3, counts)
            counts['shallow_cases'] += 1
    tightness = json.loads(OUTPUT.with_name('tightness.json').read_text())
    for cases in tightness['controls']['enumerated'].values():
        for case in cases:
            exhaustive_case(case['words'], case['bias'], 5, counts)
            counts['deeper_cases'] += 1
    cycle = [0, 1, 2, 4, 2, 1] * 5
    for arm in ARMS:
        answer = screen_arm(trie([cycle]), 0, 5, 5, arm)
        assert audit([cycle], 0, 5, 5, arm, answer) is not None
        counts['noninjective_cycle'] += 1
    full_size = []
    lengths = (98, 102, 117, 101, 136, 123, 118, 119)
    for arm_no, arm in enumerate(ARMS):
        for i in range(8):
            seed = 711000 + 100 * arm_no + i
            words, bias, edges = supplied_machine(arm, seed, lengths)
            answer = screen_arm(trie(words), bias, 101, 83, arm)
            replay = audit(words, bias, 101, 83, arm, answer)
            assert replay is not None
            full_size.append({'arm': arm, 'seed': seed, 'bias': bias, 'supplied_edges': edges,
                              'replayed_steps': replay['steps'], 'rank': answer['rank']})
    return {'counts': dict(counts), 'supplied_machine_plants': full_size}


def main():
    started = time.monotonic()
    checked = controls()
    control_seconds = time.monotonic() - started
    words = load_bodies()
    csv_words = csv_bodies()
    assert words == csv_words
    nodes = trie(words)
    solved = {}
    for arm in ARMS:
        began_arm = time.monotonic()
        results = []
        first = None
        for bias in range(101):
            if time.monotonic() - began_arm >= 300:
                results.append({'bias': bias, 'status': 'UNKNOWN'})
                continue
            row = screen_arm(nodes, bias, 101, 83, arm)
            replay = audit(csv_words, bias, 101, 83, arm, row)
            if first is None and replay is not None:
                first = dict(replay, bias=bias)
            results.append(dict(row, bias=bias))
        solved[arm] = {'seconds': time.monotonic() - began_arm, 'biases': results, 'first': first}
    primary = json.loads(RESULT.read_text())
    for primary_row, reversible, glyph_only in zip(primary['biases'], *(solved[arm]['biases'] for arm in ARMS)):
        assert primary_row['bias'] == reversible['bias'] == glyph_only['bias']
        assert not (primary_row['status'] == 'UNSAT' and reversible['status'] == 'SAT')
        assert not (reversible['status'] == 'UNSAT' and glyph_only['status'] == 'SAT')
    receipt = {'controls': checked, 'control_seconds': control_seconds, 'arms': solved}
    with OUTPUT.open('x') as out:
        out.write(json.dumps(receipt, separators=(',', ':')) + '\n')
    print({arm: dict(Counter(row['status'] for row in result['biases'])) for arm, result in solved.items()})
    print({arm: result['seconds'] for arm, result in solved.items()})
    print(checked['counts'])


if __name__ == '__main__':
    main()
