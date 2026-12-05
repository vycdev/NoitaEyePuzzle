"""Certify minimum query budgets for the held-out median reduction."""

from itertools import combinations
from math import comb
from pathlib import Path
from statistics import median
from time import process_time

from settings418 import BULK, DEPTH, NOTE, PAIRS, P, RESERVE, RESULTS, CpuCap, cpu_cap, pin, read_json, write_json
from geometry418 import independent_optimum
from run418 import sealed
from w335 import iter_bits
from w352_replay import fit_rows_literal, repair_sequences


def bound_curve(size, outside, edges, max_budget):
    """For each inside subset, evaluate the strongest exterior additions in order."""
    inside = sorted(set(range(size))-outside)
    pos = {x: 1 << i for i, x in enumerate(inside)}
    outer = sorted(outside)
    interior = []
    adjacent = dict.fromkeys(outer, 0)
    for x, y in edges:
        if x in pos and y in pos:
            interior.append(pos[x] | pos[y])
        elif x in pos:
            adjacent[y] |= pos[x]
        else:
            adjacent[x] |= pos[y]
    full = (1 << len(inside))-1
    weight = [len(tuple(iter_bits(i))) for i in range(full+1)]
    winners = [None]*(max_budget+1)
    for selected, depth in enumerate(weight):
        if depth > max_budget:
            continue
        missed = selected ^ full
        losses = sum(missed & edge == edge for edge in interior)
        degrees = sorted((-weight[adjacent[x] & missed], x) for x in outer)
        losses -= sum(degree for degree, _ in degrees)
        chosen = [inside[i] for i in iter_bits(selected)]
        for b in range(min(len(outer), max_budget-depth)+1):
            value = losses+comb(len(outer)-b, 2), tuple(sorted(chosen))
            past = winners[depth+b]
            if past is None or value < past:
                winners[depth+b] = value
            if b < len(degrees):
                degree, x = degrees[b]
                losses += degree
                chosen.append(x)
    return winners


def certify(packet, original):
    cells = tuple(map(tuple, packet['cells']))
    (a, b), (c, d), (e, f) = packet['axes']
    parent = bytes((e*(a*x+b+c*y+d)+f) % P for x in range(P) for y in range(P))
    _, masks, digest = fit_rows_literal(parent, cells, tuple(packet['labels']), P)
    assert digest == original['fit']['row_repairs']
    outside = set(range(P))-{x for repaired in repair_sequences(cells) for x, _ in repaired}
    assert outside == set(original['fit']['seed']['outside'])
    identity = {pair for pair, mask in zip(PAIRS, masks) if mask & 1}
    assert set(combinations(sorted(outside), 2)) == {pair for pair in identity if outside.issuperset(pair)}
    visible = sorted(pair for pair in identity if not outside.issuperset(pair))
    values = bound_curve(P, outside, visible, DEPTH)
    for k, (floor, rows) in enumerate(values):
        assert len(rows) == k and len(set(rows)) == k
        assert sum(set(rows).isdisjoint(pair) for pair in identity) == floor
        assert independent_optimum(P, outside, visible, set(), k) == (floor, rows)
    return values


def summarize(records, target):
    if any('floor' not in row for row in records):
        return {'complete': False}
    curve = []
    for k in range(DEPTH+1):
        floor = median(record['floor'][k][0] for record in records)
        primary = median(row['primary_pairs'][k] for row in records)
        eight = sum(row['primary_correct'][k] >= 8 for row in records)
        complete9 = all('nine_pairs' in row for row in records)
        nine = median(row['nine_pairs'][k] for row in records) if complete9 else None
        universal_nine = sum(k >= row.get('nine_certificate_width', DEPTH+1) for row in records)
        assert primary >= floor and (nine is None or nine >= floor)
        curve.append({'probes': k, 'lower_bound': floor, 'original_median': primary, 'original_eight': eight,
                      'nine_median': nine, 'certified_nine': universal_nine})
    possible = next((row['probes'] for row in curve if row['lower_bound'] <= target), None)
    enough8 = next((row['probes'] for row in curve if row['original_median'] <= target and row['original_eight'] >= 22), None)
    enough9 = next((row['probes'] for row in curve if row['nine_median'] is not None and row['nine_median'] <= target
                    and row['certified_nine'] == len(records)), None)
    return {'complete': True, 'target': target, 'first_possible': possible, 'eight_upper': enough8, 'nine_upper': enough9,
            'curve': curve}


def main():
    assert not (RESULTS / 'dose.json').exists()
    snapshot = BULK / 'dose_frozen.md'
    snapshot.write_bytes(NOTE.read_bytes())
    _, _, groups, digest, dialogue, _ = sealed('holdout')
    graded = read_json(RESULTS / 'holdout.json')
    all_reserves = read_json(RESULTS / 'all_reserves.json')
    assert digest == graded['dialogue'] == all_reserves['source_seal']
    original_arm = graded['effect']['selected']
    target = graded['effect']['baseline']*0.75
    nine = {row['id']: row for row in all_reserves['results'] if 'verified' in row}
    result = []
    start = process_time()
    for packets, group, receipt in zip(groups, dialogue['groups'], graded['groups']):
        name, = [ticket['id'] for ticket in receipt['tickets'] if ticket['kind'] == 'affine']
        packet, = [p for p in packets if p['id'] == name]
        ticket = group['tickets'][name]
        begin = process_time()
        try:
            remaining = 960-(begin-start)
            if remaining <= 0:
                raise CpuCap()
            with cpu_cap(min(40, remaining)):
                floor = certify(packet, ticket)
        except CpuCap:
            record = {'capped': True}
        else:
            cases = [ticket['fit'], *ticket['arms'][original_arm]['dialogue']]
            (a, b), (c, d), (e, f) = packet['axes']
            reserves = [(e*(a*x+b+c*y+d)+f) % P for x, y in RESERVE]
            assert all(all(len(domain) != 1 or domain == [value] for domain, value in zip(row['domains'], reserves))
                       for row in cases)
            record = {'floor': floor, 'primary_pairs': [row['row']['tables'] for row in cases],
                      'primary_correct': [sum(len(dom) == 1 for dom in row['domains']) for row in cases]}
            if name in nine:
                extension = nine[name]
                record.update({'nine_pairs': [ticket['fit']['row']['tables'], *extension['verified']['identity']['pair_path']],
                               'nine_certificate_width': extension['seed_width']})
        elapsed = process_time()-begin
        result.append({'id': name, 'cpu_seconds': elapsed, **record})
        print('Dose checked', len(result), 'of', len(groups), round(elapsed, 3), flush=True)
    stats = summarize(result, target)
    value = {'protocol': pin(snapshot), 'source': pin(Path(__file__).resolve()), 'source_seal': digest,
             'stats': stats, 'records': result, 'cpu_seconds': process_time()-start}
    print('Dose receipt', write_json(RESULTS / 'dose.json', value), stats, flush=True)


if __name__ == '__main__':
    main()
