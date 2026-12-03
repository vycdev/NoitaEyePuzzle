"""Screen shared flip tables over two nested menus of residue classes."""

from collections import Counter
from itertools import chain, islice, product, repeat
import json
import random
import time

import audit
import local_edges
from joint import (BODY_LENGTHS, CPU_BUDGET, OUT, all_solutions, comparisons, csv_bodies, edges_in_paths,
                   eliminate, graph_from_prefixes, literal_machine, load_bodies, low_pivots,
                   paths_from_reset, save, shallow_words, tabulate, trie)
from local import mask_equations, samples
from reversible import check_reversibility


def build(nodes, graph, bias, modulus, classes):
    states = [0]
    emitted = []
    for node in nodes[1:]:
        r = states[node['parent']]
        c = node['incoming']
        emitted.append((classes[r], c))
        states.append((r + c - bias) % modulus)
    keys = sorted(set(emitted))
    ids = {key: i for i, key in enumerate(keys)}
    masks = [0]
    for node, key in zip(nodes[1:], emitted):
        masks.append(masks[node['parent']] ^ (1 << ids[key]))

    prefixes, residues, _ = graph
    bad, _ = comparisons(graph)
    terms = audit.equations(graph, bad, ties=True)
    assert states == residues
    rows = [(masks[u] ^ masks[v], rhs) for _, rhs, (u, v) in terms]
    parity = []
    for prefix in prefixes:
        counts = Counter((classes[(sum(prefix[:i]) - i * bias) % modulus], c)
                         for i, c in enumerate(prefix))
        parity.append({ids[key] for key, count in counts.items() if count % 2})
    checked = [(parity[u] ^ parity[v], rhs, (u, v)) for _, rhs, (u, v) in terms]
    assert mask_equations(checked) == rows
    return keys, rows, checked


def trace(graph, matrix, bias, modulus):
    prefixes, _, arcs = graph
    residues = [0] * len(prefixes)
    bits = [0] * len(prefixes)
    for u, c, v in arcs:
        r = residues[u]
        residues[v] = (r + c - bias) % modulus
        bits[v] = bits[u] ^ matrix[r][c]
    return residues, bits


def small():
    counts = Counter()
    for words in shallow_words():
        nodes = trie(words)
        for bias in range(3):
            graph = graph_from_prefixes(words, bias, 3)
            bad, _ = comparisons(graph)
            cap = len(set(graph[1])) + len({graph[1][u] for u, _ in bad})
            for classes in ((0, 0, 0), (0, 1, 0), (0, 1, 2)):
                counts['menus'] += 1
                keys, rows, independent = build(nodes, graph, bias, 3, classes)
                expected = set()
                for values in product((0, 1), repeat=(max(classes) + 1) * 3):
                    counts['complete_flip_tables'] += 1
                    matrix = [[values[group * 3 + c] for c in range(3)] for group in classes]
                    residues, bits = trace(graph, matrix, bias, 3)
                    legal, observed = literal_machine(graph, bits)
                    if legal and len(set(zip(residues, bits))) == cap:
                        assert check_reversibility(observed)
                        expected.add(tuple(values[3 * group + c] for group, c in keys))
                assert set(all_solutions(rows, len(keys))) == expected
                certificate = eliminate(rows, len(keys))
                if expected:
                    assert len(expected) == 1 << certificate['free_bits']
                    counts['sat_menus'] += 1
                else:
                    audit.xor_contradiction(independent, certificate)
    return dict(counts)


def check_completed(states, rows, words, bias, matrix, observed=None):
    assert all(matrix[r][c] == a ^ b for r, a, c, _, b in rows)
    return audit.replay(states, rows, words, 101, bias, 30, observed)


def supplied(classes, seed, deadline):
    bias = 100
    states = [(r, bit) for r in range(101) for bit in (0, 1) if (r, bit) != (0, 1)]
    available = set(states)
    matrix = [[int(c != 64 + group % 19) for c in range(83)] for group in classes]
    reserve = {}
    for c in range(64, 83):
        if {row[c] for row in matrix} != {0, 1}:
            continue
        touched = set()
        for flip in (0, 1):
            legal = [(source, ((source[0] + c - bias) % 101, source[1] ^ flip)) for source in states
                     if matrix[source[0]][c] == flip]
            source, target = next((src, dst) for src, dst in legal
                                  if dst in available and src != dst and not {src, dst} & touched)
            reserve[source, c] = target
            touched.update((source, target))
    count_reserved = Counter(src for src, _ in reserve)
    table = dict(reserve)
    for src in states:
        r, bit = src
        choices = [(c, ((r + c - bias) % 101, 1 - bit)) for c in range(bit, 64, 2)]
        valid = [(c, dst) for c, dst in choices if dst in available]
        need = 30 - count_reserved[src]
        assert 0 < need <= len(valid)
        table.update(((src, c), dst) for c, dst in valid[:need])

    paths, by_source = paths_from_reset(table)
    assert set(paths) == available and reserve
    words = [*paths.values(), *((*paths[source], c) for source, c in reserve)]
    rng = random.Random(seed)
    for length in BODY_LENGTHS:
        state = (0, 0)
        word = []
        for _ in range(length):
            glyph, state = rng.choice(by_source[state])
            word.append(glyph)
        words.append(word)
    observed = edges_in_paths(table, words)
    assert reserve.items() <= observed.items()
    checked = check_completed(states, tabulate(table), words, bias, matrix, observed)
    assert checked['reached'] == len(states)
    by_label = Counter(glyph for _, glyph in reserve)
    assert set(by_label.values()) == {2}
    found = local_edges.complete(states, observed, bias, 101, 83, 30, deadline, matrix)
    assert found['status'] == 'SAT'
    replay = check_completed(states, found.pop('rows'), words, bias, matrix, observed)
    return {'classes': len(set(classes)), 'seed': seed, 'multiple_flip_glyphs': sorted(by_label),
            'supplied': checked, 'completed': dict(found, replay=replay)}


