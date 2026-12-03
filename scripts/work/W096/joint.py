"""Exhaust the intersection of W071's minimum states and shared glyph flips."""

import argparse
from collections import Counter, defaultdict, deque
from itertools import product
import json
from pathlib import Path
import random
import sys
import time

import audit
import matching

ROOT = Path(__file__).resolve().parents[3]
sys.path.append(str(ROOT / 'scripts/work/W071'))
from census import fixed_nodes
from completion import verify_completion
from reversible import eliminate
from verify import comparisons, csv_bodies, graph_from_prefixes, literal_machine

from screen import RESULT as W071_RECEIPT, build_constraints, load_bodies, shallow_words, trie

OUT = ROOT / 'results/work/W096'
CPU_BUDGET = 1200
BODY_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)


def geometry(nodes, bias, modulus, ties=True):
    residues, conflicts, _, _ = build_constraints(nodes, bias, modulus)
    split = {residues[u] for u, _ in conflicts}
    masks = [0]
    for node in nodes[1:]:
        masks.append(masks[node['parent']] ^ (1 << node['incoming']))
    rows = [(masks[u] ^ masks[v], 1) for u, v in sorted(conflicts)]
    if ties:
        first = {}
        for u, residue in enumerate(residues):
            if residue not in split:
                v = first.setdefault(residue, u)
                if u != v:
                    rows.append((masks[u] ^ masks[v], 0))
    return residues, split, masks, rows


def low_pivots(rows):
    pivots = {}
    for mask, value in rows:
        while mask:
            low = mask & -mask
            if low not in pivots:
                pivots[low] = (mask, value)
                break
            more, constant = pivots[low]
            mask ^= more
            value ^= constant
        else:
            if value:
                return None
    return pivots


def expand_low_pivots(pivots, answer):
    for column, (mask, value) in sorted(pivots.items(), reverse=True):
        if bin(answer & mask).count('1') % 2 != value:
            answer |= column
    return answer


def all_solutions(rows, size, deadline=float('inf')):
    """Reduce from the low bit up, then enumerate the free coordinates."""
    pivots = low_pivots(rows)
    if pivots is None:
        return
    columns = [1 << i for i in range(size)]
    free = [column for column in columns if column not in pivots]
    for combination in product((0, 1), repeat=len(free)):
        if time.process_time() >= deadline:
            raise TimeoutError
        answer = sum(column for column, bit in zip(free, combination) if bit)
        answer = expand_low_pivots(pivots, answer)
        yield tuple(int(bool(answer & column)) for column in columns)


def quotient(nodes, residues, masks, flips):
    selection = sum(flip << c for c, flip in enumerate(flips))
    states_at = [(r, bin(mask & selection).count('1') % 2) for r, mask in zip(residues, masks)]
    edges = {}
    for u, node in enumerate(nodes[1:], 1):
        source, target = states_at[node['parent']], states_at[u]
        assert edges.setdefault((source, node['incoming']), target) == target
    return sorted(set(states_at)), edges


def check_row_bounds(states, observed, flips, bias, modulus, prepared, caps):
    mandatory, optional = prepared
    assert caps['optional_edges'] == sum(map(len, optional))
    # This route counts edge selections along directed components. The checker
    # counts their endpoint budgets in an undirected incidence graph.
    by_label_max = sum(len(fixed) + matching.best_matching(
        list(matching.components(choices)), [1] * len(states))[0]
        for fixed, choices in zip(mandatory, optional))
    assert by_label_max == caps['total_edge_bound']
    available = Counter(u for rows in (*mandatory, *optional) for u in rows)
    assert min(available[u] for u in range(len(states))) == caps['row_degree_bound']
    assert len(observed) == sum(map(len, mandatory))
    assert audit.endpoint_average(len(states), len(flips)) >= caps['averaged_degree_bound']


