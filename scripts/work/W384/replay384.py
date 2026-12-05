"""Independently replay sealed fit and probe states, then grade the planted cases."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from math import comb
from time import process_time

from settings384 import (ARMS, BULK, CHARTS, DEPTH, FIT, GROUPS, KINDS, PAIRS, P, RESERVE,
                         RESULTS, TICKET_CPU, committed_inputs)
from audit335 import explicit_projections
from geometry import degree_via_differences
from model import CpuCap, cpu_cap, read_json, write_json
from schedule import complement_check
from screen import make_table
from w317_replay import independent_census, literal, rename
from w335 import proof
from w352_replay import fit_rows_literal, repair_sequences


def transcript_inputs():
    commitment, public = committed_inputs()
    seal = read_json(BULK / 'sealed_commitment.json')['sha256']
    sealed = read_json(BULK / 'sealed.json', seal)
    assert sealed['input_sha256'] == commitment['input_sha256']
    assert sealed['answers_sha256'] == commitment['answers_sha256']
    seconds = read_json(BULK / 'oracle_cpu.json', sealed['oracle_cpu']['sha256'])
    return commitment, public, seal, sealed, seconds


def legal_places(cells):
    forbidden = set(cells) | set(FIT) | set(RESERVE)
    return [point for point in range(P*P) if divmod(point, P) not in forbidden]


def reference_domains(forms, chart_sets):
    result = []
    for x, y in RESERVE:
        domain = set()
        for form, charts in zip(forms, chart_sets):
            name = literal(form, x, y)
            domain.update(rename(CHARTS[j], name) for j in charts)
        result.append(sorted(domain))
    return result


def state(chart_sets):
    return proof([sum(1 << j for j in indices) for indices in chart_sets])


def audit_frontier(data, inside, edges, budget):
    frontier = {int(b): row for b, row in data['frontier'].items()}
    scores = complement_check(P, inside, edges, budget)
    assert {b: row['covered'] for b, row in frontier.items()} == scores
    best = None
    for outside, row in frontier.items():
        chosen = set(row['rows'])
        assert len(chosen) == budget and len(chosen-inside) == outside
        assert sum(bool(chosen.intersection(pair)) for pair in edges) == row['covered']
        rank = (-row['covered'], -outside, row['rows'])
        if best is None or rank < best[0]:
            best = rank, row
    assert best[1] == data['choice']


def first_on_distinct_rows(form, names, available):
    points = []
    for z in [*names, *([None]*(DEPTH-len(names)))]:
        replied_rows = {index//P for index in points}
        points.append(next(index for index in available if index//P not in replied_rows
                           and (z is None or literal(form, *divmod(index, P)) == z)))
    return points


def audit_plan(packet, forms, initial, plan):
    cells = tuple(map(tuple, packet['cells']))
    available = legal_places(cells)
    model = make_table('linear_sum', packet['axes'], None, P)
    parent = bytes(z for row in model for z in row)
    if len(forms) != 1 or any(literal(forms[0], *divmod(i, P)) != z for i, z in enumerate(parent)):
        expected_status = 'nonaffine_cubic' if len(forms) == 1 else 'multiple_cubics' if forms else 'empty_cubic'
        assert plan['status'] == expected_status
        target = first_on_distinct_rows(forms[0] if forms else None, plan['names'][:DEPTH], available)
        assert all(plan['points'][arm] == target for arm in ARMS)
    else:
        assert plan['status'] == 'affine_cubic'
        fit_area = set().union(*map(set, repair_sequences(cells)))
        inside = {x for x, _ in fit_area}
        _, row_masks, digest = fit_rows_literal(parent, cells, tuple(packet['labels']), P)
        assert digest == plan['row_repairs']
        edges = [pair for pair, mask in zip(PAIRS, row_masks) if mask and inside.intersection(pair)]
        assert len(edges) == plan['visible_edges']
        affine_mask = sum(1 << j for j in initial[0])
        assert all(mask == affine_mask for pair, mask in zip(PAIRS, row_masks) if not inside.intersection(pair))
        reference = plan['reference']
        audit_frontier(reference, inside, edges, DEPTH)
        values = {row: {parent[point]: point for point in available if point//P == row}
                  for row in reference['choice']['rows']}
        options = []
        for z in sorted(set.intersection(*(set(value) for value in values.values()))):
            partitions = defaultdict(set)
            for j in initial[0]:
                partitions[rename(CHARTS[j], z)].add(j)
            loss = max(sum(max(0, len(domain)-1) for domain in reference_domains(forms, [branch]))
                       for branch in partitions.values())
            options.append((loss, z, [value[z] for value in values.values()]))
        assert min(options) == (reference['worst_ambiguity'], reference['name'], plan['points']['distinct_rows'])
        if 'mixed_failure' not in plan:
            mixed = plan['mixed']
            repeated, singleton = mixed['repeated'], mixed['singletons']
            count = len(plan['names'])
            copies = Counter(repeated)
            assert all(value >= 2 for value in copies.values())
            assert sorted(set(repeated+singleton)) == sorted(plan['names'] or [0])
            assert len(repeated) == (min(DEPTH, 2*(DEPTH-count)) if count else DEPTH)
            audit_frontier(mixed, inside, edges, len(repeated))
            points = plan['points']['mixed']
            repeated_rows = {point//P for point in points[:len(repeated)]}
            assert repeated_rows == set(mixed['choice']['rows'])
            assert [parent[point] for point in points] == repeated+singleton
            blocks = defaultdict(list)
            for point in points[:len(repeated)]:
                blocks[parent[point]].append(divmod(point, P))
            for a, b in PAIRS:
                unequal = any(len({model[b if x == a else a if x == b else x][y]
                                   for x, y in block}) > 1 for block in blocks.values())
                assert unequal == bool(repeated_rows.intersection((a, b)))
            assert points[len(repeated):] == [next(point for point in available if parent[point] == z)
                                             for z in singleton]
        elif plan['mixed_failure'] == 'coordinate_match_failed':
            mixed = plan['mixed']
            audit_frontier(mixed, inside, edges, len(mixed['repeated']))
            # Exhaust Hall's condition on the at-most-twelve slots.
            options = [{row for row in mixed['choice']['rows']
                        if any(point//P == row and parent[point] == z for point in available)}
                       for z in mixed['repeated']]
            assert any(len(set.union(*chosen)) < len(chosen)
                       for size in range(1, len(options)+1) for chosen in combinations(options, size))
        if 'mixed_failure' in plan:
            assert plan['points']['mixed'] == plan['points']['distinct_rows']
    for arm, points in plan['points'].items():
        assert arm in ARMS and len(set(points)) == DEPTH and set(points) <= set(available)
        if arm == 'distinct_rows':
            assert len({point//P for point in points}) == DEPTH
    worst = {}
    if len(forms) == 1:
        form = forms[0]
        for arm, points in plan['points'].items():
            branches = defaultdict(set)
            for chart in initial[0]:
                word = tuple(rename(CHARTS[chart], literal(form, *divmod(point, P))) for point in points)
                branches[word].add(chart)
            worst[arm] = min(sum(len(domain) == 1 for domain in reference_domains(forms, [branch]))
                             for branch in branches.values())
        if 'mixed_failure' not in plan:
            assert worst['mixed'] >= 8
    return worst


def replay_ticket(packet, record, oracle_seconds):
    start = process_time()
    remaining = TICKET_CPU-record['cpu_seconds']-oracle_seconds-0.1
    output = {'verified': [], 'domain_vectors': 0}
    try:
        if remaining <= 0 or 'fit_cubics' not in record:
            raise CpuCap()
        with cpu_cap(remaining):
            cells = tuple(map(tuple, packet['cells']))
            census = independent_census(cells, tuple(packet['labels']), RESERVE)
            assert json.loads(json.dumps(census['tables'])) == record['fit_cubics']
            forms = [form for form, _ in census['tables']]
            chart_sets = [set(j for _, charts in groups for j in charts) for _, groups in census['tables']]
            assert state(chart_sets) == record['initial']
            assert census['forecasts'] == record['initial_domains'] == reference_domains(forms, chart_sets)
            output.update(fit=True, domain_vectors=1)
            if 'plan' in record:
                plan = record['plan']
                output['guarantees'] = audit_plan(packet, forms, chart_sets, plan)
                for arm in ARMS:
                    if arm not in record:
                        continue
                    trace = record[arm]['trace']
                    assert [step['point'] for step in trace] == plan['points'][arm]
                    charts = [set(indices) for indices in chart_sets]
                    for step in trace:
                        x, y = divmod(step['point'], P)
                        for k, form in enumerate(forms):
                            value = literal(form, x, y)
                            charts[k] = {j for j in charts[k] if rename(CHARTS[j], value) == step['reply']}
                        assert step['state'] == state(charts)
                        assert step['domains'] == reference_domains(forms, charts)
                        output['domain_vectors'] += 1
                    assert record[arm]['accepted'] == any(charts)
                    assert record[arm]['charts'] == [sorted(c) for c in charts]
                    output['verified'].append(arm)
    except CpuCap:
        output['capped'] = True
    output['cpu_seconds'] = process_time()-start
    return output


def audit():
    assert not (BULK / 'audit_commitment.json').exists()
    start = process_time()
    _, public, seal, sealed, oracle_seconds = transcript_inputs()
    replay = {p['id']: replay_ticket(p, sealed['records'][p['id']], oracle_seconds[p['id']]) for p in public}
    digest = write_json(BULK / 'audit.json', {'sealed_sha256': seal, 'tickets': replay,
                                            'cpu_seconds': process_time()-start})
    write_json(BULK / 'audit_commitment.json', {'sha256': digest})
    print(f'Sealed literal replay for {len(replay)} tickets, SHA-256 {digest}', flush=True)


def pair_mask(pairs):
    rows = defaultdict(int)
    for x, y in pairs:
        rows[x] |= 1 << y
    return {str(x): hex(mask) for x, mask in rows.items()}


def invisible(path, pair, chart, parent, allowed_chart_mask, outside, cubic_mask_survives):
    replies = tuple(step['reply'] for step in path)
    probes = [divmod(step['point'], P) for step in path]
    parent_word = tuple(rename(chart, parent[x][y]) for x, y in probes)
    first = next((i for i, (x, _) in enumerate(probes, 1) if x in pair), None)
    assert first == next((i for i, (a, b) in enumerate(zip(replies, parent_word), 1) if a != b), None)
    unseen = sorted(set(outside)-{x for x, _ in probes})
    observed_projection = explicit_projections(replies, P)
    parent_projection = explicit_projections(parent_word, P)
    observed_pairs, parent_pairs = [], []
    same = 0
    for a, b in combinations(outside, 2):
        word = tuple(parent[b if x == a else a if x == b else x][y] for x, y in probes)
        if observed_projection.get(word, 0) & allowed_chart_mask:
            observed_pairs.append((a, b))
        if parent_projection.get(word, 0) & allowed_chart_mask:
            parent_pairs.append((a, b))
        same += tuple(rename(chart, z) for z in word) == parent_word
    assert same == comb(len(unseen), 2)
    assert tuple(pair) in observed_pairs and len(parent_pairs) >= same
    return {'unprobed_outside_rows': unseen, 'fit_invisible_row_count': len(outside),
            'same_chart_pairs_on_affine_path': same, 'planted_first_contact': first,
            'planted_chart_compatible_on_affine_path': first is None,
            'row_pairs_on_affine_path': len(parent_pairs), 'affine_path_pair_mask': pair_mask(parent_pairs),
            'row_pairs_on_planted_path': len(observed_pairs), 'planted_path_pair_mask': pair_mask(observed_pairs),
            'row_pairs_alongside_cubic_on_planted_path': len(observed_pairs) if cubic_mask_survives else 0}


def evaluate(packet, answer, record, replay, oracle):
    kind, pair, chart = answer['kind'], answer['pair'], tuple(answer['chart'])
    chart_id = CHARTS.index(chart)
    grid = make_table(answer['law'], packet['axes'], None, P)
    parent = [row[:] for row in grid]
    if pair:
        a, b = pair
        grid[a], grid[b] = grid[b], grid[a]
    alphabet = set(range(P))
    assert all(set(line) == alphabet for line in (*grid, *zip(*grid)))
    cells = tuple(map(tuple, packet['cells']))
    repairs = list(repair_sequences(cells))
    assert repairs[answer['repair']] == FIT
    exact = bytes(rename(chart, z) for row in grid for z in row)
    allowed = set(legal_places(cells))
    assert oracle == bytes(z if cell in allowed else 255 for cell, z in enumerate(exact))
    assert packet['labels'] == [exact[x*P+y] for x, y in FIT]
    assert answer['reserve'] == [exact[x*P+y] for x, y in RESERVE]
    inside = {x for seq in repairs for x, _ in seq}
    fit_touches = [cell for cell in FIT if pair and cell[0] in pair]
    row = {'group': answer['group'], 'kind': kind, 'pair': pair, 'law': answer['law'], 'fit_touches': fit_touches,
           'fit_fault': answer['repair'], 'planted_chart': chart, 'plant_reserve': answer['reserve'],
           'domain_vectors_replayed': replay['domain_vectors'], 'solver_capped': bool(record.get('capped')),
           'replay_capped': bool(replay.get('capped'))}
    if pair:
        assert {(x, y) for x in range(P) for y in range(P) if parent[x][y] != grid[x][y]} == {
                (x, y) for x in pair for y in range(P)}
        first_column = [line[0] for line in grid]
        assert all((grid[x][y]-first_column[x]) % P == (grid[0][y]-first_column[0]) % P
                   for x in range(P) for y in range(P))
        assert degree_via_differences(first_column) == P-2
        row['trade_column_degree'] = P-2
        if kind == 'invisible':
            assert not inside.intersection(pair)
        else:
            assert len(fit_touches) == 2
    if not replay.get('fit'):
        return row, {}

    tables = record['fit_cubics']
    affine_groups = []
    parent_groups = []
    true_cube = None
    for i, (form, groups) in enumerate(tables):
        if all(not value or k in (0, 1, 4) for k, value in enumerate(form)):
            affine_groups.extend(groups)
            if all(literal(form, x, y) == parent[x][y] for x in range(P) for y in range(P)):
                parent_groups = groups
        if kind == 'strict' and all(literal(form, x, y) == grid[x][y] for x in range(P) for y in range(P)):
            assert chart_id in dict(groups)[answer['repair']]
            true_cube = i
    row['initial'] = record['initial']
    if kind == 'hard':
        assert parent_groups
        assert all(r not in (0, answer['repair']) and chart_id not in charts for r, charts in affine_groups)
        assert all(j in dict(parent_groups)[r] for r, j in answer['witness'])
        row['affine_repair_ids'] = sorted({r for r, _ in affine_groups})
        row['affine_chart_count'] = len({j for _, charts in affine_groups for j in charts})
        row['affine_identity_chart'] = any(0 in charts for _, charts in affine_groups)
    if kind == 'strict':
        assert true_cube is not None
    if kind == 'invisible':
        assert parent_groups and chart_id in dict(parent_groups)[answer['repair']]
    details = {}
    if 'plan' in record:
        plan = record['plan']
        row['plan_status'] = plan['status']
        row['minimum_names'] = plan['names']
        row['mixed_failure'] = plan.get('mixed_failure')
        if plan['status'] == 'affine_cubic':
            row['visible_edges'] = plan['visible_edges']
            row['covered_edges'] = {'distinct_rows': plan['reference']['choice']['covered']}
            if 'mixed_failure' not in plan:
                row['covered_edges']['mixed'] = plan['mixed']['choice']['covered']
    for arm in replay['verified']:
        decision = record[arm]
        path = decision['trace']
        assert all(step['reply'] == exact[step['point']] for step in path)
        terminal = path[-1]['domains']
        row[arm] = {'accepted': decision['accepted'],
                    'first_rejection': next((i for i, step in enumerate(path, 1) if not step['state']['worlds']), None),
                    'correct': sum(domain == [z] for domain, z in zip(terminal, answer['reserve'])),
                    'wrong': sum(len(domain) == 1 and domain != [z] for domain, z in zip(terminal, answer['reserve'])),
                    'true_cubic_kept': None if true_cube is None else chart_id in decision['charts'][true_cube],
                    'worst_chart_singletons': replay['guarantees'].get(arm),
                    'trace': [[entry['point'], entry['reply']] for entry in path], 'final_domains': terminal}
        if kind == 'invisible':
            outside = sorted(set(range(P))-inside)
            allow = {j for _, charts in parent_groups for j in charts}
            details[arm] = invisible(path, pair, chart, parent, sum(1 << j for j in allow), outside,
                                     decision['accepted'])
    return row, details


def summarize(rows, arm):
    totals = {}
    for kind in KINDS:
        group = [row for row in rows if row['kind'] == kind]
        audited = [row for row in group if arm in row]
        verified = [row for row in audited if arm != 'mixed' or not row.get('mixed_failure')]
        summary = {'enrolled': len(group), 'audited': len(audited), 'verified': len(verified),
                   'accepted': sum(row[arm]['accepted'] for row in verified),
                   'rejected': sum(not row[arm]['accepted'] for row in verified)}
        if kind != 'invisible':
            summary['wrong_singletons'] = sum(row[arm]['wrong'] for row in verified)
        if kind == 'strict':
            summary.update(correct_labels=sum(row[arm]['correct'] for row in verified),
                           eight_correct=sum(row[arm]['correct'] >= 8 for row in verified),
                           true_cubic_kept=sum(bool(row[arm]['true_cubic_kept']) for row in verified))
        totals[kind] = summary
    totals['qualifies'] = (all(totals[kind]['enrolled'] == GROUPS for kind in KINDS)
                           and totals['hard']['rejected'] >= 20 and totals['strict']['eight_correct'] >= 20
                           and totals['strict']['true_cubic_kept'] == GROUPS
                           and totals['strict']['wrong_singletons'] == 0)
    return totals


def reveal():
    start = process_time()
    commitment, public, seal, sealed, oracle_seconds = transcript_inputs()
    audit_file = read_json(BULK / 'audit_commitment.json')['sha256']
    replay = read_json(BULK / 'audit.json', audit_file)
    assert replay['sealed_sha256'] == seal
    oracles = read_json(BULK / 'oracle.json', commitment['oracle_sha256'])
    truth = read_json(BULK / 'answers.json', commitment['answers_sha256'])
    rows, geometry = [], {}
    for packet in public:
        name = packet['id']
        record, checked = sealed['records'][name], replay['tickets'][name]
        base_cpu = record['cpu_seconds']+checked['cpu_seconds']+oracle_seconds[name]
        began = process_time()
        if base_cpu < TICKET_CPU:
            try:
                with cpu_cap(TICKET_CPU-base_cpu):
                    row, details = evaluate(packet, truth[name], record, checked, bytes.fromhex(oracles[name]))
            except CpuCap:
                row, details = {'kind': truth[name]['kind'], 'grading_capped': True}, {}
        else:
            row, details = {'kind': truth[name]['kind'], 'grading_capped': True}, {}
        rows.append({'id': name, **row, 'cpu_seconds': base_cpu+process_time()-began})
        if details:
            geometry[name] = details
    enrollment = read_json(BULK / 'enrollment.json', commitment['enrollment_sha256'])
    summaries = {arm: summarize(rows, arm) for arm in ARMS}
    receipt = {'commitment': commitment, 'sealed_sha256': seal, 'audit_sha256': audit_file,
               'enrollment': enrollment, 'solver_cpu_seconds': sealed['cpu_seconds'],
               'replay_cpu_seconds': replay['cpu_seconds'], 'grade_cpu_seconds': process_time()-start,
               'summaries': summaries, 'tickets': rows}
    print(json.dumps(summaries, sort_keys=True), flush=True)
    print('Comparison SHA-256', write_json(RESULTS / 'comparison.json', receipt), flush=True)
    print('Invisible pair receipt SHA-256', write_json(RESULTS / 'invisible_pairs.json', geometry), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('audit', 'reveal'))
    {'audit': audit, 'reveal': reveal}[parser.parse_args().stage]()
