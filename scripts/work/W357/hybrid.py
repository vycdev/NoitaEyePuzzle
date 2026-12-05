"""Conditional quadratic contradictions for the two hard sensitivity scopes."""

import argparse
from collections import Counter
import json
from time import process_time

from run357 import CATALOGUE_CPU, RESULTS, TARGET, eye_models, save
from commute_linear import BudgetReached, Echelon, checkpoint
from geometry import independent_wedges, wedge_row
from model import Model
from quadratic import check_projection, project, reduce_rows
from replay import rebuild
from reset_graph import eye_inputs, replay_incidence
from sensitivity import encode, incidence_words, union_words
from w357_controls import chart_oracle, literal_oracle


EXTENDED = ('september_100_3', 'constructive_100_2')


def condition(model, deadline=float('inf'), root_projection=None):
    incident = Counter(col for i in range(len(model.clauses))
                       for side in (0, 1) for col in model.branch(i, side)[0])
    base_wedges = independent_wedges(model)
    statistics = Counter()

    def select(path, projection):
        base = Echelon(model.prime)
        checked = [step['wedge'] for step in projection.get('additions', ())]
        for wedge in (*base_wedges, *checked):
            base.insert(wedge_row(wedge, model.prime))
        for clause, sign in path:
            base.insert(model.branch(clause, sign)[0])
        chosen = {clause for clause, _ in path}
        eligible = []
        for clause in range(len(model.clauses)):
            if clause in chosen:
                continue
            reduced = [reduce_rows(base, model.branch(clause, s)[0]) for s in (0, 1)]
            if all(reduced):
                eligible.append((sum(map(len, reduced)), -sum(incident[c] for row in reduced for c in row), clause))
        return min(eligible)[-1] if eligible else None

    def visit(path=(), supplied=None):
        if process_time() >= deadline or statistics['projections'] >= 127:
            statistics['aggregate_capped'] += 1
            return ['open', 'aggregate_capped'], False
        statistics['projections'] += supplied is None
        projected = (project(model, min(deadline, process_time() + 2), path) if supplied is None else supplied)
        state = projected['status']
        statistics['projected_' + state] += 1
        if state == 'UNSAT':
            return ['negative', projected], True
        if len(path) == 6:
            statistics['depth_capped'] += 1
            return ['open', 'depth_capped'], False
        chosen = select(path, projected)
        if chosen is None:
            statistics['no_nontrivial_split'] += 1
            return ['open', 'no_nontrivial_split'], False
        plus, left = visit((*path, (chosen, 0)))
        minus, right = visit((*path, (chosen, 1)))
        return ['split', chosen, plus, minus], left and right

    tree, all_closed = visit(supplied=root_projection)
    return {'status': 'UNSAT' if all_closed else 'UNKNOWN', 'stats': statistics, 'tree': tree}


def verify(model, output, deadline=float('inf')):
    totals = Counter()

    def visit(node, path):
        checkpoint(deadline)
        kind, *data = node
        if kind == 'negative':
            result = data[0]
            assert result['status'] == 'UNSAT'
            checked = check_projection(model, result, deadline, path)
            totals['leaves'] += 1
            totals['quadratic_terms'] += checked['replayed_terms']
            return True
        if kind == 'open':
            totals['open'] += 1
            return False
        assert kind == 'split'
        clause, plus, minus = data
        assert 0 <= clause < len(model.clauses) and clause not in {i for i, _ in path}
        a = visit(plus, (*path, (clause, 0)))
        b = visit(minus, (*path, (clause, 1)))
        return a and b

    result = visit(output['tree'], ())
    assert result == (output['status'] == 'UNSAT')
    return dict(totals)


def controls():
    start = process_time()
    count = Counter()
    menu, possible, _ = literal_oracle(5)
    for i, j in sorted(possible)[::11]:
        words = (menu[i], menu[j])
        for rows in sorted(possible[i, j])[::4]:
            m = Model(words, rows, 5)
            alternate = rebuild(words, rows, 5)
            root = project(m)
            result = condition(m, root_projection=root)
            verify(alternate, result)
            possible_chart = chart_oracle(words, rows, 5)
            assert result['status'] != 'UNSAT' or not possible_chart
            count[str(possible_chart) + '_' + result['status']] += 1
            count['new_after_conditioning'] += result['status'] == 'UNSAT' and root['status'] == 'OPEN'
    assert count['new_after_conditioning'] > 0
    return {'oracle_counts': count, 'cpu_seconds': process_time() - start}


def run(catalogue):
    start = process_time()
    stems = ('', '_paths', '_short', '_sensitivity', '_integer', '_quadratic', '_torsion', '_minimum',
             '_domains', '_sparse_controls')
    prior = sum(json.loads((RESULTS / f'{catalogue}{suffix}.json').read_text())['cpu_seconds']
                for suffix in stems if (RESULTS / f'{catalogue}{suffix}.json').exists())
    prior += sum(json.loads((RESULTS / f'{stem}.json').read_text())['cpu_seconds']
                 for stem in ('intersection', 'intersection_torsion'))
    budget = min(160, CATALOGUE_CPU - prior - 8)
    assert budget > 15
    domain_out = json.loads((RESULTS / f'{catalogue}_domains.json').read_text())
    assert domain_out['result']['status'] == 'UNKNOWN'
    dropped = domain_out['dropped']
    diagnostics = json.loads((RESULTS / f'{catalogue}_quadratic.json').read_text())
    root, = [value['projection'] for value in diagnostics['results'] if value['scope'] == dropped]
    assert root['status'] in ('OPEN', 'UNKNOWN')
    primary, independent, graph, patterns, _ = eye_models(catalogue)
    _, csv = eye_inputs()
    kept = {p.signature for i, p in enumerate(patterns) if i not in dropped}
    csv_graph = replay_incidence(csv, patterns, 'all', TARGET, False)
    alternate, links = incidence_words(independent.rows, csv_graph, kept, False)
    direct = {pair for pair, sources in graph.edges.items() if any(p in kept for p, _ in sources)}
    words = union_words(primary.rows, direct)
    assert links.keys() == direct and words == alternate
    m = Model(words, primary.rows, primary.prime)
    backup = rebuild(alternate, independent.rows, independent.prime)
    result = condition(m, start + budget - 10, root)
    try:
        verification = verify(backup, result, start + budget - 1)
    except BudgetReached:
        result['unreplayed_status'] = result['status']
        result['status'] = 'UNKNOWN'
        verification = None
    result['encoded_proof'] = encode(result.pop('tree'))
    spent = process_time() - start
    assert spent < budget
    save(f'{catalogue}_hybrid', {'catalogue': catalogue, 'dropped': dropped, 'projection': result,
                                'replay': verification, 'cpu_seconds': spent})
    print(catalogue, result['status'], dict(result['stats']), verification, spent)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', *EXTENDED))
    name = parser.parse_args().stage
    if name == 'controls':
        save('hybrid_controls', controls())
    else:
        run(name)


if __name__ == '__main__':
    main()
