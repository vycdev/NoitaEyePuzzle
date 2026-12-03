"""Probe saturation and a six-table construction for the relaxed 141-state model."""

from collections import Counter
import json
import random
import time

import audit
import local_edges
from classes import attempt, can_share, context_forms, insert
from joint import (CPU_BUDGET, OUT, comparisons, csv_bodies, expand_low_pivots, graph_from_prefixes,
                   literal_machine, load_bodies, low_pivots, save, shallow_words, trie)
from local import local_model
from reversible import check_reversibility


def normalize(assignment):
    seen = {}
    return tuple(seen.setdefault(group, len(seen)) for group in assignment)


def seed_groups(forms, groups, initial):
    known = [{} for _ in range(groups)]
    basis = {}
    for r, group in enumerate(initial):
        if group is not None:
            more = insert(forms[r], known[group], basis)
            assert more is not None
            basis.update(more)
            known[group].update(forms[r])
    return known, basis


def repack(forms, groups, initial, deadline=float('inf'), node_cap=float('inf')):
    known, basis = seed_groups(forms, groups, initial)
    remaining = [r for r, group in enumerate(initial) if group is None]
    nodes = 0

    def search(assignment, unfinished, templates, pivots):
        nonlocal nodes
        if nodes >= node_cap or time.process_time() >= deadline:
            raise TimeoutError
        nodes += 1
        if not unfinished:
            return normalize(assignment)
        best = None
        for r in unfinished:
            viable = []
            used_empty = False
            for group, wanted in enumerate(templates):
                if not wanted and used_empty:
                    continue
                used_empty |= not wanted
                added = insert(forms[r], wanted, pivots)
                if added is not None:
                    viable.append((len(added), group, added))
            if not viable:
                return None
            if best is None or len(viable) < len(best[1]):
                best = (r, viable)
        r, viable = best
        next_unfinished = [j for j in unfinished if j != r]
        for _, group, added in sorted(viable, key=lambda x: x[:2]):
            next_templates = templates.copy()
            next_templates[group] = templates[group] | forms[r]
            next_assigned = assignment.copy()
            next_assigned[r] = group
            result = search(next_assigned, next_unfinished, next_templates, pivots | added)
            if result is not None:
                return result
        return None

    try:
        candidate = search(list(initial), remaining, known, basis)
    except TimeoutError:
        return 'UNKNOWN', nodes, None
    return ('SAT' if candidate is not None else 'UNSAT_FOR_REPACK'), nodes, candidate


def controls():
    counts = Counter()
    partitions = ((0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1))
    for words in shallow_words():
        for bias in range(3):
            forms, _ = context_forms(graph_from_prefixes(words, bias, 3), 3)
            expected = {p for p in partitions if can_share(forms, p)}
            counts['tries_at_bias'] += 1
            if forms is None:
                assert not expected
                counts['empty_local_model'] += 1
                continue
            status, nodes, candidate = repack(forms, 2, [0, None, None])
            assert (status == 'SAT') == bool(expected)
            if candidate is not None:
                assert candidate in expected
            counts['repack_nodes'] += nodes
    return dict(counts)


def saturation(nodes, graph, words, local, deadline):
    bad, _ = comparisons(graph)
    equations, _, pins = local_model(nodes, graph, bad, 83, 101)
    pivots = low_pivots(equations)
    free = [1 << i for i in range(len(nodes)) if (1 << i) not in pivots]
    first = tuple(map(int, local['outcomes']['residue_glyph']['linear']['variables']))
    rng = random.Random(97201)

    def sample():
        yield first
        for _ in range(63):
            mask = expand_low_pivots(pivots, sum(bit for bit in free if rng.randrange(2)))
            yield tuple((mask >> i) & 1 for i in range(len(nodes)))

    _, residues, _ = graph
    best = 30
    checks = Counter()
    evidence = None
    for i, bits in enumerate(sample()):
        if time.process_time() >= deadline:
            break
        assert all(bits[u] == 0 for u in pins)
        states = sorted(set(zip(residues, bits)))
        legal, observed = literal_machine(graph, bits)
        assert legal and len(states) == 141 and check_reversibility(observed)
        checks['representatives'] += 1
        for goal in (37, 36):
            if goal <= best or time.process_time() >= deadline:
                continue
            result = local_edges.complete(states, observed, 83, 101, 83, goal,
                                          min(deadline, time.process_time() + 4), sweeps=24)
            checks[f'degree_{goal}_{result["status"]}'] += 1
            if result['status'] != 'SAT':
                continue
            rows = result.pop('rows')
            replay = audit.replay(states, rows, words, 101, 83, goal, observed)
            assert replay['reached'] == 141
            best = goal
            evidence = {'degree': goal, 'representative': i, 'bits': ''.join(map(str, bits)),
                        'rows': rows, 'states': states, 'result': dict(result, replay=replay)}
            print('maximum degree witness', best, 'representative', i, flush=True)
        if best == 37:
            break
    return {'checks': dict(checks), 'bounds': [best, 37], 'witness': evidence}


