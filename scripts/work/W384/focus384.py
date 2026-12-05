"""Challenge both W384 schedules with identity-witness fits that obscure reserve labels."""

import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
from random import Random
from subprocess import PIPE, Popen
import sys
from time import process_time

from settings384 import (ARMS, BULK, CHARTS, DEPTH, DIRECTIONS, FIT, NOTE, P, RESERVE,
                         RESULTS, TICKET_CPU, sources)
from audit335 import explicit_projections
from common import shifted
from model import CpuCap, cpu_cap, pin, read_json, repair_cells, write_json
from probe335 import ChartHistogram
from queries import optimum
from replay384 import evaluate, legal_places, replay_ticket
from screen import make_table
from solve384 import solve_ticket
from w317_replay import literal, rename
from w335 import iter_bits, popcount
from w352_replay import repair_sequences

OUT = BULK / 'focus'
SEED = 2026120538401
PER_DIRECTION = 6
MIN_NAMES = 7


def canonical_menu():
    keys, literal_keys = defaultdict(set), defaultdict(set)
    for direction, site, second, wrong in product(range(4), range(len(FIT)), range(len(FIT)), range(4)):
        if site == second or wrong == direction ^ 1:
            continue
        sx, sy = DIRECTIONS[direction]
        dx, dy = DIRECTIONS[wrong]
        x, y = FIT[site]
        other = FIT[second][0]
        delta = (other-x-sx-dx) % P
        dy_total = (sy+dy) % P
        if dy_total:
            slope = delta*pow(dy_total, -1, P) % P
            accepted = [slope] if slope else []
        else:
            accepted = range(1, P) if not delta else []
        repair = 1+4*site+wrong
        for slope in accepted:
            keys[direction, site, second, slope].add(repair)
        for slope in range(1, P):
            if (x+sx+dx+slope*(y+sy+dy)) % P == (other+slope*y) % P:
                literal_keys[direction, site, second, slope].add(repair)
    assert keys == literal_keys
    return keys


def independent_name_count(charts, target):
    """For a menu containing identity, a reserve is forced by its name or all neighbors."""
    assert () in charts
    adjacency = [0]*P
    for chart in charts:
        if chart:
            x, y = chart
            adjacency[x] |= 1 << y
            adjacency[y] |= 1 << x
    weights = Counter(target)
    best = len(weights)
    for free in [None, *(name for name, count in weights.items() if count == 1)]:
        options = {0}
        for name in weights:
            if name != free:
                options = {mask | choice for mask in options for choice in (1 << name, adjacency[name])}
        best = min(best, min(map(popcount, options)))
    return best


def construct(key, wrong_repairs, histogram):
    direction, site, second, slope = key
    x, _ = FIT[site]
    other, y_other = FIT[second]
    chart = tuple(sorted(((other+slope*y_other) % P, (x+slope*y_other) % P)))
    chart_bit = 1 << histogram.indices[chart]
    pair = tuple(sorted((x, other)))
    points = FIT[:site]+(shifted(FIT[site], DIRECTIONS[direction], P),)+FIT[site+1:]
    repair = 1+4*site+(direction ^ 1)
    raw = tuple(rename(chart, ((other if row == x else x if row == other else row)+slope*y) % P)
                for row, y in FIT)
    variants = [tuple((row+slope*y) % P for row, y in candidate) for candidate in repair_sequences(points)]
    initial = [i for i in sorted(wrong_repairs) if variants[i] == raw]
    if not initial:
        return 'no_identity_witness', None
    assert sum(a != b for a, b in zip(raw, variants[repair])) == 1
    match = histogram.word_filter(raw)
    masks = tuple(map(match, variants))
    projection = explicit_projections(raw, P)
    assert masks == tuple(projection.get(word, 0) for word in variants)
    if masks[0]:
        return 'affine_fit_at_reports', None
    if masks[repair]:
        return 'affine_fit_at_true_coordinates', None
    if any(mask & chart_bit for mask in masks):
        return 'affine_fit_at_planted_chart', None
    union = 0
    for mask in masks:
        union |= mask
    menu = tuple(CHARTS[j] for j in iter_bits(union))
    reserve = tuple((row+slope*y) % P for row, y in RESERVE)
    minimum = len(optimum(menu, reserve, 8, P))
    assert minimum == independent_name_count(menu, reserve)
    return f'minimum_{minimum}', {'key': key, 'labels': raw, 'chart': chart, 'cells': points,
                                 'pair': pair, 'true_repair': repair, 'alias_repair': next(
                                         r for r, mask in enumerate(masks) if mask & 1),
                                 'minimum_names': minimum, 'affine_chart_count': len(menu)}


