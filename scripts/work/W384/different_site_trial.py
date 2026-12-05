"""Freeze and replay a different-site paired comparison on fresh constructions."""

import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
from random import Random
from subprocess import PIPE, Popen
import sys
from time import process_time

from settings384 import (ARMS, BULK, CHARTS, DEPTH, DIRECTIONS, FIT, FIT_ROWS, NOTE,
                         P, RESERVE, RESULTS, TICKET_CPU, sources)
from catalogue384 import equalities, make_word
from chart_bound384 import formula, star_graph
from common import shifted
from focus384 import alias_score, summarize
from model import CpuCap, cpu_cap, pin, read_json, repair_cells, write_json
from probe335 import ChartHistogram
from repair_site384 import PAIRS
from replay384 import evaluate, legal_places, replay_ticket
from screen import make_table
from solve384 import solve_ticket
from w317_replay import rename
from w335 import iter_bits
from w352_replay import repair_sequences

OUT = BULK / 'different_site_trial'
SEED = 2026120538409
GROUPS_PER_ROLE = 12


def canonical_cells(direction, site):
    return FIT[:site]+(shifted(FIT[site], DIRECTIONS[direction], P),)+FIT[site+1:]


def candidates(audited, histogram):
    used = set()
    for row in audited:
        direction, site, _, slope = row['key']
        cells = canonical_cells(direction, site)
        raw = tuple((x+slope*y) % P for x, y in repair_cells(cells, row['repair'], P))
        used.add((slope, cells, raw))
    pools = defaultdict(dict)
    duplicates = set()
    for slope in range(1, P):
        parent = [[(x+slope*y) % P for y in range(P)] for x in range(P)]
        nominal = tuple(parent[x][y] for x, y in FIT)
        target = tuple(parent[x][y] for x, y in RESERVE)
        trade = [tuple(make_word(parent, FIT, pair)) for pair in PAIRS]
        partitions = defaultdict(list)
        for i, word in enumerate(trade):
            partitions[equalities(word)].append(i)
        for direction, site in product(range(4), range(len(FIT))):
            cells = canonical_cells(direction, site)
            repair = 1+4*site+(direction ^ 1)
            words = [tuple(parent[x][y] for x, y in coords) for coords in repair_sequences(cells)]
            fixed_words = set(words)
            assert nominal == words[repair]
            for wrong, raw in enumerate(words[1:], 1):
                other = (wrong-1)//4
                identity = slope, cells, raw
                if other == site or identity in used or identity in duplicates:
                    continue
                compatible = histogram.word_filter(raw)
                if compatible(words[0]) or compatible(nominal):
                    continue
                for i in partitions.get(equalities(raw), ()):
                    if trade[i] in fixed_words:
                        continue
                    chart_mask = compatible(trade[i])
                    if not chart_mask:
                        continue
                    menu = 0
                    for word in fixed_words:
                        menu |= compatible(word)
                    assert menu & 1 and not chart_mask & menu
                    chart = CHARTS[chart_mask.bit_length()-1]
                    assert chart and chart_mask == 1 << (chart_mask.bit_length()-1)
                    unseen, star = star_graph(raw, tuple(CHARTS[j] for j in iter_bits(menu)), range(P), raw[other])
                    width = formula(target, unseen, star)
                    overlap = len(set(PAIRS[i]).intersection((FIT_ROWS[site], FIT_ROWS[other])))
                    assert overlap in (1, 2)
                    if width >= 7:
                        data = {'key': (direction, site, other, slope), 'cells': cells, 'raw': raw,
                                'pair': PAIRS[i], 'chart': chart, 'repair': repair, 'alias_repair': wrong,
                                'minimum_names': width, 'role': overlap}
                        pools[overlap][identity] = data
                        duplicates.add(identity)
    return pools


def source_pins():
    return [*sources(), pin(Path(__file__).resolve()), pin(Path(alias_score.__code__.co_filename))]


