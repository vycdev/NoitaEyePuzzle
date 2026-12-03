"""Separate preset class schedules from freely grouped residue schedules."""

from bisect import bisect_right
from collections import Counter
from itertools import chain, combinations, islice, permutations, product, repeat
import json
import random
import time

import audit
import local_edges
from grouped import build, check_completed, matrix_for, trace
from joint import (CPU_BUDGET, OUT, comparisons, csv_bodies, eliminate, graph_from_prefixes,
                   literal_machine, load_bodies, low_pivots, save, shallow_words, trie)
from local import samples
from reversible import check_reversibility


def reduced(mask, value, pivots, preserve_free=False, staged=None):
    free = 0
    while mask:
        low = mask & -mask
        pivot = pivots.get(low)
        if pivot is None and staged is not None:
            pivot = staged.get(low)
        if pivot is not None:
            row, rhs = pivot
            mask ^= row
            value ^= rhs
        else:
            if not preserve_free:
                return mask, value
            free |= low
            mask ^= low
    return free, value


def context_forms(graph, modulus):
    prefixes, residues, arcs = graph
    bad, _ = comparisons(graph)
    needed = [(u, v, rhs) for _, rhs, (u, v) in audit.equations(graph, bad, ties=True)]
    rows = [((1 << u) ^ (1 << v), rhs) for u, v, rhs in needed]
    rows.append((1, 0))
    contexts = {}
    for u, c, v in arcs:
        flip = (1 << u) ^ (1 << v)
        first = contexts.setdefault((residues[u], c), flip)
        rows.append((first ^ flip, 0))
    base = low_pivots(rows)
    forms = None
    if base is not None:
        forms = [{} for _ in range(modulus)]
        for (r, c), mask in sorted(contexts.items()):
            forms[r][c] = reduced(mask, 0, base, preserve_free=True)
    return forms, needed


def insert(forms, known, basis):
    changed = {}
    for c, (mask, value) in forms.items():
        if c in known:
            previous, rhs = known[c]
            row, result = reduced(mask ^ previous, value ^ rhs, basis, staged=changed)
            if row:
                changed[row & -row] = (row, result)
            elif result:
                return None
    return changed


def can_share(forms, classes):
    if forms is None:
        return False
    known = [{} for _ in set(classes)]
    basis = {}
    for group, context in zip(classes, forms):
        trial = insert(context, known[group], basis)
        if trial is None:
            return False
        basis.update(trial)
        known[group].update(context)
    return True


def physical(arcs, needed, node_count, classes, label_count):
    masks = [0] * node_count
    for u, c, v, residue in arcs:
        masks[v] = masks[u] ^ (1 << (label_count * classes[residue] + c))
    rows = [(masks[u] ^ masks[v], rhs) for u, v, rhs in needed]
    return eliminate(rows, label_count * len(set(classes)))['status'] == 'SAT'


def greedy(forms, order):
    known = []
    assigned = [None] * len(forms)
    basis = {}
    for r in order:
        context = forms[r]
        for group, used in enumerate(known):
            trial = insert(context, used, basis)
            if trial is not None:
                basis.update(trial)
                used.update(context)
                assigned[r] = group
                break
        else:
            assigned[r] = len(known)
            known.append(dict(context))
    normalized = {}
    return tuple(normalized.setdefault(group, len(normalized)) for group in assigned)


def controls():
    counts = Counter()
    partitions = ((0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1), (0, 1, 2))
    for words in shallow_words():
        for bias in range(3):
            graph = graph_from_prefixes(words, bias, 3)
            prefixes, residues, arcs = graph
            bad, _ = comparisons(graph)
            cap = len(set(residues)) + len({residues[u] for u, _ in bad})
            forms, _ = context_forms(graph, 3)
            # Use canonical prefixes themselves to construct the parity rows for
            # the physical encoding, with the same structural state lower bound.
            rows = [(u, v, rhs) for _, rhs, (u, v) in audit.equations(graph, bad, ties=True)]
            prefix_list = list(prefixes)
            absolute = [(u, c, v, (sum(word) - bias * len(word)) % 3)
                        for (u, c, v) in arcs for word in (prefix_list[u],)]
            admissible = set()
            for classes in partitions:
                result = physical(absolute, rows, len(prefixes), classes, 3)
                assert result == can_share(forms, classes)
                saw = False
                for values in product((0, 1), repeat=(max(classes) + 1) * 3):
                    matrix = [[values[group * 3 + c] for c in range(3)] for group in classes]
                    _, bits = trace(graph, matrix, bias, 3)
                    legal, observed = literal_machine(graph, bits)
                    if legal and len(set(zip(residues, bits))) == cap:
                        assert check_reversibility(observed)
                        saw = True
                    counts['complete_flip_tables'] += 1
                assert result == saw
                if saw:
                    admissible.add(classes)
                counts['partition_cases'] += 1
            if admissible:
                minimum = min(len(set(c)) for c in admissible)
                for order in permutations(range(3)):
                    candidate = greedy(forms, order)
                    assert candidate in admissible
                    counts['greedy_orders'] += 1
                    counts['greedy_suboptimal'] += len(set(candidate)) > minimum
    return dict(counts)


