"""Reconcile eight guaranteed name forecasts with chart-independent row coverage."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from time import process_time

from model import BULK, DEPTH, P, RESERVE, RESULTS, ROOT, CpuCap, cpu_cap, read_json, write_json
from geometry import possible_report_points, traded_row
from w317_replay import literal, rename
from w335 import charts, iter_bits
from w352_replay import permitted

import sys
sys.path.insert(0, str(ROOT))
from scripts.work.W317.queries import optimum
from scripts.work.W352.schedule import candidate_graph, choose_frontier, shape

COHORTS = {'original': BULK, 'fresh': BULK / 'hard_visible'}
MENU = charts(P)
PAIRS = tuple(combinations(range(P), 2))
MAXIMUM_CPU = 300


def slots_for(names):
    count = len(names)
    if not count:
        return [0]*DEPTH, []
    duplicated = min(count, DEPTH-count)
    repeated = sorted(list(names[:duplicated])*2+[names[0]]*max(0, DEPTH-2*count))
    return repeated, list(names[duplicated:])


def assign_rows(rows, labels, grid, allowed):
    available = {(row, z): row*P+grid[row*P:(row+1)*P].index(z) for row in rows for z in set(labels)}
    matched = {}

    def augment(slot, seen):
        z = labels[slot]
        for row in rows:
            if row in seen or available[row, z] not in allowed:
                continue
            seen.add(row)
            if row not in matched or augment(matched[row], seen):
                matched[row] = slot
                return True
        return False

    if not all(augment(slot, set()) for slot in range(len(labels))):
        return None
    result = [None]*len(labels)
    for row, slot in matched.items():
        result[slot] = available[row, labels[slot]]
    return result


def plan_one(packet, fitted):
    status, grid, cube = shape(packet, fitted)
    if status != 'affine_cubic':
        return {'status': status}
    form, chart_mask = cube
    reserves = tuple(grid[x*P+y] for x, y in RESERVE)
    menu = tuple(MENU[i] for i in iter_bits(chart_mask))
    names = optimum(menu, reserves, 8, P)
    if len(names) > DEPTH:
        return {'status': 'names_exceed_budget', 'names': len(names)}
    repeated, singleton = slots_for(names)
    assert len(repeated)+len(singleton) == DEPTH
    assert len(repeated) == (min(DEPTH, 2*(DEPTH-len(names))) if names else DEPTH)
    cells = tuple(map(tuple, packet['cells']))
    fit_rows = {x for x, _ in possible_report_points(cells)}
    edges, masks = candidate_graph(grid, cells, packet['labels'], fitted['row_repairs'], fit_rows)
    allowed = permitted(cells)
    frontier = choose_frontier(P, fit_rows, edges, len(repeated))
    best_b, best = min(frontier.items(), key=lambda item: (-item[1]['covered'], -item[0], item[1]['rows']))
    robust_rows = best['rows']
    repeated_points = assign_rows(robust_rows, repeated, grid, set(allowed))
    if repeated_points is None:
        return {'status': 'coordinate_match_failed', 'names': len(names)}
    singleton_points = [next(point for point in allowed if grid[point] == z) for z in singleton]
    points = repeated_points+singleton_points
    assert len(set(points)) == DEPTH
    assert [grid[point] for point in points] == repeated+singleton
    groups = defaultdict(list)
    for point in repeated_points:
        groups[grid[point]].append(divmod(point, P))
    assert all(len(block) >= 2 for block in groups.values())
    covered = 0
    for pair in PAIRS:
        touched = bool(set(robust_rows).intersection(pair))
        differing_group = any(len({grid[traded_row(x, pair)*P+y] for x, y in block}) > 1
                              for block in groups.values())
        assert touched == differing_group
        covered += touched and bool(masks[pair]) and bool(fit_rows.intersection(pair))
    assert best['covered'] == covered
    literal_chart_branches = defaultdict(list)
    for chart in menu:
        response = tuple(rename(chart, literal(form, *divmod(point, P))) for point in points)
        literal_chart_branches[response].append(chart)
    guarantee = min(sum(len({rename(chart, z) for chart in branch}) == 1 for z in reserves)
                    for branch in literal_chart_branches.values())
    assert guarantee >= 8
    all_row_optimum = max(row['covered'] for row in choose_frontier(P, fit_rows, edges, DEPTH).values())
    blind_rows = set(range(P))-fit_rows
    outside_touched = {point//P for point in points} & blind_rows
    return {'status': 'certified', 'names': len(names), 'robust_rows': robust_rows, 'robust_outside': best_b,
            'same_chart_remaining': comb(len(blind_rows-outside_touched), 2),
            'chart_independent_remaining': comb(len(blind_rows)-best_b, 2),
            'visible_edges': len(edges), 'covered': covered, 'all_row_optimum': all_row_optimum,
            'probe_coordinates': points, 'names_at_probes': repeated+singleton,
            'chart_branches': len(literal_chart_branches), 'worst_singletons': guarantee}


def source(folder):
    commitment = read_json(folder / 'commitment.json')
    public = read_json(folder / 'input.json', commitment['input_sha256'])
    sha = read_json(folder / 'sealed_commitment.json')['sha256']
    sealed = read_json(folder / 'sealed.json', sha)
    assert sealed['input_sha256'] == commitment['input_sha256']
    return commitment, public, sha, sealed


def cubic_fit(row, cohort):
    return row if cohort == 'original' else row.get('fit', {})


def plan():
    begun = process_time()
    result = {}
    for cohort, folder in COHORTS.items():
        _, public, seal, predictions = source(folder)
        rows = {}
        previous = {}
        for packet in public:
            name = packet['id']
            start = process_time()
            remaining = min(6.0, MAXIMUM_CPU-(start-begun))
            fit = cubic_fit(predictions['records'][name], cohort)
            key = (tuple(map(tuple, packet['axes'])), tuple(map(tuple, packet['cells'])),
                   tuple(packet['labels']), fit.get('row_repairs'))
            try:
                if key in previous:
                    outcome = previous[key]
                elif remaining <= 0:
                    raise CpuCap()
                else:
                    with cpu_cap(remaining):
                        outcome = plan_one(packet, fit)
                    if outcome['status'] == 'certified':
                        previous[key] = outcome
            except CpuCap:
                outcome = {'status': 'capped'}
            rows[name] = {**outcome, 'cpu_seconds': process_time()-start}
        result[cohort] = {'input_seal': seal, 'rows': rows}
    result['cpu_seconds'] = process_time()-begun
    sha = write_json(BULK / 'balanced_sealed.json', result)
    write_json(BULK / 'balanced_commitment.json', {'sha256': sha})
    print('Balanced row and reserve plans sealed', sha, flush=True)


def reveal():
    begun = process_time()
    sha = read_json(BULK / 'balanced_commitment.json')['sha256']
    planned = read_json(BULK / 'balanced_sealed.json', sha)
    summary = {}
    tickets = {}
    for cohort, folder in COHORTS.items():
        commitment, public, seal, predictions = source(folder)
        assert planned[cohort]['input_seal'] == seal
        truth = read_json(folder / 'answers.json', commitment['answers_sha256'])
        oracle = read_json(folder / 'oracle.json', commitment['oracle_sha256'])
        totals = defaultdict(Counter)
        output = {}
        for packet in public:
            name = packet['id']
            selected = planned[cohort]['rows'][name]
            row = truth[name]
            kind = row['kind']
            totals[kind][selected['status']] += 1
            if selected['status'] != 'certified':
                continue
            fitted = cubic_fit(predictions['records'][name], cohort)
            form, groups = fitted['fit_cubics'][0]
            ids = {j for _, values in groups for j in values}
            replies = [oracle[name][cell] for cell in selected['probe_coordinates']]
            assert None not in replies
            matched = [MENU[i] for i in ids if [rename(MENU[i], z) for z in selected['names_at_probes']] == replies]
            raw_reserves = row.get('reserve', row.get('reserves'))
            forecasts = [sorted({rename(chart, literal(form, x, y)) for chart in matched}) for x, y in RESERVE]
            right = sum(domain == [z] for domain, z in zip(forecasts, raw_reserves))
            wrong = sum(len(domain) == 1 and domain != [z] for domain, z in zip(forecasts, raw_reserves))
            if kind == 'affine':
                assert tuple(row['swap']) in matched and right >= 8 and wrong == 0
            totals[kind]['accepted'] += bool(matched)
            totals[kind]['eight_correct'] += right >= 8
            totals[kind]['wrong'] += wrong
            output[name] = {**selected, 'stratum': kind, 'accepted': bool(matched),
                            'correct': right, 'wrong': wrong}
        tickets[cohort] = output
        summary[cohort] = totals
    result = {'plan_sha256': sha, 'summary': summary, 'tickets': tickets,
              'plan_cpu_seconds': planned['cpu_seconds'], 'evaluation_cpu_seconds': process_time()-begun}
    print('Balanced schedule receipt', write_json(RESULTS / 'balanced.json', result), summary, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('plan', 'reveal'))
    {'plan': plan, 'reveal': reveal}[parser.parse_args().stage]()