def generate():
    assert not (OUT / 'commitment.json').exists()
    start = process_time()
    OUT.mkdir(parents=True, exist_ok=True)
    source = RESULTS / 'all_repair_sites.json'
    frozen = OUT / 'protocol_frozen.md'
    frozen.write_bytes(NOTE.read_bytes())
    assert '### Follow-up I' in frozen.read_text()
    previous = read_json(source)
    assert not previous['census_capped']
    rng = Random(SEED)
    pools = candidates(previous['records'], ChartHistogram(P))
    entries, group = [], 0
    for role in (1, 2):
        pool = [row for _, row in sorted(pools[role].items())]
        for case in rng.sample(pool, min(GROUPS_PER_ROLE, len(pool))):
            slope = case['key'][-1]
            scale, offset = rng.randrange(1, P), rng.randrange(P)
            axes = ((1, 0), (slope, 0), (scale, offset))
            raw = [(scale*z+offset) % P for z in case['raw']]
            chart = tuple(sorted((scale*z+offset) % P for z in case['chart']))
            public = {'axes': axes, 'cells': case['cells'], 'labels': raw}
            positions = set(legal_places(tuple(case['cells'])))
            for kind, repair, pair, image in (('hard', case['repair'], case['pair'], chart),
                                              ('alias', case['alias_repair'], None, ())):
                grid = make_table('linear_sum', axes, None, P)
                if pair:
                    x, y = pair
                    grid[x], grid[y] = grid[y], grid[x]
                labels = bytes(rename(image, z) for row in grid for z in row)
                assert raw == [labels[x*P+y] for x, y in repair_cells(case['cells'], repair, P)]
                secret = {'kind': kind, 'group': group, 'law': 'linear_sum', 'pair': pair, 'chart': image,
                          'repair': repair, 'reserve': [labels[x*P+y] for x, y in RESERVE],
                          'witness': [(case['alias_repair'], 0)], 'canonical': case['key'],
                          'role': role, 'minimum_names': case['minimum_names']}
                oracle = bytes(z if i in positions else 255 for i, z in enumerate(labels))
                entries.append((public, secret, oracle.hex()))
            group += 1
    rng.shuffle(entries)
    public, answers, oracle = [], {}, {}
    for index, (packet, truth, image) in enumerate(entries, 1):
        name = f'w384-site-{index:02}'
        public.append({'id': name, **packet})
        answers[name], oracle[name] = truth, image
    receipt = {'canonical_census': pin(source), 'protocol': pin(frozen), 'sources': source_pins(),
               'pool_sizes': {role: len(pools[role]) for role in (1, 2)}, 'groups_enrolled': group, 'seed': SEED,
               'input_sha256': write_json(OUT / 'input.json', public), 'answers_sha256': write_json(OUT / 'answers.json', answers),
               'oracle_sha256': write_json(OUT / 'oracle.json', oracle), 'generation_cpu_seconds': process_time()-start}
    print('Committed different-site cohort', write_json(OUT / 'commitment.json', receipt), group, receipt['pool_sizes'], flush=True)


def inputs():
    commitment = read_json(OUT / 'commitment.json')
    assert commitment['sources'] == source_pins()
    return commitment, read_json(OUT / 'input.json', commitment['input_sha256'])


def serve():
    commitment, public = inputs()
    oracle = {name: bytes.fromhex(word) for name, word in
              read_json(OUT / 'oracle.json', commitment['oracle_sha256']).items()}
    seen = {(row['id'], arm): set() for row in public for arm in ARMS}
    spent = {row['id']: 0.0 for row in public}
    for line in sys.stdin:
        begin = process_time()
        name, arm, point = json.loads(line)
        used = seen[name, arm]
        assert 0 <= point < P*P and oracle[name][point] < P and point not in used and len(used) < DEPTH
        used.add(point)
        print(oracle[name][point], flush=True)
        spent[name] += process_time()-begin
    write_json(OUT / 'oracle_cpu.json', spent)


def solve():
    assert not (OUT / 'seal.json').exists()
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
    data = {'input_sha256': commitment['input_sha256'], 'answers_sha256': commitment['answers_sha256'],
            'oracle_cpu': pin(OUT / 'oracle_cpu.json'), 'records': records, 'cpu_seconds': process_time()-start}
    digest = write_json(OUT / 'sealed.json', data)
    write_json(OUT / 'seal.json', {'sha256': digest})
    print('Sealed different-site decisions', digest, flush=True)


