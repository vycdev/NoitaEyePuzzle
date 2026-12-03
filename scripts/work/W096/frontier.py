"""Check the exact observed state frontier for glyph-only flips at bias 83."""

from collections import Counter, defaultdict
from itertools import combinations, product
import json
import time

import audit
import matching
from joint import (CPU_BUDGET, OUT, W071_RECEIPT, all_solutions, comparisons, complete, csv_bodies,
                   eliminate, geometry, graph_from_prefixes, literal_machine, load_bodies, quotient,
                   save, trie)


def graph_controls():
    counts = Counter()
    full = [(r, bit) for r in range(3) for bit in (0, 1)]
    for mask, flips, bias in product(range(1, 64, 2), product((0, 1), repeat=3), range(3)):
        states = [state for i, state in enumerate(full) if mask & (1 << i)]
        bare = audit.literal_options(states, {}, flips, bias, 3)
        cases = [{}]
        if bare:
            c, u, v = min(bare)
            cases.append({(states[u], c): states[v]})
        for observed in cases:
            counts['occupied_graphs_and_pin_sets'] += 1
            prepared = matching.prepare(states, observed, flips, bias, 3)
            for c, optional in enumerate(prepared[1]):
                weights = [(3 * u + 2 * c + bias) % 7 for u in range(len(states))]
                components = list(matching.components(optional))
                found, edges = matching.best_matching(components, weights)
                assert len({v for u in edges for v in (u, optional[u])}) == 2 * len(edges)
                assert found == sum(weights[u] for u in edges)
                literal_edges = sorted((u, v) for g, u, v in
                                       audit.literal_options(states, observed, flips, bias, 3) if g == c)
                expected = 0
                for n in range(len(literal_edges) + 1):
                    for subset in combinations(literal_edges, n):
                        counts['weighted_subsets'] += 1
                        if len({v for edge in subset for v in edge}) == 2 * len(subset):
                            expected = max(expected, sum(weights[u] for u, _ in subset))
                assert expected == found
            for degree in range(4):
                result = matching.exact(states, prepared, degree, float('inf'))
                expected, trials = audit.literal_completion(states, observed, flips, bias, 3, degree)
                assert (result['status'] == 'SAT') == expected
                counts['degree_cases'] += 1
                counts['oracle_choices'] += trials
                counts['branching_cases'] += result['nodes'] > 1
                if expected:
                    audit.replay(states, result['rows'], (), 3, bias, degree, observed, flips)
                else:
                    count = audit.check_edge_proof(result['proof'], states, observed, flips, bias, 3, degree)
                    counts['unsat_proof_nodes'] += count
                    counts['branching_unsat_cases'] += result['nodes'] > 1
    return dict(counts)


def short_certificate(rows):
    pairs = defaultdict(list)
    unary = {}
    for i, (mask, rhs) in enumerate(rows):
        unary.setdefault((mask, rhs), i)
        if mask == 0 and rhs:
            return (i,)
    for (i, (a, x)), (j, (b, y)) in combinations(enumerate(rows), 2):
        pairs[a ^ b, x ^ y].append((i, j))
    if pairs[0, 1]:
        return min(pairs[0, 1])
    triples = [tuple(sorted((i, j, k))) for (mask, rhs), i in unary.items()
               for j, k in pairs.get((mask, 1 - rhs), ()) if i not in (j, k)]
    if triples:
        return min(triples)
    best = None
    for (mask, rhs), group in pairs.items():
        if not rhs:
            continue
        for i, j in group:
            for k, l in pairs.get((mask, 0), ()):
                if i not in (k, l) and j not in (k, l):
                    found = tuple(sorted((i, j, k, l)))
                    best = found if best is None else min(best, found)
    return best


def proof_details(rows, graph, words, certificate):
    if certificate is None:
        return None
    conflicts, _ = comparisons(graph)
    literal = audit.equations(graph, conflicts, ties=True)
    audit.xor_contradiction(literal, {'equations': len(rows), 'xor_rows': certificate})
    prefixes, residues, _ = graph
    prefix_list = list(prefixes)
    names = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4')
    proof = []
    for row in certificate:
        support, rhs, pair = literal[row]
        occurrences = []
        for u in pair:
            prefix = prefix_list[u]
            depth = len(prefix)
            locations = [f'{name}/{depth}' for name, word in zip(names, words)
                         if tuple(word[:depth]) == prefix]
            occurrences.append({'prefix': prefix, 'locations': locations})
        proof.append({'row': row, 'parity': rhs, 'glyphs': sorted(support),
                      'residue': residues[pair[0]], 'occurrences': occurrences})
    return proof