def generate():
    assert not (OUT / 'commitment.json').exists()
    start = process_time()
    source_pins = [*sources(), pin(Path(__file__).resolve())]
    OUT.mkdir(parents=True, exist_ok=True)
    snapshot = OUT / 'protocol_frozen.md'
    snapshot.write_bytes(NOTE.read_bytes())
    assert '### Follow-up A' in snapshot.read_text()
    rng = Random(SEED)
    histogram = ChartHistogram(P)
    canonical = canonical_menu()
    reasons = defaultdict(Counter)
    accepted = defaultdict(list)
    for key, wrong in sorted(canonical.items()):
        reason, case = construct(key, wrong, histogram)
        direction = key[0]
        reasons[direction][reason] += 1
        if case and case['minimum_names'] >= MIN_NAMES:
            accepted[direction].append(case)
    entries, group = [], 0
    for direction in range(4):
        chosen = rng.sample(accepted[direction], min(PER_DIRECTION, len(accepted[direction])))
        for case in chosen:
            _, _, _, slope = case['key']
            a, b = rng.randrange(1, P), rng.randrange(P)
            axes = ((1, 0), (slope, 0), (a, b))
            public = {'axes': axes, 'cells': case['cells'], 'labels': [(a*z+b) % P for z in case['labels']]}
            true_chart = tuple(sorted((a*z+b) % P for z in case['chart']))
            for kind, repair, pair, chart in (('hard', case['true_repair'], case['pair'], true_chart),
                                              ('alias', case['alias_repair'], None, ())):
                grid = make_table('linear_sum', axes, None, P)
                if pair:
                    x, y = pair
                    grid[x], grid[y] = grid[y], grid[x]
                exact = bytes(rename(chart, z) for row in grid for z in row)
                assert public['labels'] == [exact[x*P+y] for x, y in repair_cells(case['cells'], repair, P)]
                answer = {'kind': kind, 'group': group, 'repair': repair, 'chart': chart, 'pair': pair,
                          'reserve': [exact[x*P+y] for x, y in RESERVE], 'canonical': case['key'],
                          'minimum_names': case['minimum_names'], 'law': 'linear_sum',
                          'witness': [(case['alias_repair'], 0)]}
                available = set(legal_places(case['cells']))
                oracle = bytes(z if i in available else 255 for i, z in enumerate(exact))
                entries.append((public, answer, oracle.hex()))
            group += 1
    rng.shuffle(entries)
    tickets, answers, oracles = [], {}, {}
    for i, (ticket, answer, oracle) in enumerate(entries, 1):
        name = f'w384-focus-{i:02d}'
        tickets.append({'id': name, **ticket})
        answers[name], oracles[name] = answer, oracle
    census = {'distinct_proposals': len(canonical), 'wrong_repair_witnesses': sum(map(len, canonical.values())),
              'outcomes': reasons, 'eligible_by_direction': [len(accepted[i]) for i in range(4)],
              'generation_cpu_seconds': process_time()-start}
    commitment = {'seed': SEED, 'groups_enrolled': group, 'sources': source_pins, 'protocol': pin(snapshot),
                  'input_sha256': write_json(OUT / 'input.json', tickets),
                  'answers_sha256': write_json(OUT / 'answers.json', answers),
                  'oracle_sha256': write_json(OUT / 'oracle.json', oracles),
                  'census_sha256': write_json(RESULTS / 'focus_census.json', census)}
    print('Focused cohort commitment', write_json(OUT / 'commitment.json', commitment), census, flush=True)


def inputs():
    commitment = read_json(OUT / 'commitment.json')
    assert commitment['sources'] == [*sources(), pin(Path(__file__).resolve())]
    return commitment, read_json(OUT / 'input.json', commitment['input_sha256'])