def complete(states, observed, flips, bias, modulus, goal, deadline, node_cap=float('inf')):
    caps = audit.bounds(states, observed, flips, bias, modulus)
    prepared = matching.prepare(states, observed, flips, bias, modulus)
    check_row_bounds(states, observed, flips, bias, modulus, prepared, caps)
    if caps['overfull_mandatory'] > goal:
        return {'status': 'UNSAT', 'reason': 'mandatory_outdegree', 'bounds': caps}
    if min(caps['row_degree_bound'], caps['averaged_degree_bound']) < goal:
        return {'status': 'UNSAT', 'reason': 'endpoint_bound', 'bounds': caps}
    rows, floor = matching.improve(states, prepared, goal, deadline)
    if rows is not None:
        return {'status': 'SAT', 'method': 'coordinate_matching', 'rows': rows, 'bounds': caps}
    result = matching.exact(states, prepared, goal, deadline, node_cap)
    if result['status'] == 'UNSAT':
        result['proof_checks'] = audit.check_edge_proof(result.pop('proof'), states, observed, flips,
                                                        bias, modulus, goal)
    return dict(result, bounds=caps, heuristic_floor=floor)


def tiny_controls():
    counts = Counter()
    for words in shallow_words():
        nodes = trie(words)
        for bias in range(3):
            counts['tries_at_bias'] += 1
            residues, split, masks, rows = geometry(nodes, bias, 3)
            graph = graph_from_prefixes(words, bias, 3)
            prefixes, other_residues, _ = graph
            bad, _ = comparisons(graph)
            assert residues == other_residues and split == {residues[u] for u, _ in bad}
            literals = audit.equations(graph, bad, ties=True)
            assert rows == [(sum(1 << c for c in mask), value) for mask, value, _ in literals]
            cap = len(set(residues)) + len(split)
            result = eliminate(rows, 3)
            affine = set(all_solutions(rows, 3))
            if result['status'] == 'UNSAT':
                audit.xor_contradiction(literals, result)
            else:
                assert len(affine) == 1 << result['free_bits']
            for flips in product((0, 1), repeat=3):
                counts['flip_vectors'] += 1
                bits = [sum(flips[c] for c in prefix) % 2 for prefix in prefixes]
                states = sorted(set(zip(residues, bits)))
                legal, observed = literal_machine(graph, bits)
                keep = legal and len(states) == cap
                assert keep == (flips in affine)
                if not keep:
                    continue
                assert quotient(nodes, residues, masks, flips) == (states, observed)
                counts['minimum_partitions_with_flip_choice'] += 1
                prepared = matching.prepare(states, observed, flips, bias, 3)
                caps = audit.bounds(states, observed, flips, bias, 3)
                check_row_bounds(states, observed, flips, bias, 3, prepared, caps)
                for degree in range(4):
                    oracle, trials = audit.literal_completion(states, observed, flips, bias, 3, degree)
                    result = matching.exact(states, prepared, degree, float('inf'))
                    assert (result['status'] == 'SAT') == oracle
                    counts['degree_cases'] += 1
                    counts['oracle_row_choices'] += trials
                    if oracle:
                        counts['sat_degree_cases'] += 1
                        audit.replay(states, result['rows'], words, 3, bias, degree, observed, flips)
                    else:
                        counts['proof_nodes'] += audit.check_edge_proof(
                            result['proof'], states, observed, flips, bias, 3, degree)
    return dict(counts)


def tabulate(table):
    return sorted([*src, glyph, *dst] for (src, glyph), dst in table.items())


def walk(table, word):
    state = (0, 0)
    for glyph in word:
        state = table[state, glyph]
    return state


def paths_from_reset(table):
    by_source = defaultdict(list)
    for (state, glyph), target in table.items():
        by_source[state].append((glyph, target))
    paths = {(0, 0): ()}
    queue = deque(paths)
    while queue:
        source = queue.popleft()
        for glyph, target in by_source[source]:
            if target not in paths:
                paths[target] = (*paths[source], glyph)
                queue.append(target)
    return paths, by_source


