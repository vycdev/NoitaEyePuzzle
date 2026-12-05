"""Lower-bound and classify chart-compensated invisible row swaps."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import median
from time import process_time

from settings418 import BULK, CHARTS, DEPTH, NOTE, PAIRS, P, RESERVE, RESULTS, CpuCap, cpu_cap, pin, read_json, write_json
from catalogue384 import images
from schedule import choose_frontier
from run418 import sealed
from w335 import iter_bits
from w352_replay import fit_rows_literal, repair_sequences


def compensation_floor(b, r, d, q, required):
    unique = max(0, 2*required+2*r-3*q)
    partners = max(0, b-r-d-q+1)
    return unique*partners


def tiny():
    p = 7
    outside = list(range(1, p))
    pairs = tuple(combinations(outside, 2))
    names = tuple(range(1, p))
    menu = ((), *combinations(names, 2))
    maps = [bytes(b if z == a else a if z == b else z for z in range(p))
            for a, b in ((0, 0), *menu[1:])]
    parent = bytes((x+2*y) % p for x in range(p) for y in range(p))
    grid = {(a, b): bytes(parent[(b if x == a else a if x == b else x)*p+y] for x in range(p) for y in range(p))
            for a, b in pairs}
    checked = 0
    for q in (2, 3):
        for schedule in combinations(range(p*p), q):
            if not {1, 2}.issubset(parent[i] for i in schedule):
                continue
            occupied = {i//p for i in schedule}.intersection(outside)
            count = 0
            for pair in pairs:
                count += any(all(image[grid[pair][i]] == parent[i] for i in schedule) for image in maps)
            assert count >= comb(len(outside)-len(occupied), 2) + compensation_floor(len(outside), len(occupied), 1, q, 2)
            checked += 1
    return checked


def classify(points, grid, p, a, b, allowed):
    """An identity-path discrepancy pins both endpoints of the only legal swap."""
    labels = [(point//p, grid[point]) for point in points]
    touched = {row for row, _ in labels}.intersection((a, b))
    if not touched:
        return 'untouched' if () in allowed else 'ruled_out'
    moves = {a: b, b: a}
    changed = [(grid[moves[point//p]*p+point%p], grid[point]) for point in points if point//p in touched]
    assert all(x != y for x, y in changed)
    swap = tuple(sorted(changed[0]))
    if swap not in allowed or any(tuple(sorted(pair)) != swap for pair in changed):
        return 'ruled_out'
    if any(row not in touched and old in swap for row, old in labels):
        return 'ruled_out'
    return 'one_row' if len(touched) == 1 else 'two_rows'


def trial(packet, original, geometry, maps):
    (a, b), (c, d), (e, f) = packet['axes']
    parent = bytes((e*(a*x+b+c*y+d)+f) % P for x in range(P) for y in range(P))
    targets = [parent[x*P+y] for x, y in RESERVE]
    labels = set(packet['labels'])
    unseen = set(range(P))-labels
    need = Counter(v for v in targets if v in unseen)
    u = len(need)-any(count == 1 for count in need.values())
    cells = tuple(map(tuple, packet['cells']))
    outside = set(range(P))-{x for repaired in repair_sequences(cells) for x, _ in repaired}
    inside = set(range(P))-outside
    patches, masks, digest = fit_rows_literal(parent, cells, tuple(packet['labels']), P)
    fit = original['fit']
    assert digest == fit['row_repairs']
    cubic = sum(1 << i for i in {j for _, menu in fit['tables'][0][1] for j in menu})
    allowed = {CHARTS[i] for i in iter_bits(cubic)}
    assert () in allowed and set(combinations(sorted(unseen), 2)) <= allowed and len(unseen) > DEPTH+1
    invisible = [(pair, patch) for pair, mask, patch in zip(PAIRS, masks, patches) if outside.issuperset(pair)
                 if mask == cubic]
    assert len(invisible) == comb(len(outside), 2)
    visible_identity = [pair for pair, mask in zip(PAIRS, masks) if mask & 1 and not outside.issuperset(pair)]
    frontier = choose_frontier(P, inside, visible_identity, DEPTH)
    before = {}
    for r, entry in frontier.items():
        base = comb(len(outside)-r, 2)+len(visible_identity)-entry['covered']
        extra = compensation_floor(len(outside), r, len(labels), DEPTH, u)
        before[r] = (base, extra)
    assert min(base for base, _ in before.values()) == geometry['unrestricted'][0]
    bound = min(base+extra for base, extra in before.values())
    current = {}
    for arm, rec in geometry['schedule'].items():
        points = rec['points']
        expected = bytes(parent[p] for p in points)
        ids = tuple(iter_bits(cubic))

        @lru_cache(maxsize=None)
        def forward(word):
            return any(word.translate(maps[i]) == expected for i in ids)

        counts = Counter()
        for (x, y), patch in invisible:
            record = classify(points, parent, P, x, y, allowed)
            literal = forward(bytes(patch.get(point, parent[point]) for point in points))
            assert literal == (record != 'ruled_out')
            counts[record] += 1
        assert counts['untouched'] == comb(len(outside)-rec['outside_rows'], 2)
        assert len(invisible)-counts['ruled_out'] <= rec['remaining']
        if arm in original['arms']:
            enough = sum(len(domain) == 1 for domain in original['arms'][arm]['dialogue'][-1]['domains']) >= 8
        else:
            enough = True
        if enough:
            assert counts['one_row'] >= compensation_floor(len(outside), rec['outside_rows'], len(labels), DEPTH, u)
            assert rec['remaining'] >= bound
        current[arm] = {'profiles': counts, 'at_least_eight': enough}
    return {'unseen_reserve_minimum': u, 'stricter_bound': bound,
            'unrestricted': geometry['unrestricted'][0], 'all_outside_counts': before, 'arms': current}


def main():
    assert not (RESULTS / 'chart_floor.json').exists()
    snapshot = BULK / 'chart_floor_frozen.md'
    snapshot.write_bytes(NOTE.read_bytes())
    f7 = tiny()
    _, _, groups, digest, dialogue, _ = sealed('holdout')
    graded = read_json(RESULTS / 'holdout.json')
    geometry = read_json(RESULTS / 'geometry.json')
    assert digest == graded['dialogue'] == geometry['source_seal']
    maps = images()
    results = []
    start = process_time()
    for packets, group, receipt, geo in zip(groups, dialogue['groups'], graded['groups'], geometry['records']):
        name, = [ticket['id'] for ticket in receipt['tickets'] if ticket['kind'] == 'affine']
        assert name == geo['id']
        packet, = [p for p in packets if p['id'] == name]
        begin = process_time()
        try:
            remaining = 720-(begin-start)
            if remaining <= 0 or geo.get('capped'):
                raise CpuCap()
            with cpu_cap(min(30, remaining)):
                record = trial(packet, group['tickets'][name], geo, maps)
        except CpuCap:
            record = {'capped': True}
        elapsed = process_time()-begin
        results.append({'id': name, 'cpu_seconds': elapsed, **record})
    complete = not any(row.get('capped') for row in results)
    lower = None
    if complete:
        lower = min(median(row['unrestricted'] if i in free else row['stricter_bound']
                           for i, row in enumerate(results)) for free in combinations(range(len(results)), 2))
    data = {'protocol': pin(snapshot), 'source': pin(Path(__file__).resolve()), 'source_seal': digest,
            'tiny_schedules': f7, 'lower_median': lower, 'target': graded['effect']['baseline']*0.75,
            'records': results, 'cpu_seconds': process_time()-start}
    print('Chart-floor receipt', write_json(RESULTS / 'chart_floor.json', data), lower, data['target'], flush=True)


if __name__ == '__main__':
    main()