def residual_assignment(groups, dropped, cleared):
    indices = sorted(set(groups) - {dropped})
    return [None if g in (dropped, cleared) else indices.index(g) for g in groups]


def ranked_greedy(forms, rng, count):
    order = list(range(len(forms)))
    rng.shuffle(order)
    assignment = [None] * len(forms)
    for g, r in enumerate(order[:count]):
        assignment[r] = g
    known, basis = seed_groups(forms, count, assignment)
    for r in order[count:]:
        candidates = []
        for g, wanted in enumerate(known):
            more = insert(forms[r], wanted, basis)
            if more is not None:
                candidates.append((len(more), rng.random(), g, more))
        if not candidates:
            return None
        _, _, g, more = min(candidates)
        basis.update(more)
        known[g].update(forms[r])
        assignment[r] = g
    return normalize(assignment)


def six_classes(nodes, graph, words, initial, deadline):
    forms, _ = context_forms(graph, 101)
    trials = Counter()
    considered = set()
    tested = []

    def check(groups):
        if groups in considered or time.process_time() >= deadline:
            return None
        assert len(set(groups)) <= 6 and can_share(forms, groups)
        considered.add(groups)
        result, table = attempt(nodes, graph, words, 83, groups, min(deadline, time.process_time() + 10))
        tested.append(result)
        return dict(table, classes=groups, number_of_classes=len(set(groups))) if table is not None else None

    witness = None
    for twice in (False, True):
        for source in initial:
            for dropped in range(7):
                cleared_groups = [g for g in range(7) if g != dropped] if twice else [None]
                for cleared in cleared_groups:
                    if witness is not None or time.process_time() >= deadline:
                        break
                    constraints = residual_assignment(source, dropped, cleared)
                    status, nodes_seen, packed = repack(forms, 6, constraints,
                                                       min(deadline, time.process_time() + 2), 10000)
                    trials[f'repacking_{status}'] += 1
                    trials['repacking_nodes'] += nodes_seen
                    if packed is not None:
                        witness = check(packed)
        if witness is not None or time.process_time() >= deadline:
            break
    if witness is None:
        for seed in range(97100, 97484):
            if time.process_time() >= deadline:
                break
            packed = ranked_greedy(forms, random.Random(seed), 6)
            trials['ranked_orders'] += 1
            if packed is not None:
                trials['ranked_linear_witnesses'] += 1
                witness = check(packed)
                if witness is not None:
                    break
    print('six-class search', dict(trials), 'completed', witness is not None, flush=True)
    return {'search': dict(trials), 'distinct_linear': len(considered),
            'completion_tests': tested, 'witness': witness}


def main():
    started = time.process_time()
    checked = controls()
    print(checked, flush=True)
    names = ('screen', 'frontier', 'local', 'grouped', 'classes', 'occupancy')
    historical = {name: json.loads((OUT / (name + '.json')).read_text()) for name in names}
    remaining = CPU_BUDGET - sum(report['cpu_seconds'] for report in historical.values())
    deadline = started + remaining
    words = csv_bodies()
    assert words == load_bodies()
    nodes = trie(words)
    graph = graph_from_prefixes(words, 83, 101)
    initial = [tuple(row['classes']) for row in historical['classes']['arbitrary']['tried_completion']]
    assert len(initial) == 8 and all(len(set(classes)) == 7 for classes in initial)
    limit = min(deadline, time.process_time() + 260)
    high = saturation(nodes, graph, words, historical['local'], limit)
    print('degree search', high['checks'], high['bounds'], flush=True)
    few = six_classes(nodes, graph, words, initial, min(deadline, time.process_time() + 280))
    save('boundary', {'controls': checked, 'saturation': high, 'six_classes': few,
                      'cpu_seconds': time.process_time() - started})


if __name__ == '__main__':
    main()