def sealed():
    commitment, public = inputs()
    digest = read_json(OUT / 'seal.json')['sha256']
    seal = read_json(OUT / 'sealed.json', digest)
    assert seal['input_sha256'] == commitment['input_sha256'] and seal['answers_sha256'] == commitment['answers_sha256']
    oracle_cpu = read_json(OUT / 'oracle_cpu.json', seal['oracle_cpu']['sha256'])
    return commitment, public, digest, seal, oracle_cpu


def audit():
    assert not (OUT / 'audit_seal.json').exists()
    start = process_time()
    _, public, seal, records, cpu = sealed()
    audited = {row['id']: replay_ticket(row, records['records'][row['id']], cpu[row['id']]) for row in public}
    digest = write_json(OUT / 'audit.json', {'seal': seal, 'records': audited, 'cpu_seconds': process_time()-start})
    write_json(OUT / 'audit_seal.json', {'sha256': digest})
    print('Sealed independent different-site replay', digest, flush=True)


def reveal():
    start = process_time()
    commitment, public, seal, frozen, cpu = sealed()
    audit_sha = read_json(OUT / 'audit_seal.json')['sha256']
    audit = read_json(OUT / 'audit.json', audit_sha)
    assert audit['seal'] == seal
    answers = read_json(OUT / 'answers.json', commitment['answers_sha256'])
    oracle = read_json(OUT / 'oracle.json', commitment['oracle_sha256'])
    scored = []
    matched = defaultdict(dict)
    for packet in public:
        name = packet['id']
        truth, record, checked = answers[name], frozen['records'][name], audit['records'][name]
        matched[truth['group']][truth['kind']] = {k: v for k, v in packet.items() if k != 'id'}
        spent = record['cpu_seconds']+checked['cpu_seconds']+cpu[name]
        began = process_time()
        try:
            if spent >= TICKET_CPU:
                raise CpuCap()
            with cpu_cap(TICKET_CPU-spent):
                arguments = packet, truth, record, checked, bytes.fromhex(oracle[name])
                row = evaluate(*arguments)[0] if truth['kind'] == 'hard' else alias_score(*arguments)
                if 'plan_status' in row and row['plan_status'] == 'affine_cubic':
                    assert len(row['minimum_names']) == truth['minimum_names']
        except CpuCap:
            row = {'kind': truth['kind'], 'grading_capped': True, 'group': truth['group']}
        scored.append({'id': name, 'role': truth['role'], 'canonical': truth['canonical'], **row,
                       'cpu_seconds': spent+process_time()-began})
    assert all(twin['hard'] == twin['alias'] for twin in matched.values())
    totals = {}
    for arm in ARMS:
        hard, alias = (summarize(scored, kind, arm) for kind in ('hard', 'alias'))
        complete = all(sum(r['kind'] == 'hard' and r['role'] == role for r in scored) == GROUPS_PER_ROLE
                       for role in (1, 2))
        by_role = {role: {kind: summarize([r for r in scored if r['role'] == role], kind, arm)
                          for kind in ('hard','alias')} for role in (1, 2)}
        totals[arm] = {'hard': hard, 'alias': alias, 'by_role': by_role, 'complete': complete,
                       'qualifies': complete and hard['rejected'] >= 20 and alias['eight_correct'] >= 20
                       and alias['true_cubic_kept'] == 24 and not alias['wrong_singletons']}
    result = {'commitment': commitment, 'sealed_sha256': seal, 'audit_sha256': audit_sha, 'outcomes': totals,
              'solver_cpu_seconds': frozen['cpu_seconds'], 'replay_cpu_seconds': audit['cpu_seconds'],
              'grading_cpu_seconds': process_time()-start, 'tickets': scored}
    print('Different-site comparison SHA-256', write_json(RESULTS / 'different_site_trial.json', result), totals, flush=True)


if __name__ == '__main__':
    stages = {'generate': generate, 'solve': solve, 'serve': serve, 'audit': audit, 'reveal': reveal}
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=stages)
    stages[parser.parse_args().stage]()
