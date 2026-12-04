"""Score the sealed censuses against newly committed synthetic answers."""

from collections import Counter
from itertools import combinations
from time import process_time

from common import BULK, DIRECTIONS, FIT, HELD, P, RESULTS, TRADE, charts, pin, read_json, repair_cells, write_json
from w317_replay import literal, rename


def table_grid(form):
    return tuple(tuple(literal(form, x, y) for y in range(P)) for x in range(P))


def independent_plant(answer, trade_support):
    (a, b), (c, d), (e, f) = answer['axes']
    law = answer['law']
    row_values = [(a*x+b) % P for x in range(P)]
    column_values = [(c*y+d) % P for y in range(P)]
    if law == 'trade':
        baseline = [[(e*(u+v)+f) % P for v in column_values] for u in row_values]
        dx, dy = answer['shift']
        changed = [row.copy() for row in baseline]
        for x, y, z in trade_support:
            u, v = (x+dx) % P, (y+dy) % P
            changed[row_values.index(u)][column_values.index(v)] = (e*(z+dx+dy)+f) % P
        count = sum(x != y for old, new in zip(baseline, changed) for x, y in zip(old, new))
        assert count == len(trade_support) == 40
        assert [i for i, (x, y) in enumerate(FIT) if changed[x][y] != baseline[x][y]] == answer['contact']
        return changed
    if law == 'sum_cube':
        return [[(e*(u+v)**3+f) % P for v in column_values] for u in row_values]
    power = 3 if law == 'cube_sum' else 1
    assert law in ('cube_sum', 'cube_linear')
    return [[(e*(u**3+v**power)+f) % P for v in column_values] for u in row_values]


def separating_query(tables, fitted, nominal=FIT, directions=DIRECTIONS):
    """Use every legal chart for each table when judging a certified query."""
    literal_domains = []
    bit_domains = []
    for form, repair_groups in tables:
        keys = set().union(*(set(indices) for _, indices in repair_groups))
        possible = [charts(P)[k] for k in sorted(keys)]
        grid = table_grid(form)
        names = [{rename(swap, z) for swap in possible} for z in range(P)]
        literal_domains.append((grid, names))
        bit_domains.append((grid, tuple(sum(1 << z for z in group) for group in names)))
    skip = set(fitted) | set(nominal) | set(HELD)
    for _, repair_groups in tables:
        for repair, _ in repair_groups:
            if repair:
                k = (repair-1) // len(directions)
                skip.add(repair_cells(fitted, repair, P, directions)[k])
    eligible = 0
    selected = None
    for x in range(P):
        for y in range(P):
            if (x, y) in skip:
                continue
            domains = [d[grid[x][y]] for grid, d in literal_domains]
            masks = [d[grid[x][y]] for grid, d in bit_domains]
            separates = all(not (a & b) for a, b in combinations(masks, 2))
            assert separates == (sum(map(len, domains)) == len(set().union(*domains)))
            if separates:
                eligible += 1
                if selected is None:
                    selected = {'cell': (x, y), 'raw_domains': [sorted(a) for a in domains]}
    return {'eligible_cells': P*P-len(skip), 'separating_cells': eligible, 'first': selected}


def direction_label(repair):
    if not repair:
        return None
    i, j = divmod(repair - 1, 4)
    return (i, *DIRECTIONS[j])


