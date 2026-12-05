"""Extend the analytical stopping bounds beyond twelve replies without querying."""

from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import median
from time import process_time

from settings418 import BULK, NOTE, PAIRS, P, RESERVE, RESULTS, CpuCap, cpu_cap, pin, read_json, write_json
from chart_floor418 import compensation_floor
from dose418 import bound_curve
from run418 import sealed
from schedule import choose_frontier
from w352_replay import fit_rows_literal, repair_sequences


def verify(packet, original, baseline):
    (a, b), (c, d), (e, f) = packet['axes']
    parent = bytes((e*(a*x+b+c*y+d)+f) % P for x in range(P) for y in range(P))
    cells = tuple(map(tuple, packet['cells']))
    inside = {x for repaired in repair_sequences(cells) for x, _ in repaired}
    outside = set(range(P))-inside
    raw = set(packet['labels'])
    reserves = Counter(parent[x*P+y] for x, y in RESERVE if parent[x*P+y] not in raw)
    u = len(reserves)-any(count == 1 for count in reserves.values())
    assert P-len(raw) > 17
    _, masks, digest = fit_rows_literal(parent, cells, tuple(packet['labels']), P)
    assert digest == original['fit']['row_repairs']
    identity = {pair for pair, mask in zip(PAIRS, masks) if mask & 1}
    invisible = set(combinations(sorted(outside), 2))
    assert invisible <= identity
    visible = sorted(identity-invisible)
    curve = bound_curve(P, outside, visible, 16)
    assert curve[12] == (baseline['unrestricted'][0], tuple(baseline['unrestricted'][1]))
    assert u == baseline['unseen_reserve_minimum']
    output = {}
    for q in range(13, 17):
        frontier = choose_frontier(P, inside, visible, q)
        alternatives = []
        for r, entry in frontier.items():
            value = comb(len(outside)-r, 2)+len(visible)-entry['covered']
            extra = compensation_floor(len(outside), r, len(raw), q, u)
            alternatives.append((value, extra, tuple(entry['rows'])))
        bare, witness = curve[q]
        assert min((a, rows) for a, _b, rows in alternatives) == (bare, witness)
        assert sum(set(witness).isdisjoint(pair) for pair in identity) == bare
        # For a path repeating inside rows, q-r may exceed the number
        # of inside rows. Give such a path credit for visiting all of them.
        with_repeated_rows = [comb(len(outside)-r, 2)+compensation_floor(len(outside), r, len(raw), q, u)
                              for r in range(max(0, q-len(inside)))]
        strongest = min([a+b for a, b, _ in alternatives]+with_repeated_rows)
        output[q] = {'bare': bare, 'reserve_conditioned': strongest, 'witness_rows': witness}
    return output


def main():
    assert not (RESULTS / 'extended_budget.json').exists()
    snapshot = BULK / 'extended_budget_frozen.md'
    snapshot.write_bytes(NOTE.read_bytes())
    _, _, groups, digest, dialogue, _ = sealed('holdout')
    grade = read_json(RESULTS / 'holdout.json')
    floor = read_json(RESULTS / 'chart_floor.json')
    geometry = read_json(RESULTS / 'geometry.json')
    assert digest == grade['dialogue'] == floor['source_seal'] == geometry['source_seal']
    target = floor['target']
    output = []
    start = process_time()
    for packets, group, receipt, old, geo in zip(groups, dialogue['groups'], grade['groups'], floor['records'], geometry['records']):
        name, = [ticket['id'] for ticket in receipt['tickets'] if ticket['kind'] == 'affine']
        packet, = [p for p in packets if p['id'] == name]
        assert old['id'] == geo['id'] == name
        begin = process_time()
        try:
            remaining = 720-(begin-start)
            if remaining <= 0 or old.get('capped') or geo.get('capped'):
                raise CpuCap()
            with cpu_cap(min(30, remaining)):
                record = {'curve': verify(packet, group['tickets'][name], {**old, 'unrestricted': geo['unrestricted']})}
        except CpuCap:
            record = {'capped': True}
        output.append({'id': name, 'cpu_seconds': process_time()-begin, **record})
    summary = {}
    if not any(row.get('capped') for row in output):
        for q in range(13, 17):
            vals = [row['curve'][q] for row in output]
            summary[q] = {'bare_median': median(row['bare'] for row in vals),
                          'reserve_conditioned_median': min(
                              median(row['bare'] if i in free else row['reserve_conditioned'] for i, row in enumerate(vals))
                              for free in combinations(range(len(vals)), 2))}
    result = {'source': pin(Path(__file__).resolve()), 'protocol': pin(snapshot), 'source_seal': digest,
              'target': target, 'summary': summary, 'records': output, 'cpu_seconds': process_time()-start}
    print('Extended-budget receipt', write_json(RESULTS / 'extended_budget.json', result), summary, flush=True)


if __name__ == '__main__':
    main()
