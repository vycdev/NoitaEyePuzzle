"""Check whether both extended catalogues admit one shared contradiction."""

from collections import defaultdict
from itertools import combinations
import json
from time import process_time

from run357 import CATALOGUE_CPU, RESULTS, TARGET, eye_models, save
from commute_linear import BudgetReached
from integer_lift import check_lift, lifted_tree
from model import Model
from replay import rebuild, replay
from reset_graph import eye_inputs, replay_incidence
from sensitivity import cell_index, union_words
from short_proof import check_small_proof, extract
from solve import search


CATALOGUES = ('september_100_3', 'constructive_100_2')


def alternate_words(rows, links):
    graph = defaultdict(set)
    for a, b in links:
        graph[a].add(b)
        graph[b].add(a)
    labels = {}
    for p, row in enumerate(rows):
        for t in range(len(row) + 1):
            root = (p, t)
            if root in labels:
                continue
            labels[root] = cell_index(root)
            pending = [root]
            while pending:
                for x in graph[pending.pop()]:
                    if x not in labels:
                        labels[x] = cell_index(root)
                        pending.append(x)
    return tuple(tuple(labels[p, t] for t in range(1, len(row) + 1)) for p, row in enumerate(rows))


def independent_links(csv, catalogue):
    incidence = replay_incidence(csv, catalogue, 'anchor', TARGET, False)
    links = defaultdict(set)
    for key, column in incidence.columns.items():
        for a, b in combinations(sorted(column), 2):
            links[a, b].add(key)
    return dict(links)


def datasets():
    _, csv = eye_inputs()
    routes, backups, sample = [], [], None
    for name in CATALOGUES:
        primary, independent, graph, catalogue, _ = eye_models(name)
        if sample is None:
            sample = (primary.rows, independent.rows)
        assert sample == (primary.rows, independent.rows)
        candidates = {pair: {key for key in sources if key[0][key[1]] != '.'}
                      for pair, sources in graph.edges.items()}
        routes.append({pair: keys for pair, keys in candidates.items() if keys})
        backup = independent_links(csv, catalogue)
        assert routes[-1] == backup
        backups.append(backup)
    assert sample is not None
    return sample, routes, backups


def main():
    start = process_time()
    stages = ('', '_paths', '_short', '_sensitivity', '_integer', '_quadratic', '_torsion', '_minimum', '_domains')
    remaining = []
    for name in CATALOGUES:
        used = sum(json.loads((RESULTS / f'{name}{suffix}.json').read_text())['cpu_seconds']
                   for suffix in stages if (RESULTS / f'{name}{suffix}.json').exists())
        remaining.append(CATALOGUE_CPU - used - 8)
    budget = min(40, *remaining)
    assert budget > 5
    sample, routes, backups = datasets()
    common = set(routes[0]) & set(routes[1])
    strictly_common = {pair for pair in common if routes[0][pair] & routes[1][pair]}
    receipts = []
    for idx, (strict, active) in enumerate(((False, common), (True, strictly_common)), 1):
        local_start = process_time()
        selected = set(backups[0]) & set(backups[1])
        if strict:
            selected = {pair for pair in selected if backups[0][pair] & backups[1][pair]}
        assert active == selected
        words = union_words(sample[0], active)
        alternate = alternate_words(sample[1], selected)
        assert words == alternate
        m, other = Model(words, sample[0], 83), rebuild(alternate, sample[1], 83)
        assert m.steps == other.steps and m.clauses == other.clauses
        case_end = start + budget * idx / 2
        result = search(m, False, case_end - 4)
        try:
            result['replay'] = replay(other, result, False, case_end - 2)
        except BudgetReached:
            result['unreplayed_status'] = result['status']
            result['status'] = 'UNKNOWN'
            result['replay'] = None
        case = {'identical_source_required': strict, 'original_links': len(active), 'actions': len(m.actions),
                'raw_clauses': len(m.clauses), 'unsigned': result}
        if result['status'] == 'UNSAT' and 'proof' in result:
            small = extract(m, result, active)
            assert set(small['links']) <= selected

            def origins(a, b):
                key = (a, b)
                if strict:
                    return backups[0][key] & backups[1][key]
                return backups[0][key] | backups[1][key]

            verified = check_small_proof(other, small, origins)
            assigned = [[a, b, sorted(backups[0][a, b]), sorted(backups[1][a, b])]
                        for a, b in small['links']]
            lift = lifted_tree(m, small['proof'])
            multipliers = check_lift(other, small['proof'], lift)
            case.update(core=small, core_replay=verified, provenance=assigned, integer=lift, multipliers=multipliers)
        case['cpu_seconds'] = process_time() - local_start
        receipts.append(case)
    spent = process_time() - start
    assert spent < budget
    save('intersection', {'catalogues': CATALOGUES, 'scopes': receipts, 'cpu_seconds': spent})
    print([(entry['original_links'], entry['unsigned']['status'], entry.get('multipliers'))
           for entry in receipts], spent)


if __name__ == '__main__':
    main()