def matrix_for(keys, values, classes, representative):
    rng = random.Random(96020 + representative)
    full = {group: [rng.randrange(2) if representative else 0 for _ in range(83)]
            for group in sorted(set(classes))}
    for (group, c), bit in zip(keys, values):
        full[group][c] = bit
    return [full[group] for group in classes]


def run():
    start = time.process_time()
    prior = [json.loads((OUT / (name + '.json')).read_text()) for name in ('screen', 'frontier', 'local')]
    deadline = start + min(180, CPU_BUDGET - sum(receipt['cpu_seconds'] for receipt in prior))
    small_checks = small()
    full_checks = [supplied(tuple(r % k for r in range(101)), seed, deadline)
                   for k, seed in zip((2, 4, 101), range(96120, 96123))]
    print(small_checks, full_checks, flush=True)

    words = csv_bodies()
    assert words == load_bodies()
    nodes = trie(words)
    bias = 83
    graph = graph_from_prefixes(words, bias, 101)
    bad, _ = comparisons(graph)
    split = {graph[1][u] for u, _ in bad}
    menu = []
    for k in (1, 2, 4, 8, 16, 32, 64, 128):
        menu.append((f'modulo_{k}', tuple(r % k for r in range(101))))
        menu.append((f'interval_{k}', tuple(r * k // 128 for r in range(101))))
    menu.extend([
        ('split_individual', tuple(r + 1 if r in split else 0 for r in range(101))),
        ('single_individual', tuple(0 if r in split else r + 1 for r in range(101))),
        ('by_occupancy', tuple(int(r in split) for r in range(101)))])

    results = []
    cached = {}
    witnesses = {}
    for name, classes in menu:
        # Ignore the names of the groups when recognizing duplicated settings.
        index = {}
        normalized = tuple(index.setdefault(group, len(index)) for group in classes)
        if normalized in cached:
            previous = cached[normalized]
            results.append({'name': name, 'same_as': previous['name'], 'status': previous['status'],
                            'classes': previous['classes']})
            continue
        keys, rows, independent = build(nodes, graph, bias, 101, classes)
        cert = eliminate(rows, len(keys))
        verify_system = low_pivots(mask_equations(independent))
        assert (verify_system is None) == (cert['status'] == 'UNSAT')
        row = {'name': name, 'classes': len(set(classes)), 'context_variables': len(keys), 'linear': cert}
        if cert['status'] == 'UNSAT':
            audit.xor_contradiction(independent, cert)
            row['status'] = 'UNSAT'
        else:
            assert cert['rank'] == len(verify_system)
            first = tuple(map(int, cert['variables']))
            representatives = islice(chain(samples(rows, len(keys), cert), repeat(first, 4)), 5)
            row['status'] = 'UNKNOWN'
            row['tests'] = []
            case_deadline = min(deadline, time.process_time() + 10)
            for i, values in enumerate(representatives):
                if time.process_time() >= case_deadline:
                    break
                matrix = matrix_for(keys, values, classes, i)
                residues, bits = trace(graph, matrix, bias, 101)
                states = sorted(set(zip(residues, bits)))
                legal, observed = literal_machine(graph, bits)
                assert legal and check_reversibility(observed) and len(states) == 141
                found = local_edges.complete(states, observed, bias, 101, 83, 30, case_deadline, matrix)
                if found['status'] == 'SAT':
                    table = found.pop('rows')
                    evidence = check_completed(states, table, words, bias, matrix, observed)
                    assert evidence['reached'] == 141
                    found['replay'] = evidence
                    witnesses[name] = {'states': states, 'rows': table, 'representative': i,
                                       'values': ''.join(map(str, values))}
                    row['status'] = 'SAT'
                row['tests'].append(found)
                if row['status'] == 'SAT':
                    break
        cached[normalized] = row
        results.append(row)
        print(name, row['classes'], cert['status'], row['status'], len(row.get('tests', [])), flush=True)
    assert {row['name']: row['status'] for row in results}['modulo_1'] == 'UNSAT'
    # Keep one full witness per ordered menu and the smallest overall.
    selected = {}
    for prefix in ('modulo_', 'interval_', ''):
        subset = sorted((r for r in results if r['name'].startswith(prefix) and r['name'] in witnesses),
                        key=lambda r: (r['classes'], r['name']))
        if subset:
            name = subset[0]['name']
            selected[name] = witnesses[name]
    save('grouped', {'bias': bias, 'controls': {'tiny': small_checks, 'full': full_checks},
                     'outcomes': results, 'witnesses': selected,
                     'cpu_seconds': time.process_time() - start})


if __name__ == '__main__':
    run()
