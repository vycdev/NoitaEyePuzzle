"""Generate opaque tickets, serve limited raw replies, and seal the comparison."""

import argparse
from itertools import combinations
import json
from random import Random
from subprocess import PIPE, Popen
import sys
from time import process_time

from model import (ARMS, BULK, CASE_CPU, DEPTH, DIRECTIONS, FIT, HERE, LAWS, NOTE, P,
                   RESERVE, ROOT, SEED, TRADE, CpuCap, RowCatalogue, cpu_cap,
                   eligibility, pin, possible_fit, read_edits, read_json, write_json)
from common import relabel, shifted
from follow335 import ShiftHistogram, comparison_score, rank
from probe335 import TradeCatalogue, fit_cubic
from screen import make_table
from scripts.work.W317.fixture import assert_latin
from w335 import iter_bits, proof


def build_group(rng, index):
    axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
    swap = tuple(sorted(rng.sample(range(P), 2)))
    site = rng.randrange(len(FIT))
    direction = index % len(DIRECTIONS)
    cells = list(FIT)
    cells[site] = shifted(cells[site], DIRECTIONS[direction], P)
    cells = tuple(cells)
    touched = {x for x, _ in possible_fit(cells)}
    pairs = tuple(combinations(range(P), 2))
    visible = rng.choice([pair for pair in pairs if touched.intersection(pair)])
    invisible = rng.choice([pair for pair in pairs if not touched.intersection(pair)])
    law = LAWS[index//8]
    parent = make_table('linear_sum', axes, None, P)
    strict = make_table(law, axes, None, P)
    truth = {'group': index+1, 'swap': swap, 'site': site, 'reporting_shift': direction,
             'true_repair': 1+4*site+(direction ^ 1)}
    for kind, table, pair in (('strict', strict, None), ('visible', parent, visible),
                              ('affine', parent, None), ('invisible', parent, invisible)):
        if pair:
            a, b = pair
            table = list(parent)
            table[a], table[b] = table[b], table[a]
        assert_latin(table)
        exact = relabel([value for row in table for value in row], swap)
        public = {'cells': cells, 'labels': [exact[x*P+y] for x, y in FIT], 'axes': axes}
        answer = {**truth, 'kind': kind, 'law': law if kind == 'strict' else 'linear_sum',
                  'row_pair': pair, 'reserve': [exact[x*P+y] for x, y in RESERVE]}
        yield public, answer, exact


def source_paths():
    return (
        *(HERE / name for name in ('model.py', 'run.py', 'w352_replay.py', 'tiny.py')),
        *(ROOT / 'scripts/work/W335' / name for name in
          ('w335.py', 'probe335.py', 'follow335.py', 'audit335.py', 'replicate335.py',
           'plant335.py', 'tiny335.py')),
        *(ROOT / 'scripts/work/W317' / name for name in
          ('common.py', 'fit.py', 'fixture.py', 'queries.py', 'w317_replay.py')),
        *(ROOT / relative for relative in ('scripts/work/W289/protocol.py',
                                          'scripts/work/W130/algebra.py',
                                          'scripts/work/W130/hyperbola.py',
                                          'scripts/work/W130/independent_replay.py',
                                          'scripts/work/W130/screen.py')),
    )


def generate():
    if (BULK / 'commitment.json').exists():
        raise FileExistsError('This cohort is already committed')
    rng = Random(SEED)
    cases = [case for i in range(24) for case in build_group(rng, i)]
    rng.shuffle(cases)
    public = []
    answers = {}
    oracle = {}
    for i, (ticket, answer, exact) in enumerate(cases, 1):
        name = f'packet-{i:02}'
        public.append({'id': name, **ticket})
        answers[name] = answer
        allowed = set(eligibility(ticket['cells']))
        oracle[name] = [value if cell in allowed else None for cell, value in enumerate(exact)]
    protocol = BULK / 'protocol_frozen.md'
    protocol.write_bytes(NOTE.read_bytes())
    commitment = {'seed': SEED, 'arms': ARMS, 'case_cpu_seconds': CASE_CPU,
                  'input_sha256': write_json(BULK / 'input.json', public),
                  'oracle_sha256': write_json(BULK / 'oracle.json', oracle),
                  'answers_sha256': write_json(BULK / 'answers.json', answers),
                  'sources': [pin(path) for path in source_paths()],
                  'protocol': pin(protocol), 'trade_input': pin(TRADE)}
    print('Committed', len(public), 'tickets at', write_json(BULK / 'commitment.json', commitment))


def serve():
    commitment = read_json(BULK / 'commitment.json')
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    values = read_json(BULK / 'oracle.json', commitment['oracle_sha256'])
    allowed = {packet['id']: set(eligibility(tuple(map(tuple, packet['cells'])))) for packet in public}
    used = {(ticket, arm): set() for ticket in allowed for arm in ARMS}
    spent = dict.fromkeys(allowed, 0.0)
    for line in sys.stdin:
        start = process_time()
        ticket, arm, where = json.loads(line)
        seen = used[ticket, arm]
        if len(seen) == DEPTH or where not in allowed[ticket] or where in seen:
            raise ValueError(f'Ineligible probe {ticket} {arm} {where}')
        seen.add(where)
        value = values[ticket][where]
        assert 0 <= value < P
        print(value, flush=True)
        spent[ticket] += process_time()-start
    write_json(BULK / 'oracle_cpu.json', spent)


def snapshot(cubic, cubic_masks, sparse_masks, row_masks):
    return {'cubics': proof(cubic_masks), 'sparse': proof(sparse_masks),
            'rows': proof(row_masks), 'domains': cubic.domains(cubic_masks)}


def joint_pick(cubic, cube_masks, sparse, sparse_masks, rows, row_masks, available):
    if not any(cube_masks):
        return (0, 0, available[0])
    hist = cubic.histogram
    count_sparse = sparse.counts_all(sparse_masks) if any(sparse_masks) else [0]*(P*P)
    count_rows = rows.counts_all(row_masks) if any(row_masks) else [0]*(P*P)
    profiles = {}
    best = None
    for point in available:
        names = cubic.labels(point)
        if names not in profiles:
            profiles[names] = cubic.options(cube_masks, names)
        counts, ambiguity = profiles[names]
        cost = *comparison_score(hist, counts, count_sparse[point]+count_rows[point], ambiguity, True), point
        if best is None or cost < best:
            best = cost
    return best


def dialogue(request, name, arm, available, cubic, cube_masks, sparse, sparse_masks, rows, row_masks):
    trace = []
    hist = cubic.histogram
    for _ in range(DEPTH):
        if arm == 'w335':
            overlap, ambiguity, point = min(rank(cubic, cube_masks, sparse, sparse_masks, available, True))
        elif arm == 'joint':
            overlap, ambiguity, point = joint_pick(cubic, cube_masks, sparse, sparse_masks, rows,
                                                    row_masks, available)
        else:
            point = available[0]
        possible, uncertainty = cubic.options(cube_masks, cubic.labels(point))
        sparse_pack = sparse.counts_at(sparse_masks, point)
        row_pack = rows.counts_at(row_masks, point)
        if arm == 'row_major':
            overlap, ambiguity = comparison_score(hist, possible, sparse_pack+row_pack, uncertainty, True)
        available.remove(point)
        raw = request(name, arm, point)
        cube_masks = cubic.update(cube_masks, point, raw)
        sparse_masks = sparse.update(sparse_masks, point, raw)
        row_masks = rows.update(row_masks, point, raw)
        trace.append({'probe': point, 'reply': raw, 'cost': [overlap, ambiguity],
                      'cubic_split': possible,
                      'sparse_split': [hist.count(sparse_pack, z) for z in range(P)],
                      'row_split': [hist.count(row_pack, z) for z in range(P)],
                      'state': snapshot(cubic, cube_masks, sparse_masks, row_masks)})
    return {'dialogue': trace, 'charts': [list(iter_bits(mask)) for mask in cube_masks]}


def solve_ticket(packet, request, histogram):
    name = packet['id']
    cells, raw = tuple(map(tuple, packet['cells'])), tuple(packet['labels'])
    start = process_time()
    record = {}
    stage = 'fit'
    try:
        # A half second is available for oracle processing and per-ticket I/O.
        with cpu_cap(CASE_CPU-0.5):
            cubic, cube_masks, fitted = fit_cubic(cells, raw, RESERVE, histogram)
            sparse = TradeCatalogue(packet['axes'], read_sparse_edits(), histogram)
            rows = RowCatalogue(sparse.parents, histogram)
            sparse_masks, sparse_repairs = sparse.fit(cells, raw)
            row_masks, row_repairs = rows.fit(cells, raw)
            record.update(fit_cubics=fitted, sparse_repairs=sparse_repairs, row_repairs=row_repairs,
                          initial=snapshot(cubic, cube_masks, sparse_masks, row_masks),
                          fit_cpu_seconds=process_time()-start)
            for arm in ARMS:
                stage = arm
                begin = process_time()
                record[arm] = dialogue(request, name, arm, eligibility(cells), cubic, cube_masks,
                                       sparse, sparse_masks, rows, row_masks)
                record[arm]['cpu_seconds'] = process_time()-begin
    except CpuCap:
        record['capped'] = stage
    record['cpu_seconds'] = process_time()-start
    return record


def read_sparse_edits():
    # The receipt is small, and only its forty replacement entries are used.
    edits = read_edits()
    assert len(edits) == 40
    return edits


def solve():
    commitment = read_json(BULK / 'commitment.json')
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    with Popen([sys.executable, '-B', __file__, 'serve'], stdin=PIPE, stdout=PIPE, text=True) as server:
        def request(ticket, arm, point):
            server.stdin.write(json.dumps([ticket, arm, point])+'\n')
            server.stdin.flush()
            return int(server.stdout.readline())

        histogram = ShiftHistogram(P)
        records = {}
        for i, packet in enumerate(public, 1):
            records[packet['id']] = solve_ticket(packet, request, histogram)
            if i % 8 == 0:
                spent = sum(row['cpu_seconds'] for row in records.values())
                print(f'Sealed-ready {i}/{len(public)}, {spent:.3f} CPU s', flush=True)
        server.stdin.close()
        assert server.wait() == 0
    seal = {'input_sha256': commitment['input_sha256'], 'answers_sha256': commitment['answers_sha256'],
            'oracle_cpu': pin(BULK / 'oracle_cpu.json'), 'records': records}
    digest = write_json(BULK / 'sealed.json', seal)
    write_json(BULK / 'sealed_commitment.json', {'sha256': digest})
    print('Dialogues and forecasts sealed at', digest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('generate', 'serve', 'solve'))
    {'generate': generate, 'serve': serve, 'solve': solve}[parser.parse_args().stage]()