def run():
    test_start = time.process_time()
    controls = graph_controls()
    controls['cpu_seconds'] = time.process_time() - test_start
    print(controls, flush=True)

    start = time.process_time()
    main = json.loads((OUT / 'screen.json').read_text())
    deadline = start + CPU_BUDGET - main['cpu_seconds']
    words = csv_bodies()
    assert words == load_bodies()
    bias = 83
    nodes = trie(words)
    graph = graph_from_prefixes(words, bias, 101)
    prefixes, _, _ = graph
    residue, split, masks, rows = geometry(nodes, bias, 101, ties=False)
    full_rows = geometry(nodes, bias, 101, ties=True)[3]
    certificate = proof_details(full_rows, graph, words, short_certificate(full_rows))
    print({'short_proof_length': len(certificate) if certificate else None}, flush=True)

    eliminated = eliminate(rows, 83)
    historical = json.loads(W071_RECEIPT.with_name('reversible.json').read_text())
    old = historical['arms']['glyph_only']['biases'][bias]
    assert eliminated == {k: v for k, v in old.items() if k != 'bias'}
    conflicts, _ = comparisons(graph)
    equations = audit.equations(graph, conflicts, ties=False)
    choices = []
    for flips in all_solutions(rows, 83, deadline):
        assert all(sum(flips[c] for c in mask) % 2 == value for mask, value, _ in equations)
        states, observed = quotient(nodes, residue, masks, flips)
        bits = [sum(flips[c] for c in prefix) % 2 for prefix in prefixes]
        legal, independent = literal_machine(graph, bits)
        assert legal and observed == independent and states == sorted(set(zip(graph[1], bits)))
        checked = audit.replay(states, [[*src, c, *dst] for (src, c), dst in observed.items()],
                               words, 101, bias, flips=flips)
        assert checked['reached'] == len(states)
        added = sorted(r for r, bit in states if bit == 1 and (r, 0) in states and r not in split)
        assert len(states) == main['outcomes'][0]['state_cap'] + len(added)
        choices.append((flips, states, observed, added))
    assert len(choices) == 1 << eliminated['free_bits']
    common = set.intersection(*(set(added) for _, _, _, added in choices))
    possible = set.union(*(set(added) for _, _, _, added in choices))
    minimum = min(len(states) for _, states, _, _ in choices)
    receipts = []
    evidence = {}
    for i, (flips, states, observed, added) in enumerate(choices):
        row = {'choice': i, 'flips': ''.join(map(str, flips)), 'state_count': len(states),
               'extra_split_residues': added, 'observed_edges': len(observed), 'tests': []}

        def test(degree):
            check_start = time.process_time()
            answer = complete(states, observed, flips, bias, 101, degree,
                              min(deadline, check_start + 4), node_cap=50000)
            table = answer.pop('rows', None)
            if table is not None:
                replay = audit.replay(states, table, words, 101, bias, degree, observed, flips)
                assert replay['reached'] == len(states)
                answer['replay'] = replay
                if len(states) == minimum and (
                        'highest_at_minimum' not in evidence or degree > evidence['highest_at_minimum']['degree']):
                    evidence['highest_at_minimum'] = {'choice': i, 'degree': degree, 'rows': table}
                if degree == 30 and ('degree_30' not in evidence or len(states) < evidence['degree_30']['states']):
                    evidence['degree_30'] = {'choice': i, 'degree': degree, 'states': len(states), 'rows': table}
            row['tests'].append(dict(answer, degree=degree, cpu_seconds=time.process_time() - check_start))
            return answer

        answer = test(30)
        if len(states) == minimum:
            bounds = answer['bounds']
            mandatory_floor = bounds['overfull_mandatory']
            upper = min(bounds['row_degree_bound'], bounds['averaged_degree_bound'])
            if answer['status'] == 'SAT':
                lower = 30
            else:
                if answer['status'] == 'UNSAT' and mandatory_floor <= 30:
                    upper = min(upper, 29)
                base = test(mandatory_floor) if mandatory_floor <= upper and mandatory_floor != 30 else answer
                lower = mandatory_floor if base['status'] == 'SAT' else None
                if base['status'] == 'UNSAT':
                    upper = mandatory_floor - 1
            while lower is not None and lower < upper and time.process_time() < deadline:
                target = (lower + upper + 1) // 2
                if target == 30 and answer['status'] == 'UNKNOWN':
                    break
                found = test(target)
                if found['status'] == 'SAT':
                    lower = target
                elif found['status'] == 'UNSAT':
                    upper = target - 1
                else:
                    break
            row['max_constant_degree_bounds'] = [lower, upper]
        receipts.append(row)
        print({k: v for k, v in row.items() if k not in ('flips', 'extra_split_residues')}, flush=True)
    record = {'bias': bias, 'controls': controls, 'rank': eliminated['rank'], 'minimum_states': minimum,
              'compulsory_extra_splits': sorted(common), 'possible_extra_splits': sorted(possible),
              'short_proof': certificate, 'choices': receipts, 'witnesses': evidence,
              'cpu_seconds': time.process_time() - start}
    save('frontier', record)


if __name__ == '__main__':
    run()