def score(public, sealed, audit, answers):
    results = {}
    counts = {arm: Counter() for arm in ('faulted', 'clean', 'trade')}
    first_ambiguity = None
    trade_support = read_json(TRADE)['trade']
    for packet in public['packets']:
        name = packet['id']
        fitted, replay = sealed['packets'][name], audit['packets'][name]
        answer = answers[name]
        arm = answer['arm']
        tally = counts[arm]
        tally['packets'] += 1
        table = independent_plant(answer, trade_support)
        assert answer['table'] == table
        assert all(len(set(line)) == P for axis in (table, zip(*table)) for line in axis)
        true_swap = tuple(answer['swap'])
        assert [rename(true_swap, table[x][y]) for x, y in HELD] == answer['raw_held']
        assert [rename(true_swap, table[x][y]) for x, y in FIT] == packet['labels']
        cells = tuple(map(tuple, packet['cells']))
        fit_site = answer['true_repair']
        assert repair_cells(cells, fit_site, P) == FIT
        result = {'id': name, 'arm': arm, 'group': answer['group'], 'plant_law': answer['law'],
                  'true_repair': direction_label(fit_site), 'fit_cpu': fitted['cpu_seconds'],
                  'replay_cpu': replay['cpu_seconds']}
        results[name] = result
        if fitted.get('capped') or replay.get('capped'):
            result['status'] = 'UNKNOWN'
            tally['capped'] += 1
            continue
        assert fitted['tables'] == replay['tables'], name
        assert fitted['forecasts'] == replay['forecasts'], name
        assert fitted['counts'].get('accepted', 0) == replay['replayed_worlds'], name
        candidates = fitted['tables']
        truth = tuple(map(tuple, table))
        planted_id = charts(P).index(true_swap)
        assert len({table_grid(form) for form, _ in candidates}) == len(candidates)
        matching = [(form, dict(repairs)) for form, repairs in candidates if table_grid(form) == truth]
        right_world = any(planted_id in repairs.get(fit_site, ()) for _, repairs in matching)
        domains = fitted['forecasts']
        wrong = [i for i, (domain, label) in enumerate(zip(domains, answer['raw_held']))
                 if len(domain) == 1 and label not in domain]
        correct = [i for i, (domain, label) in enumerate(zip(domains, answer['raw_held'])) if domain == [label]]
        assert (right_world and not wrong) or arm == 'trade'
        all_repairs = {r for _, repairs in candidates for r, _ in repairs}
        selected_charts = {j for _, repairs in candidates for _, charts_here in repairs for j in charts_here}
        unique_true = len(candidates) == len(matching) == 1
        tally['legal_completion'] += bool(candidates)
        tally['unique_true_table'] += unique_true
        tally['true_world'] += right_world
        tally['unique_repair'] += len(all_repairs) == 1 and fit_site in all_repairs
        tally['unique_chart'] += len(selected_charts) == 1 and planted_id in selected_charts
        tally['correct_singletons'] += len(correct)
        tally['correct_disjoint_singletons'] += sum(HELD[i] not in FIT for i in correct)
        tally['wrong_singletons'] += len(wrong)
        tally['table_and_eight'] += unique_true and len(correct) >= 8
        tally['truth_missing_from_domains'] += sum(label not in domain for label, domain in zip(answer['raw_held'], domains))
        result.update({'status': 'completed', 'true_world': right_world, 'unique_true_table': unique_true,
                       'tables': [{'coefficients': form,
                                   'repairs': [{'correction': direction_label(r), 'charts': len(indices)}
                                               for r, indices in repairs]}
                                  for form, repairs in candidates],
                       'domains': domains, 'correct_singleton_indices': correct,
                       'wrong_singleton_indices': wrong, 'chart_count': len(selected_charts),
                       'raw_held': answer['raw_held'], 'worlds': replay['replayed_worlds'],
                       'fit_counts': fitted['counts'], 'drop_hypotheses': replay['drop_hypotheses'],
                       'full_latin_scans': replay['full_latin_scans']})
        if arm == 'trade':
            result.update({'trade_contact': answer['contact'], 'eligible_shifts': answer['eligible_shifts'],
                           'translation': answer['shift']})
        if len(candidates) > 1 and first_ambiguity is None and arm != 'trade':
            first_ambiguity = {'id': name, 'fitted': packet,
                               'two_worlds': [{'coefficients': form, 'repair': direction_label(repairs[0][0]),
                                               'chart': charts(P)[repairs[0][1][0]]}
                                              for form, repairs in candidates[:2]],
                               'query': separating_query(candidates, cells)}
    accepted = (counts['faulted']['table_and_eight'] >= 18
                and counts['faulted']['wrong_singletons'] == counts['clean']['wrong_singletons'] == 0
                and counts['trade']['legal_completion'] + counts['trade']['capped'] <= 2)
    return counts, results, first_ambiguity, accepted


def main():
    start = process_time()
    assert read_json(RESULTS / 'tiny.json')['tables'] == 161_280
    inputs = [BULK / k for k in ('input.json', 'fit_sealed.json', 'replay_sealed.json')]
    pins = [pin(path) for path in inputs]
    public, fit, audit = [read_json(path, record['sha256']) for path, record in zip(inputs, pins)]
    assert fit['input_sha256'] == audit['input_sha256'] == pins[0]['sha256']
    assert public['answers_sha256'] == fit['answers_sha256'] == audit['answers_sha256']
    answers = read_json(BULK / 'answers.json', public['answers_sha256'])
    pins += [pin(BULK / 'answers.json'), pin(TRADE)]
    counts, results, ambiguity, accepted = score(public, fit, audit, answers)
    report = {'pins': pins, 'counts': counts, 'packets': results, 'qualification_pass': accepted,
              'first_legal_ambiguity': ambiguity, 'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(RESULTS / 'main.json', report)
    print(f'{digest} qualification={accepted} ambiguity={bool(ambiguity)} {counts}')


if __name__ == '__main__':
    main()
