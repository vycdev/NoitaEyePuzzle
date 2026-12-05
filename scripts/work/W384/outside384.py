"""Use the chart-exclusion certificate on rows outside the fit stencil."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path
from time import process_time

from settings384 import BULK, CHARTS, DEPTH, FIT, FIT_ROWS, NOTE, P, RESERVE, RESULTS
from audit335 import explicit_projections
from catalogue384 import images, make_word
from chart_bound384 import discrepancies, star_graph
from focus384 import sealed_inputs
from model import CpuCap, cpu_cap, pin, read_json, write_json
from screen import make_table
from subsets384 import literal_reserves
from w317_replay import literal
from w335 import iter_bits
from w352_replay import repair_sequences

CASE_CPU = 12
TOTAL_CPU = 360


@lru_cache(maxsize=16384)
def minimum_cover(edges):
    if not edges:
        return ()
    a, b = edges[0]
    alternatives = [tuple(sorted((name, *minimum_cover(tuple(edge for edge in edges if name not in edge)))))
                    for name in (a, b)]
    return min(alternatives, key=lambda answer: (len(answer), answer))


def literal_cover(edges):
    endpoints = sorted({name for edge in edges for name in edge})
    for width in range(len(endpoints)+1):
        for choices in combinations(endpoints, width):
            names = set(choices)
            if all(names.intersection(edge) for edge in edges):
                return choices
    raise AssertionError('The full vertex set must cover the edges')


def joint(reserve, unseen, star, hard):
    weights = Counter(reserve)
    candidates = []
    assert len(unseen) > DEPTH+1
    for omitted in [None, *(z for z, count in weights.items() if count == 1)]:
        required = set(weights)-{omitted}
        forced = required & unseen
        visible = required-unseen
        edges = tuple(sorted(edge for edge in hard | {edge for edge in star if visible.intersection(edge)}
                             if not forced.intersection(edge)))
        extra = minimum_cover(edges)
        assert extra == literal_cover(edges)
        names = tuple(sorted(forced.union(extra)))
        candidates.append((len(names), names))
    return min(candidates)[1]


def one(packet, record, grade, prior, mixed_subset, maps):
    form, groups = record['fit_cubics'][0]
    chart_ids = sorted({j for _, menu in groups for j in menu})
    affine_mask = sum(1 << j for j in chart_ids)
    assert affine_mask & 1
    grid = make_table('linear_sum', packet['axes'], None, P)
    assert all(literal(form, x, y) == grid[x][y] for x in range(P) for y in range(P))
    raw = tuple(packet['labels'])
    cells = tuple(map(tuple, packet['cells']))
    repairs = tuple(repair_sequences(cells))
    true_repair = repairs.index(FIT)
    assert all(r not in (0, true_repair) for r, _ in groups)
    observed_wrong = tuple(grid[x][y] for x, y in cells)
    site, = discrepancies(observed_wrong, raw)
    unseen, star = star_graph(raw, tuple(CHARTS[j] for j in chart_ids), range(P), raw[site])
    target = bytes(grid[x][y] for x, y in RESERVE)
    projected = explicit_projections(raw, P)
    worlds = [(pair, j) for pair in combinations(FIT_ROWS, 2)
              for j in iter_bits(projected.get(tuple(make_word(grid, FIT, pair)), 0) & ~affine_mask)]
    hard = {CHARTS[j] for _, j in worlds}
    assert worlds and all(hard) and len(worlds) == prior['mixed']['groups']['hard']['fitted_worlds']
    names = joint(target, unseen, star, hard)
    assert all(set(names).intersection(edge) for edge in hard)
    result = {'minimum_names': len(names), 'names': names, 'hard_worlds': len(worlds), 'hard_chart_edges': sorted(hard),
              'mixed_minimum_in_its_own_positions': mixed_subset.get('minimum_count'),
              'mixed_augmented_same_chart_pairs': mixed_subset.get('augmented_blind_pairs')}
    if len(names) > DEPTH:
        return {**result, 'status': 'exceeds_12'}
    inside = {x for variant in repairs for x, _ in variant}
    outside = sorted(set(range(P))-inside)
    columns = [grid[x].index(z) for x, z in zip(outside, [*names, *([min(names)]*(DEPTH-len(names)))])]
    coordinates = list(zip(outside, columns))
    selected = [x*P+y for x, y in coordinates]
    prefix = selected[:len(names)]
    parent_prefix = bytes(names)
    cubic_replies = {parent_prefix.translate(maps[j]) for j in chart_ids}
    for pair, j in worlds:
        trade_prefix = make_word(grid, coordinates[:len(names)], pair)
        assert trade_prefix == parent_prefix and trade_prefix.translate(maps[j]) not in cubic_replies
    worst = literal_reserves(prefix, grid, chart_ids, target, maps)
    assert worst >= 8
    identity_word = bytes(grid[x][y] for x, y in coordinates)
    reverse = explicit_projections(identity_word, P)

    @lru_cache(maxsize=None)
    def literal_match(word):
        return any(word.translate(maps[j]) == identity_word for j in chart_ids)

    blind_rows = outside[DEPTH:]
    same = 0
    extras = []
    for pair in combinations(outside, 2):
        word = make_word(grid, coordinates, pair)
        survives = bool(reverse.get(tuple(word), 0) & affine_mask)
        assert survives == literal_match(word)
        same += word == identity_word
        if survives and word != identity_word:
            extras.append(pair)
    assert same == comb(len(blind_rows), 2)
    assert same <= mixed_subset.get('augmented_blind_pairs', same)
    return {**result, 'status': 'verified', 'coordinates': selected, 'literal_worst_reserve': worst,
            'outside_rows': len(outside), 'unprobed_rows': blind_rows, 'same_chart_pairs': same,
            'any_chart_pairs': same+len(extras), 'additional_chart_compatible_pairs': extras}


def run():
    assert not (RESULTS / 'outside.json').exists()
    start = process_time()
    protocol = BULK / 'outside_frozen.md'
    protocol.write_bytes(NOTE.read_bytes())
    assert '### Follow-up F' in protocol.read_text()
    _, public, seal, sealed, _ = sealed_inputs()
    comparison = read_json(RESULTS / 'focus_comparison.json')
    catalogue = read_json(RESULTS / 'catalogue.json')
    subsets = read_json(RESULTS / 'subsets.json')
    assert comparison['sealed_sha256'] == seal == catalogue['source_seals']['focus'] == subsets['seal']
    graded = {row['id']: row for row in comparison['tickets']}
    maps = images()
    receipts = {}
    for packet in public:
        name = packet['id']
        grade = graded[name]
        if grade['kind'] != 'hard':
            continue
        prior = catalogue['inputs'].get(f'focus/{name}', {})
        began = process_time()
        if 'mixed' not in prior or grade.get('plan_status') != 'affine_cubic' or not grade.get('affine_identity_chart'):
            result = {'status': 'unverified_initial_fit'}
        else:
            try:
                remaining = min(CASE_CPU, TOTAL_CPU-(began-start))
                if remaining <= 0:
                    raise CpuCap()
                with cpu_cap(remaining):
                    result = one(packet, sealed['records'][name], grade, prior, subsets['tickets'].get(name, {}), maps)
            except CpuCap:
                result = {'status': 'capped'}
        receipts[name] = {**result, 'cpu_seconds': process_time()-began}
    counts = Counter(x['status'] for x in receipts.values())
    width = Counter(x['minimum_names'] for x in receipts.values() if 'minimum_names' in x)
    report = {'source': pin(Path(__file__).resolve()), 'protocol': pin(protocol), 'seal': seal, 'tickets': receipts,
              'status_counts': counts, 'name_counts': width, 'cpu_seconds': process_time()-start}
    print('Outside-row certificates SHA-256', write_json(RESULTS / 'outside.json', report), counts, width, flush=True)


if __name__ == '__main__':
    run()