def attempt(nodes, graph, words, bias, classes, deadline):
    keys, rows, independent = build(nodes, graph, bias, 101, classes)
    solution = eliminate(rows, len(keys))
    assert solution['status'] == 'SAT' and len(low_pivots(rows)) == solution['rank']
    first = tuple(map(int, solution['variables']))
    settings = islice(chain(samples(rows, len(keys), solution), repeat(first, 4)), 5)
    run = {'classes': classes, 'number_of_classes': len(set(classes)), 'tested': []}
    for i, values in enumerate(settings):
        if time.process_time() >= deadline:
            break
        matrix = matrix_for(keys, values, classes, i)
        residues, bits = trace(graph, matrix, bias, 101)
        states = sorted(set(zip(residues, bits)))
        legal, observed = literal_machine(graph, bits)
        assert legal and check_reversibility(observed) and len(states) == 141
        assert all(sum(values[j] for j in terms) % 2 == rhs for terms, rhs, _ in independent)
        outcome = local_edges.complete(states, observed, bias, 101, 83, 30, deadline, matrix)
        run['tested'].append(outcome)
        if outcome['status'] == 'SAT':
            table = outcome.pop('rows')
            outcome['replay'] = check_completed(states, table, words, bias, matrix, observed)
            assert outcome['replay']['reached'] == 141
            witness = {'states': states, 'rows': table, 'representative': i, 'matrix': matrix}
            return run, witness
    return run, None


def intervals(geometry, nodes, graph, words, deadline):
    forms, needed, arcs = geometry
    receipts = []
    witnesses = []
    for count in (2, 3):
        case_start = time.process_time()
        visited = 0
        compatible = []
        tested = []
        for cuts in combinations(range(1, 101), count - 1):
            if time.process_time() >= deadline:
                break
            classes = tuple(bisect_right(cuts, r) for r in range(101))
            result = can_share(forms, classes)
            assert result == physical(arcs, needed, len(nodes), classes, 83)
            visited += 1
            if result:
                compatible.append(cuts)
                if len(tested) < 4:
                    run, witness = attempt(nodes, graph, words, 83, classes, min(deadline, time.process_time() + 10))
                    tested.append(dict(run, cuts=cuts))
                    if witness is not None and not any(w['interval_count'] == count for w in witnesses):
                        witnesses.append(dict(witness, cuts=cuts, interval_count=count))
        total = 100 if count == 2 else 4950
        receipts.append({'intervals': count, 'checked': visited, 'compatible_cut_sets': compatible,
                         'unknown': total - visited, 'tested_completion': tested,
                         'cpu_seconds': time.process_time() - case_start})
        print('intervals', count, 'visited', visited, 'compatible', len(compatible), flush=True)
    return {'menu': receipts, 'witnesses': witnesses}


def arbitrary(geometry, nodes, graph, words, deadline):
    forms, needed, arcs = geometry
    classes = Counter()
    partitions = set()
    for seed in [None, *range(96200, 96712)]:
        if time.process_time() >= deadline:
            break
        order = list(range(101))
        if seed is not None:
            random.Random(seed).shuffle(order)
        groups = greedy(forms, order)
        assert can_share(forms, groups)
        partitions.add(groups)
        classes[len(set(groups))] += 1
    print('greedy', dict(sorted(classes.items())), flush=True)
    tested = []
    best = None
    chosen = sorted(partitions, key=lambda group: (len(set(group)), group))[:8]
    for groups in chosen:
        if time.process_time() >= deadline:
            break
        assert physical(arcs, needed, len(nodes), groups, 83)
        run, witness = attempt(nodes, graph, words, 83, groups, min(deadline, time.process_time() + 10))
        tested.append(run)
        if witness is not None and best is None:
            best = dict(witness, classes=groups, number_of_classes=len(set(groups)))
        print('arbitrary representative', len(set(groups)), witness is not None, flush=True)
    return {'partitions_by_class_count': dict(classes), 'distinct': len(partitions),
            'tried_completion': tested, 'best_witness': best}


def main():
    const = time.process_time()
    checked = controls()
    print(checked, flush=True)
    receipts = [json.loads((OUT / (name + '.json')).read_text())
                for name in ('screen', 'frontier', 'local', 'grouped')]
    deadline = const + CPU_BUDGET - sum(report['cpu_seconds'] for report in receipts)
    words = csv_bodies()
    assert words == load_bodies()
    nodes = trie(words)
    graph = graph_from_prefixes(words, 83, 101)
    forms, _ = context_forms(graph, 101)
    prefixes, _, arcs = graph
    bad, _ = comparisons(graph)
    needed = [(u, v, rhs) for _, rhs, (u, v) in audit.equations(graph, bad, ties=True)]
    absolute_residues = [(sum(prefix) - 83 * len(prefix)) % 101 for prefix in prefixes]
    geometry = forms, needed, [(u, c, v, absolute_residues[u]) for u, c, v in arcs]
    result = {'bias': 83, 'controls': checked,
              'intervals': intervals(geometry, nodes, graph, words, min(deadline, time.process_time() + 480)),
              'arbitrary': arbitrary(geometry, nodes, graph, words, min(deadline, time.process_time() + 300))}
    result['cpu_seconds'] = time.process_time() - const
    save('classes', result)


if __name__ == '__main__':
    main()
