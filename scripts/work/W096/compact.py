"""Repack the six-class witness using fewer shared flip tables."""

from collections import Counter
import json
import random
import time

from boundary import ranked_greedy, repack, residual_assignment
from classes import attempt, can_share, context_forms
from joint import CPU_BUDGET, OUT, csv_bodies, graph_from_prefixes, load_bodies, save, trie


def shrink(nodes, graph, words, initial, target, deadline):
    forms, _ = context_forms(graph, 101)
    stats = Counter()
    seen = set()
    tests = []

    def try_completion(groups):
        if groups in seen:
            return None
        seen.add(groups)
        assert len(set(groups)) <= target and can_share(forms, groups)
        details, table = attempt(nodes, graph, words, 83, groups, min(deadline, time.process_time() + 10))
        tests.append(details)
        if table is not None:
            return dict(table, classes=groups, number_of_classes=len(set(groups)))
        return None

    for pair in (False, True):
        for dropped in sorted(set(initial)):
            cleared = [g for g in sorted(set(initial)) if g != dropped] if pair else [None]
            for other in cleared:
                if time.process_time() >= deadline:
                    return stats, tests, None
                status, count, partition = repack(forms, target, residual_assignment(initial, dropped, other),
                                                  min(deadline, time.process_time() + 2), 10000)
                stats[status] += 1
                stats['repack_nodes'] += count
                if partition is not None:
                    table = try_completion(partition)
                    if table is not None:
                        return stats, tests, table
    for i in range(384):
        if time.process_time() >= deadline:
            break
        seed = 97900 + 400 * (5 - target) + i
        partition = ranked_greedy(forms, random.Random(seed), target)
        stats['ranked_orders'] += 1
        if partition is not None:
            stats['ranked_compatible'] += 1
            table = try_completion(partition)
            if table is not None:
                return stats, tests, table
    return stats, tests, None


def main():
    started = time.process_time()
    names = ('screen', 'frontier', 'local', 'grouped', 'classes', 'occupancy', 'boundary')
    prior = {name: json.loads((OUT / (name + '.json')).read_text()) for name in names}
    deadline = started + min(260, CPU_BUDGET - sum(r['cpu_seconds'] for r in prior.values()))
    words = csv_bodies()
    assert words == load_bodies()
    nodes = trie(words)
    graph = graph_from_prefixes(words, 83, 101)
    initial = prior['boundary']['six_classes']['witness']['classes']
    outcomes = []
    best = None
    while len(set(initial)) > 2 and time.process_time() < deadline:
        target = len(set(initial)) - 1
        stats, tests, witness = shrink(nodes, graph, words, initial, target, deadline)
        outcomes.append({'target': target, 'search': dict(stats), 'tests': tests,
                         'witness_found': witness is not None})
        print(outcomes[-1] | {'tests': len(tests)}, flush=True)
        if witness is None:
            break
        best, initial = witness, witness['classes']
    save('compact', {'outcomes': outcomes, 'best': best,
                     'cpu_seconds': time.process_time() - started})


if __name__ == '__main__':
    main()
