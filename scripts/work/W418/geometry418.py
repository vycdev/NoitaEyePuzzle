"""Exact identity-chart row lower bounds and paired schedule ablations."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import median
from time import process_time

from settings418 import BULK, DEPTH, FIT, NOTE, PAIRS, P, RESERVE, RESULTS, CpuCap, cpu_cap, pin, read_json, write_json
from audit335 import explicit_projections
from catalogue384 import images
from schedule import choose_frontier
from run418 import sealed
from w335 import iter_bits
from w352_replay import fit_rows_literal, repair_sequences


def optimum_rows(size, outside, edges, prefix, budget):
    """Exhaust inside choices and optimize outside vertices by residual degree."""
    free = sorted(set(range(size))-prefix)
    outer = sorted(set(free) & outside)
    inner = sorted(set(free)-outside)
    residual = [edge for edge in edges if prefix.isdisjoint(edge)]
    cross = {x: 0 for x in outer}
    inside_edges = []
    bit = {v: 1 << i for i, v in enumerate(inner)}
    for x, y in residual:
        if x in bit and y in bit:
            inside_edges.append(bit[x] | bit[y])
        elif x in cross:
            cross[x] |= bit[y]
        else:
            assert y in cross
            cross[y] |= bit[x]
    needed = budget-len(prefix)
    full = (1 << len(inner))-1
    weight = [len(tuple(iter_bits(i))) for i in range(full+1)]
    best = None
    for mask, a in enumerate(weight):
        b = needed-a
        if not 0 <= b <= len(outer):
            continue
        left = full ^ mask
        degrees = sorted(((-weight[neighbor & left], x) for x, neighbor in cross.items()))
        untouched = comb(len(outer)-b, 2) + sum(left & edge == edge for edge in inside_edges)
        untouched -= sum(degree for degree, _ in degrees[b:])
        chosen = tuple(sorted((*prefix, *(inner[i] for i in iter_bits(mask)), *(x for _, x in degrees[:b]))))
        if best is None or (untouched, chosen) < best:
            best = untouched, chosen
    return best


def independent_optimum(size, outside, edges, prefix, budget):
    remain = sorted(set(range(size))-prefix)
    to_index = {x: i for i, x in enumerate(remain)}
    inner = {i for i, x in enumerate(remain) if x not in outside}
    residual = [(to_index[x], to_index[y]) for x, y in edges if prefix.isdisjoint((x, y))]
    frontier = choose_frontier(len(remain), inner, residual, budget-len(prefix))
    outside_count = len(outside-prefix)
    optimum = min((comb(outside_count-b, 2) + len(residual) - row['covered'],
                   tuple(sorted((*prefix, *(remain[i] for i in row['rows']))))) for b, row in frontier.items())
    return optimum


def tiny():
    size = 5
    outside = {2, 3, 4}
    visible = tuple(edge for edge in combinations(range(size), 2) if not outside.issuperset(edge))
    n = 0
    for mask in range(1 << len(visible)):
        edges = [visible[i] for i in iter_bits(mask)]
        same = set(edges) | set(combinations(sorted(outside), 2))
        for prefix in (set(), {0}, {2}, {0, 3}):
            for k in range(len(prefix), size+1):
                available = [plan for plan in combinations(range(size), k) if prefix.issubset(plan)]
                truth = min((sum(set(plan).isdisjoint(pair) for pair in same), plan) for plan in available)
                assert optimum_rows(size, outside, edges, prefix, k) == truth
                assert independent_optimum(size, outside, edges, prefix, k) == truth
                n += 1
    return n


def affine_replay(packet, ticket, selected, maps):
    (a, b), (c, d), (e, f) = packet['axes']
    parent = bytes((e*(a*x+b+c*y+d)+f) % P for x in range(P) for y in range(P))
    fit = ticket['fit']
    cells = tuple(map(tuple, packet['cells']))
    outside = set(fit['seed']['outside'])
    assert outside == set(range(P))-{x for repair in repair_sequences(cells) for x, _ in repair}
    patches, fit_masks, digest = fit_rows_literal(parent, cells, tuple(packet['labels']), P)
    assert digest == fit['row_repairs']
    identity = {pair for pair, mask in zip(PAIRS, fit_masks) if mask & 1}
    assert {pair for pair in identity if outside.issuperset(pair)} == set(combinations(sorted(outside), 2))
    edges = [pair for pair in sorted(identity) if not outside.issuperset(pair)]
    track = {arm: [step['point'] for step in decision['dialogue']] for arm, decision in ticket['arms'].items()}
    seed = fit['seed']
    prefix = [seed['points'][i] for i in seed['subsets'][selected == 'reserve_hard']]
    assert track[selected][:len(prefix)] == prefix
    fixed = {point//P for point in prefix}
    unrestricted = optimum_rows(P, outside, edges, set(), DEPTH)
    restricted = optimum_rows(P, outside, edges, fixed, DEPTH)
    for required, optimum in ((set(), unrestricted), (fixed, restricted)):
        assert independent_optimum(P, outside, edges, required, DEPTH) == optimum
        assert sum(set(optimum[1]).isdisjoint(pair) for pair in identity) == optimum[0]
    name = min(parent[point] for point in prefix)
    forbidden = set(cells) | set(FIT) | set(RESERVE)

    def fill(rows):
        points = []
        for row in rows:
            choices = [p for p in range(row*P, (row+1)*P) if divmod(p, P) not in forbidden]
            points.append(next((point for point in choices if parent[point] == name), choices[0]))
        return prefix+points

    track['outside_full'] = seed['points']
    track['outside_fill'] = fill(sorted(outside-fixed)[:DEPTH-len(prefix)])
    track['identity_graph_fill'] = fill(sorted(set(restricted[1])-fixed))
    outcomes = {}
    for arm, points in track.items():
        assert len(points) == len(set(points)) == DEPTH
        words = bytes(parent[point] for point in points)
        back_project = explicit_projections(words, P)

        @lru_cache(maxsize=None)
        def forward(word, mask):
            return sum(1 << i for i in iter_bits(mask) if word.translate(maps[i]) == words)

        live = set()
        for pair, patch, mask in zip(PAIRS, patches, fit_masks):
            word = bytes(patch.get(point, parent[point]) for point in points)
            keep = back_project.get(tuple(word), 0) & mask
            assert forward(word, mask) == keep
            if keep:
                live.add(pair)
        used = {point//P for point in points}
        blind = {pair for pair in identity if used.isdisjoint(pair)}
        assert blind <= live and len(live) >= unrestricted[0]
        if arm in ticket['arms']:
            assert len(live) == ticket['arms'][arm]['dialogue'][-1]['row']['tables']
            assert bytes(row['reply'] for row in ticket['arms'][arm]['dialogue']) == words
        outcomes[arm] = {'points': points, 'remaining': len(live), 'identity_unhit': len(blind),
                         'extra': len(live-blind), 'distinct_rows': len(used), 'outside_rows': len(used & outside)}
    return {'unrestricted': unrestricted, 'prefix_restricted': restricted, 'schedule': outcomes,
            'identity_fit_pairs': len(identity), 'outside': len(outside)}


def main():
    assert not (RESULTS / 'geometry.json').exists()
    snapshot = BULK / 'geometry_frozen.md'
    snapshot.write_bytes(NOTE.read_bytes())
    checks = tiny()
    start = process_time()
    _, _, groups, digest, dialogue, _ = sealed('holdout')
    graded = read_json(RESULTS / 'holdout.json')
    assert graded['dialogue'] == digest
    selected = graded['effect']['selected']
    maps = images()
    output = []
    for packets, group, result in zip(groups, dialogue['groups'], graded['groups']):
        name, = [ticket['id'] for ticket in result['tickets'] if ticket['kind'] == 'affine']
        packet, = [p for p in packets if p['id'] == name]
        begin = process_time()
        try:
            remainder = 720-(begin-start)
            if remainder <= 0:
                raise CpuCap()
            with cpu_cap(min(30, remainder)):
                record = affine_replay(packet, group['tickets'][name], selected, maps)
        except CpuCap:
            record = {'capped': True}
        output.append({'id': name, 'cpu_seconds': process_time()-begin, **record})
    complete = [row for row in output if 'capped' not in row]
    effects = {}
    for policy in complete[0]['schedule'] if complete else ():
        values = [row['schedule'][policy] for row in complete]
        differences = Counter(row['schedule'][selected]['remaining']-row['schedule'][policy]['remaining']
                              for row in complete)
        effects[policy] = {'median': median(item['remaining'] for item in values),
                           'median_above_floor': median(item['remaining']-row['unrestricted'][0]
                                                       for row, item in zip(complete, values)),
                           'paired_differences': dict(differences)}
    value = {'protocol': pin(snapshot), 'source': pin(Path(__file__).resolve()), 'tiny_optima': checks,
             'source_seal': digest, 'selected': selected, 'records': output, 'effects': effects,
             'cpu_seconds': process_time()-start}
    print('Geometry receipt', write_json(RESULTS / 'geometry.json', value), effects, flush=True)


if __name__ == '__main__':
    main()