def edges_in_paths(table, words):
    observed = {}
    for word in words:
        state = (0, 0)
        for glyph in word:
            key = state, glyph
            observed[key] = table[key]
            state = table[key]
    return observed


def full_controls(deadline):
    states = [(0, 0), *((r, bit) for r in range(1, 101) for bit in (0, 1))]
    occupancy = set(states)
    flips = [1] * 83
    receipts = {}
    for tag, labels in [('positive', (range(41), range(41, 83))),
                        ('obstruction', (range(54, 83), range(54)))]:
        table = {}
        for source in states:
            r, bit = source
            edges = [(c, ((r + c - 100) % 101, 1 - bit)) for c in labels[bit]]
            valid = [(c, target) for c, target in edges if target in occupancy]
            if tag == 'positive':
                assert len(valid) >= 30
                valid = valid[:30]
            table.update(((source, c), dst) for c, dst in valid)
        navigation = table if tag == 'positive' else {
            key: target for key, target in table.items() if key[1] in (0, 1, 2, 54, 55, 56)}
        paths, by_source = paths_from_reset(navigation)
        assert set(paths) == occupancy
        words = list(paths.values())
        if tag == 'positive':
            rng = random.Random(96010)
            for length in BODY_LENGTHS:
                state = (0, 0)
                word = []
                for _ in range(length):
                    glyph, state = rng.choice(by_source[state])
                    word.append(glyph)
                words.append(tuple(word))
        else:
            arrivals = [(source, glyph) for (source, glyph), dst in table.items() if dst == (0, 0)]
            assert len(arrivals) == len({glyph for _, glyph in arrivals}) == 54
            for source, glyph in arrivals:
                word = (*paths[source], glyph)
                assert walk(table, word) == (0, 0) and sum(c - 100 for c in word) % 101 == 0
                words.append(word)
        observation = edges_in_paths(table, words)
        checked = audit.replay(states, tabulate(table), words, 101, 100,
                                30 if tag == 'positive' else None, observation, flips)
        assert checked['reached'] == len(states)
        found = complete(states, observation, flips, 100, 101, 30, deadline)
        if tag == 'positive':
            assert found['status'] == 'SAT'
            found['replay'] = audit.replay(states, found.pop('rows'), words, 101, 100, 30, observation, flips)
        else:
            assert found['status'] == 'UNSAT' and found['reason'] == 'endpoint_bound'
            assert found['bounds']['row_degree_bound'] <= 29
        receipts[tag] = {'given': checked, 'completed': found}
    return receipts


