"""Fresh chart-confounding row trades and the chart-independent schedule."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
from random import Random
from subprocess import PIPE, Popen
import sys
from time import process_time

from model import (BULK, DEPTH, DIRECTIONS, FIT, LAWS, NOTE, P, RESERVE, RESULTS, ROOT,
                   CpuCap, RowCatalogue, cpu_cap, pin, read_json, write_json)
from audit335 import explicit_projections
from common import shifted
from geometry import affine_reader
from probe335 import ChartHistogram, fit_cubic
from w317_replay import independent_census, literal, rename
from w335 import charts, iter_bits
from w352_replay import independent_grid, permitted, repair_sequences

sys.path.insert(0, str(ROOT))
from scripts.work.W317.queries import optimum
from scripts.work.W352.schedule import audit_one as audit_schedule, plan_one, shape

OUT = BULK / 'hard_visible'
SEED = 2026120535201
ARMS = ('cover', 'row_major')
CAP = 20.0
MENU = charts(P)
PAIRS = tuple(combinations(range(P), 2))
CHART_INDEX = {pair: j for j, pair in enumerate(MENU)}


def hard_pairs(parent, cells, swap):
    observed_set = {x for x, _ in FIT}
    fixed_chart = 1 << CHART_INDEX[swap]
    preceding = [explicit_projections(tuple(parent(x, y) for x, y in variant), P)
                 for variant in repair_sequences(cells)]
    options = []
    for pair in PAIRS:
        if len(observed_set.intersection(pair)) != 1:
            continue
        x, y = pair
        actual = tuple(rename(swap, parent(y if r == x else x if r == y else r, c)) for r, c in FIT)
        matches = tuple(meeting.get(actual, 0) for meeting in preceding)
        if any(matches) and not any(mask & fixed_chart for mask in matches):
            options.append(pair)
    return options


def generate():
    if (OUT / 'commitment.json').exists():
        raise FileExistsError('Fresh cohort is already committed')
    OUT.mkdir(parents=True, exist_ok=True)
    started = process_time()
    rng = Random(SEED)
    pending = []
    visited = 0
    with cpu_cap(180):
        while len(pending) < 24 and visited < 128:
            visited += 1
            axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
            swap = tuple(sorted(rng.sample(range(P), 2)))
            site = rng.randrange(len(FIT))
            i = len(pending)
            direction = i % len(DIRECTIONS)
            cells = FIT[:site]+(shifted(FIT[site], DIRECTIONS[direction], P),)+FIT[site+1:]
            options = hard_pairs(affine_reader(axes), cells, swap)
            if options:
                pending.append((axes, swap, cells, 1+4*site+(direction ^ 1), rng.choice(options), len(options)))
        assert len(pending) == 24
        entries = []
        for i, (axes, swap, cells, repair, pair, eligible) in enumerate(pending):
            for kind, law, row_pair in (('strict', LAWS[i//8], None), ('affine', 'linear_sum', None),
                                        ('hard', 'linear_sum', pair)):
                table = independent_grid(axes, law, row_pair)
                exact = tuple(rename(swap, z) for row in table for z in row)
                public = {'axes': axes, 'cells': cells, 'labels': [exact[x*P+y] for x, y in FIT]}
                truth = {'kind': kind, 'group': i+1, 'law': law, 'pair': row_pair, 'eligible_pairs': eligible,
                         'swap': swap, 'true_repair': repair, 'reserves': [exact[x*P+y] for x, y in RESERVE]}
                allowed = set(permitted(cells))
                entries.append((public, truth, [z if cell in allowed else None for cell, z in enumerate(exact)]))
        rng.shuffle(entries)
    packets, truth, grid = [], {}, {}
    for i, (public, answer, oracle) in enumerate(entries, 1):
        name = f'fresh-{i:02}'
        packets.append({'id': name, **public})
        truth[name] = answer
        grid[name] = oracle
    frozen = OUT / 'protocol_frozen.md'
    frozen.write_bytes(NOTE.read_bytes())
    commitment = {'seed': SEED, 'axis_draws': visited, 'generation_cpu_seconds': process_time()-started,
                  'input_sha256': write_json(OUT / 'input.json', packets),
                  'oracle_sha256': write_json(OUT / 'oracle.json', grid),
                  'answers_sha256': write_json(OUT / 'answers.json', truth),
                  'protocol': pin(frozen), 'source': pin(Path(__file__).resolve())}
    print('Fresh cohort committed', write_json(OUT / 'commitment.json', commitment), flush=True)


def documents():
    commitment = read_json(OUT / 'commitment.json')
    return commitment, read_json(OUT / 'input.json', commitment['input_sha256'])


def serve():
    commitment, public = documents()
    grids = read_json(OUT / 'oracle.json', commitment['oracle_sha256'])
    used = {(packet['id'], arm): set() for packet in public for arm in ARMS}
    allowed = {packet['id']: set(permitted(tuple(map(tuple, packet['cells'])))) for packet in public}
    cpu = dict.fromkeys(allowed, 0.0)
    for line in sys.stdin:
        start = process_time()
        name, arm, point = json.loads(line)
        seen = used[name, arm]
        assert point in allowed[name] and point not in seen and len(seen) < DEPTH
        seen.add(point)
        print(grids[name][point], flush=True)
        cpu[name] += process_time()-start
    write_json(OUT / 'oracle_cpu.json', cpu)


def fill_plan(initial, available):
    return (list(initial)+[point for point in available if point not in initial])[:DEPTH]


def selection(packet, canonical, masks, grid, plans):
    cells = tuple(map(tuple, packet['cells']))
    available = permitted(cells)
    status, _, cube = shape(packet, canonical)
    if status == 'affine_cubic':
        return plans['probes'], None
    if status == 'nonaffine_cubic':
        menu = tuple(MENU[i] for i in iter_bits(masks[0]))
        target = tuple(grid[x*P+y] for x, y in RESERVE)
        names = optimum(menu, target, 8, P)
        selected = [next(point for point in available if grid[point] == z) for z in names[:DEPTH]]
        return fill_plan(selected, available), list(names)
    return available[:DEPTH], None


def solve_ticket(packet, request, histogram):
    begin = process_time()
    cells = tuple(map(tuple, packet['cells']))
    record = {}
    try:
        with cpu_cap(CAP-0.5):
            cubic, masks, fits = fit_cubic(cells, tuple(packet['labels']), RESERVE, histogram)
            data = {'fit_cubics': fits}
            status, _, _ = shape(packet, data)
            if status == 'affine_cubic':
                parent = affine_reader(packet['axes'])
                grid = bytes(parent(x, y) for x in range(P) for y in range(P))
                _, data['row_repairs'] = RowCatalogue(grid, histogram).fit(cells, tuple(packet['labels']))
            planned = plan_one(packet, data)
            scheme, names = selection(packet, data, masks, cubic.grids[0] if fits else None, planned)
            record.update(fit=data, planner=planned, names=names, initial_domains=cubic.domains(masks))
            for arm, places in (('cover', scheme), ('row_major', permitted(cells)[:DEPTH])):
                trace = []
                final = masks
                assert len(places) == DEPTH and len(set(places)) == DEPTH
                for point in places:
                    reply = request(packet['id'], arm, point)
                    final = cubic.update(final, point, reply)
                    trace.append([point, reply])
                record[arm] = {'trace': trace, 'domains': cubic.domains(final),
                               'charts': [list(iter_bits(mask)) for mask in final]}
    except CpuCap:
        record['capped'] = True
    record['solver_cpu_seconds'] = process_time()-begin
    return record


def solve():
    commitment, public = documents()
    with Popen([sys.executable, '-B', __file__, 'serve'], stdin=PIPE, stdout=PIPE, text=True) as server:
        def request(name, arm, point):
            server.stdin.write(json.dumps([name, arm, point])+'\n')
            server.stdin.flush()
            return int(server.stdout.readline())

        hist = ChartHistogram(P)
        records = {packet['id']: solve_ticket(packet, request, hist) for packet in public}
        server.stdin.close()
        assert server.wait() == 0
    seal = {'input_sha256': commitment['input_sha256'], 'answers_sha256': commitment['answers_sha256'],
            'oracle_cpu': pin(OUT / 'oracle_cpu.json'), 'records': records}
    sha = write_json(OUT / 'sealed.json', seal)
    write_json(OUT / 'sealed_commitment.json', {'sha256': sha})
    print('Fresh dialogues sealed', sha, flush=True)


def audit_ticket(packet, record, oracle_seconds):
    start = process_time()
    remaining = CAP-record['solver_cpu_seconds']-oracle_seconds-0.1
    if remaining <= 0 or 'fit' not in record:
        return {'capped': True, 'audit_cpu_seconds': 0.0}
    done = {}
    try:
        with cpu_cap(remaining):
            cells = tuple(map(tuple, packet['cells']))
            independent = independent_census(cells, tuple(packet['labels']), RESERVE)
            assert json.loads(json.dumps(independent['tables'])) == record['fit']['fit_cubics']
            assert independent['forecasts'] == record['initial_domains']
            audit_schedule(packet, record['fit'], record['planner'])
            forms = [form for form, _ in independent['tables']]
            menu = [sorted({i for _, ids in groups for i in ids}) for _, groups in independent['tables']]
            available = permitted(cells)
            if record['names'] is not None:
                assert len(forms) == 1
                form, names = forms[0], record['names']
                parts = defaultdict(list)
                for idx in menu[0]:
                    parts[tuple(rename(MENU[idx], z) for z in names)].append(MENU[idx])
                assert all(sum(len({rename(chart, literal(form, x, y)) for chart in branch}) == 1
                               for x, y in RESERVE) >= 8 for branch in parts.values())
                names_cells = [next(point for point in available if literal(form, *divmod(point, P)) == z)
                               for z in names[:DEPTH]]
                places = fill_plan(names_cells, available)
            elif record['planner']['status'] == 'affine_cubic':
                places = record['planner']['probes']
            else:
                places = available[:DEPTH]
            for arm in ARMS:
                if arm not in record:
                    continue
                step = record[arm]
                assert [point for point, _ in step['trace']] == (places if arm == 'cover' else available[:DEPTH])
                kept = [set(indices) for indices in menu]
                for point, reply in step['trace']:
                    for i, form in enumerate(forms):
                        z = literal(form, *divmod(point, P))
                        kept[i] = {j for j in kept[i] if rename(MENU[j], z) == reply}
                domains = [sorted({rename(MENU[j], literal(form, x, y))
                                   for form, chart_ids in zip(forms, kept) for j in chart_ids})
                           for x, y in RESERVE]
                assert domains == step['domains']
                assert [sorted(ids) for ids in kept] == step['charts']
                done[arm] = True
    except CpuCap:
        done['capped'] = True
    return {**done, 'audit_cpu_seconds': process_time()-start}


def evaluate(packet, answer, record, replay, oracle, oracle_seconds):
    start = process_time()
    used = record['solver_cpu_seconds']+replay['audit_cpu_seconds']+oracle_seconds
    out = {'id': packet['id'], 'stratum': answer['kind'], 'eligible_pairs': answer['eligible_pairs'],
           'planner_status': record.get('planner', {}).get('status'), 'verified': {}}
    try:
        if CAP-used <= 0:
            raise CpuCap()
        with cpu_cap(CAP-used):
            chart = tuple(answer['swap'])
            table = independent_grid(packet['axes'], answer['law'], answer['pair'])
            cells = tuple(map(tuple, packet['cells']))
            repair = answer['true_repair']
            assert list(repair_sequences(cells))[repair] == FIT
            assert [rename(chart, table[x][y]) for x, y in FIT] == packet['labels']
            assert [rename(chart, table[x][y]) for x, y in RESERVE] == answer['reserves']
            if answer['kind'] == 'hard':
                parent = affine_reader(packet['axes'])
                assert sum(table[x][y] != parent(x, y) for x, y in FIT) == 1
                assert sum(table[x][y] != parent(x, y) for x in range(P) for y in range(P)) == 2*P
                for variant in repair_sequences(cells):
                    assert [rename(chart, parent(x, y)) for x, y in variant] != packet['labels']
                form_ids = [i for i, (form, _) in enumerate(record.get('fit', {}).get('fit_cubics', []))
                            if all(literal(form, x, y) == parent(x, y) for x in range(P) for y in range(P))]
                assert form_ids or record.get('capped')
                out['initial_affine'] = bool(form_ids)
                true_fit = None
            else:
                true_fit = next((i for i, (form, _) in enumerate(record.get('fit', {}).get('fit_cubics', []))
                                 if all(literal(form, x, y) == table[x][y] for x in range(P) for y in range(P))), None)
            for arm in ARMS:
                if not replay.get(arm):
                    continue
                step = record[arm]
                for point, reply in step['trace']:
                    x, y = divmod(point, P)
                    assert oracle[point] == reply == rename(chart, table[x][y])
                correct = sum(domain == [z] for domain, z in zip(step['domains'], answer['reserves']))
                wrong = sum(len(domain) == 1 and domain != [z]
                            for domain, z in zip(step['domains'], answer['reserves']))
                out['verified'][arm] = {'accepted': any(step['charts']), 'correct': correct, 'wrong': wrong,
                                        'kept_truth': true_fit is not None and CHART_INDEX[chart] in step['charts'][true_fit],
                                        'dialogue': step['trace'], 'forecast_domains': step['domains']}
    except CpuCap:
        out['reveal_cap'] = True
    out['cpu_seconds'] = used+process_time()-start
    return out


def finish(stage):
    commitment, public = documents()
    sha = read_json(OUT / 'sealed_commitment.json')['sha256']
    seal = read_json(OUT / 'sealed.json', sha)
    assert seal['input_sha256'] == commitment['input_sha256']
    assert seal['answers_sha256'] == commitment['answers_sha256']
    oracle_cpu = read_json(OUT / 'oracle_cpu.json', seal['oracle_cpu']['sha256'])
    if stage == 'audit':
        records = {}
        for i, packet in enumerate(public, 1):
            name = packet['id']
            records[name] = audit_ticket(packet, seal['records'][name], oracle_cpu[name])
            if i % 12 == 0:
                print('Fresh replay', i, 'of', len(public), flush=True)
        digest = write_json(OUT / 'audit.json', {'input_seal': sha, 'records': records})
        write_json(OUT / 'audit_commitment.json', {'sha256': digest})
        print('Fresh independent replay sealed', digest, flush=True)
        return
    audit_sha = read_json(OUT / 'audit_commitment.json')['sha256']
    replay = read_json(OUT / 'audit.json', audit_sha)
    assert replay['input_seal'] == sha
    answers = read_json(OUT / 'answers.json', commitment['answers_sha256'])
    oracle = read_json(OUT / 'oracle.json', commitment['oracle_sha256'])
    rows = [evaluate(packet, answers[packet['id']], seal['records'][packet['id']],
                     replay['records'][packet['id']], oracle[packet['id']], oracle_cpu[packet['id']])
            for packet in public]
    summary = {}
    for arm in ARMS:
        group = {kind: Counter() for kind in ('strict', 'affine', 'hard')}
        for row in rows:
            counts = group[row['stratum']]
            result = row['verified'].get(arm)
            if result is None:
                counts['capped'] += 1
                continue
            counts['completed'] += 1
            counts['accepts'] += result['accepted']
            counts['truths'] += result['kept_truth']
            counts['eight'] += result['correct'] >= 8
            counts['correct'] += result['correct']
            counts['wrong'] += result['wrong']
        s, a, h = (group[k] for k in ('strict', 'affine', 'hard'))
        summary[arm] = {**group, 'qualified': s['truths'] == a['truths'] == 24 and s['eight'] >= 18
                        and h['accepts']+h['capped'] <= 2 and s['wrong'] == a['wrong'] == 0}
    total = sum(row['cpu_seconds'] for row in rows)+commitment['generation_cpu_seconds']
    assert total < 2000
    result = {'commitment': commitment, 'sealed_sha256': sha, 'audit_sha256': audit_sha, 'summary': summary,
              'rows': rows, 'total_cpu_seconds': total, 'max_case_seconds': max(row['cpu_seconds'] for row in rows)}
    print('Fresh challenge receipt', write_json(RESULTS / 'hard_visible.json', result), summary, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('generate', 'serve', 'solve', 'audit', 'reveal'))
    stage = parser.parse_args().stage
    if stage in ('audit', 'reveal'):
        finish(stage)
    else:
        {'generate': generate, 'serve': serve, 'solve': solve}[stage]()