def serve():
    commitment, public = inputs()
    seconds = {row['id']: 0 for row in public}
    issued = {(row['id'], arm): set() for row in public for arm in ARMS}
    oracle = {name: bytes.fromhex(word) for name, word in
              read_json(OUT / 'oracle.json', commitment['oracle_sha256']).items()}
    for line in sys.stdin:
        start = process_time()
        name, arm, point = json.loads(line)
        seen = issued[name, arm]
        assert 0 <= point < P*P and oracle[name][point] < P and point not in seen and len(seen) < DEPTH
        seen.add(point)
        print(oracle[name][point], flush=True)
        seconds[name] += process_time()-start
    write_json(OUT / 'oracle_cpu.json', seconds)


def solve():
    assert not (OUT / 'sealed_commitment.json').exists()
    start = process_time()
    commitment, public = inputs()
    histogram = ChartHistogram(P)
    with Popen([sys.executable, '-B', __file__, 'serve'], stdin=PIPE, stdout=PIPE, text=True) as server:
        def request(name, arm, point):
            server.stdin.write(json.dumps([name, arm, point])+'\n')
            server.stdin.flush()
            return int(server.stdout.readline())

        records = {row['id']: solve_ticket(row, request, histogram) for row in public}
        server.stdin.close()
        assert server.wait() == 0
    seal = {'input_sha256': commitment['input_sha256'], 'answers_sha256': commitment['answers_sha256'],
            'oracle_cpu': pin(OUT / 'oracle_cpu.json'), 'records': records, 'cpu_seconds': process_time()-start}
    digest = write_json(OUT / 'sealed.json', seal)
    write_json(OUT / 'sealed_commitment.json', {'sha256': digest})
    print(f'Sealed focused decisions for {len(records)} tickets, SHA-256 {digest}', flush=True)


def sealed_inputs():
    commitment, public = inputs()
    digest = read_json(OUT / 'sealed_commitment.json')['sha256']
    seal = read_json(OUT / 'sealed.json', digest)
    assert seal['input_sha256'] == commitment['input_sha256'] and seal['answers_sha256'] == commitment['answers_sha256']
    seconds = read_json(OUT / 'oracle_cpu.json', seal['oracle_cpu']['sha256'])
    return commitment, public, digest, seal, seconds


def audit():
    assert not (OUT / 'audit_commitment.json').exists()
    start = process_time()
    _, public, seal, sealed, seconds = sealed_inputs()
    replay = {p['id']: replay_ticket(p, sealed['records'][p['id']], seconds[p['id']]) for p in public}
    result = {'sealed_sha256': seal, 'tickets': replay, 'cpu_seconds': process_time()-start}
    digest = write_json(OUT / 'audit.json', result)
    write_json(OUT / 'audit_commitment.json', {'sha256': digest})
    print(f'Sealed literal replay for {len(replay)} focused tickets, SHA-256 {digest}', flush=True)