def run_bias(nodes, words, other_words, bias, deadline):
    residues, split, masks, rows = geometry(nodes, bias, 101)
    graph = graph_from_prefixes(other_words, bias, 101)
    prefixes, other_residues, _ = graph
    conflicts, _ = comparisons(graph)
    assert residues == other_residues and split == {residues[u] for u, _ in conflicts}
    # W071's partition census additionally pins a representative of every
    # residue to quotient names. Here the pins justify the tied residues only.
    pins = fixed_nodes(residues, conflicts)
    assert {u for u, residue in enumerate(residues) if residue not in split} <= pins
    independent = audit.equations(graph, conflicts, ties=True)
    assert rows == [(sum(1 << c for c in mask), value) for mask, value, _ in independent]
    cert = eliminate(rows, 83)
    cap = len(set(residues)) + len(split)
    endpoint_bound = audit.endpoint_average(cap, 83)
    assert endpoint_bound * cap <= 83 * (cap // 2) < (endpoint_bound + 1) * cap
    data = {'bias': bias, 'state_cap': cap, 'occupied': len(set(residues)), 'split': len(split),
            'conflicts': len(conflicts), 'singleton_ties': len(rows) - len(conflicts),
            'relaxed_degree_bound': endpoint_bound, 'elimination': cert}
    if cert['status'] == 'UNSAT':
        audit.xor_contradiction(independent, cert)
        assert next(all_solutions(rows, 83), None) is None
        prefix_list = list(prefixes)
        proof = []
        for i in cert['xor_rows']:
            support, parity, (u, v) = independent[i]
            proof.append({'row': i, 'prefix_nodes': [u, v], 'residue': residues[u],
                          'prefixes': [prefix_list[u], prefix_list[v]],
                          'support': sorted(support), 'parity': parity})
        return dict(data, status='UNSAT', feasible_degrees=[], flips_checked=0, xor_proof=proof)

    decisions = []
    try:
        for flips in all_solutions(rows, 83, deadline):
            assert all(sum(flips[c] for c in support) % 2 == value for support, value, _ in independent)
            states, observed = quotient(nodes, residues, masks, flips)
            assert len(states) == cap
            outcome = complete(states, observed, flips, bias, 101, 30, deadline)
            decisions.append(dict(outcome, flips=''.join(map(str, flips))))
            if outcome['status'] == 'SAT':
                evidence = audit.replay(states, outcome['rows'], other_words, 101, bias, 30, observed, flips)
                assert evidence['reached'] == cap
                verify_completion(outcome, states, observed, bias, 101, 30, words,
                                  [sum(flips[c] for c in w) % 2 for w in prefixes])
                return dict(data, status='SAT', replay=evidence, checked=decisions)
    except TimeoutError:
        pass
    exhausted = len(decisions) == (1 << cert['free_bits'])
    status = 'UNSAT' if exhausted and all(r['status'] == 'UNSAT' for r in decisions) else 'UNKNOWN'
    return dict(data, status=status, checked=decisions, exhausted_flips=exhausted)


def eye_test():
    started = time.process_time()
    words, other_words = load_bodies(), csv_bodies()
    assert words == other_words and tuple(map(len, words)) == BODY_LENGTHS
    nodes = trie(words)
    history = json.loads(W071_RECEIPT.with_name('tightness.json').read_text())
    census = json.loads(W071_RECEIPT.with_name('census.json').read_text())
    reversible = json.loads(W071_RECEIPT.with_name('reversible.json').read_text())
    assert len(reversible['arms']['glyph_only']['biases']) == 101
    assert census['global_min'] == 141
    expected = [r['bias'] for r in history['bound_rows'] if r['min_bounds'] == [141, 141]]
    assert expected == [r['bias'] for r in census['rows']]
    lower_bounds = []
    for bias in range(101):
        residues, split, _, _ = geometry(nodes, bias, 101)
        graph = graph_from_prefixes(other_words, bias, 101)
        bad, _ = comparisons(graph)
        value = len(set(residues)) + len(split)
        check = len(set(graph[1])) + len({graph[1][u] for u, _ in bad})
        assert value == check
        lower_bounds.append(value)
    candidates = [b for b, value in enumerate(lower_bounds) if value <= 141]
    assert candidates == expected
    outcomes = [run_bias(nodes, words, other_words, bias, started + CPU_BUDGET) for bias in candidates]
    return {'lower_bounds': lower_bounds, 'outcomes': outcomes, 'trie_nodes': len(nodes),
            'body_lengths': list(map(len, words)), 'cpu_seconds': time.process_time() - started}


def save(name, value):
    path = OUT / (name + '.json')
    with path.open('x') as handle:
        handle.write(json.dumps(value, separators=(',', ':')) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controls-only', action='store_true')
    options = parser.parse_args()
    start = time.process_time()
    controls = {'tiny': tiny_controls(), 'full': full_controls(start + CPU_BUDGET)}
    controls['cpu_seconds'] = time.process_time() - start
    print(controls, flush=True)
    if not options.controls_only:
        result = eye_test()
        save('screen', dict(result, controls=controls))
        print({k: v for k, v in result.items() if k != 'outcomes'})
        print([{k: v for k, v in row.items() if k not in ('xor_proof', 'checked')}
               for row in result['outcomes']])


if __name__ == '__main__':
    main()