def alias_score(packet, answer, record, replay, oracle):
    grid = make_table('linear_sum', packet['axes'], None, P)
    alphabet = set(range(P))
    assert all(set(line) == alphabet for line in (*grid, *zip(*grid)))
    cells = tuple(map(tuple, packet['cells']))
    assert packet['labels'] == [grid[x][y] for x, y in list(repair_sequences(cells))[answer['repair']]]
    assert answer['reserve'] == [grid[x][y] for x, y in RESERVE]
    allowed = set(legal_places(cells))
    assert oracle == bytes(grid[i//P][i%P] if i in allowed else 255 for i in range(P*P))
    row = {'kind': 'alias', 'group': answer['group'], 'plant_reserve': answer['reserve'],
           'domain_vectors_replayed': replay['domain_vectors'], 'solver_capped': bool(record.get('capped')),
           'replay_capped': bool(replay.get('capped'))}
    if not replay.get('fit'):
        return row
    candidates = [i for i, (form, groups) in enumerate(record['fit_cubics'])
                  if 0 in dict(groups).get(answer['repair'], ()) and
                  all(literal(form, x, y) == grid[x][y] for x in range(P) for y in range(P))]
    assert len(candidates) == 1
    if 'plan' in record:
        row['plan_status'] = record['plan']['status']
        row['minimum_names'] = record['plan']['names']
        row['mixed_failure'] = record['plan'].get('mixed_failure')
    for arm in replay['verified']:
        decision = record[arm]
        path = decision['trace']
        assert all(step['reply'] == oracle[step['point']] for step in path)
        domains = path[-1]['domains']
        row[arm] = {'true_cubic_kept': 0 in decision['charts'][candidates[0]],
                    'correct': sum(domain == [z] for domain, z in zip(domains, answer['reserve'])),
                    'wrong': sum(len(domain) == 1 and domain != [z] for domain, z in zip(domains, answer['reserve'])),
                    'worst_chart_singletons': replay['guarantees'].get(arm),
                    'trace': [[step['point'], step['reply']] for step in path], 'final_domains': domains}
    return row


def summarize(rows, kind, arm):
    group = [row for row in rows if row['kind'] == kind]
    verified = [row for row in group if arm in row and (arm != 'mixed' or not row.get('mixed_failure'))]
    result = {'enrolled': len(group), 'verified': len(verified),
              'wrong_singletons': sum(row[arm]['wrong'] for row in verified)}
    if kind == 'hard':
        result['rejected'] = sum(not row[arm]['accepted'] for row in verified)
    else:
        result.update(eight_correct=sum(row[arm]['correct'] >= 8 for row in verified),
                      correct_labels=sum(row[arm]['correct'] for row in verified),
                      true_cubic_kept=sum(row[arm]['true_cubic_kept'] for row in verified))
    return result


def reveal():
    start = process_time()
    commitment, public, seal, sealed, seconds = sealed_inputs()
    digest = read_json(OUT / 'audit_commitment.json')['sha256']
    checked = read_json(OUT / 'audit.json', digest)
    assert checked['sealed_sha256'] == seal
    truth = read_json(OUT / 'answers.json', commitment['answers_sha256'])
    oracle = read_json(OUT / 'oracle.json', commitment['oracle_sha256'])
    audited = checked['tickets']
    rows = []
    for p in public:
        name = p['id']
        answer = truth[name]
        record = sealed['records'][name]
        spent = record['cpu_seconds']+audited[name]['cpu_seconds']+seconds[name]
        began = process_time()
        try:
            if spent >= TICKET_CPU:
                raise CpuCap()
            with cpu_cap(TICKET_CPU-spent):
                args = (p, answer, record, audited[name], bytes.fromhex(oracle[name]))
                row = evaluate(*args)[0] if answer['kind'] == 'hard' else alias_score(*args)
        except CpuCap:
            row = {'kind': answer['kind'], 'grading_capped': True, 'group': answer['group']}
        rows.append({'id': name, **row, 'canonical': answer['canonical'], 'cpu_seconds': spent+process_time()-began})
    grouped = defaultdict(dict)
    for p in public:
        answer = truth[p['id']]
        grouped[answer['group']][answer['kind']] = {k: v for k, v in p.items() if k != 'id'}
    assert all(pair['hard'] == pair['alias'] for pair in grouped.values())
    summaries = {arm: {kind: summarize(rows, kind, arm) for kind in ('hard', 'alias')} for arm in ARMS}
    for arm, summary in summaries.items():
        summary['qualifies'] = (len(grouped) == 4*PER_DIRECTION and summary['hard']['rejected'] >= 20
                                and summary['alias']['eight_correct'] >= 20
                                and summary['alias']['true_cubic_kept'] == 24
                                and not summary['alias']['wrong_singletons'])
    result = {'commitment': commitment, 'sealed_sha256': seal, 'audit_sha256': digest, 'summaries': summaries,
              'solver_cpu_seconds': sealed['cpu_seconds'], 'replay_cpu_seconds': checked['cpu_seconds'],
              'grade_cpu_seconds': process_time()-start, 'tickets': rows}
    print(json.dumps(summaries, sort_keys=True), flush=True)
    print('Focused comparison SHA-256', write_json(RESULTS / 'focus_comparison.json', result), flush=True)


if __name__ == '__main__':
    stages = {'generate': generate, 'serve': serve, 'solve': solve, 'audit': audit, 'reveal': reveal}
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=stages)
    stages[parser.parse_args().stage]()
