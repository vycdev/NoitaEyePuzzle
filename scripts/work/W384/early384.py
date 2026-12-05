"""Exhaust one- and two-probe rejection on the unique-chart primary hard fits."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from time import process_time

from settings384 import ARMS, BULK, CHARTS, FIT, FIT_ROWS, NOTE, P, RESERVE, RESULTS
from audit335 import explicit_projections
from catalogue384 import images, make_word
from model import CpuCap, cpu_cap, pin, read_json, write_json
from probe335 import ChartHistogram
from replay384 import legal_places, transcript_inputs
from screen import make_table
from w317_replay import literal
from w335 import iter_bits, popcount
from w352_replay import repair_sequences

CASE_CPU = 10
TOTAL_CPU = 300


def traded_x(a, b, x):
    return b if x == a else a if x == b else x


def one(packet, record, grade, histogram, maps):
    form, groups = record['fit_cubics'][0]
    cube_chart, = {j for _, menu in groups for j in menu}
    fixed_reserves = [maps[cube_chart][literal(form, x, y)] for x, y in RESERVE]
    assert [[z] for z in fixed_reserves] == record['initial_domains']
    grid = make_table('linear_sum', packet['axes'], None, P)
    assert all(literal(form, x, y) == grid[x][y] for x in range(P) for y in range(P))
    cells = tuple(map(tuple, packet['cells']))
    variants = tuple(repair_sequences(cells))
    true_repair = variants.index(FIT)
    assert all(r not in (0, true_repair) for r, _ in groups)
    inside = {x for variant in variants for x, _ in variant}
    labels = tuple(packet['labels'])
    direct = histogram.word_filter(labels)
    projected = explicit_projections(labels, P)
    hard = []
    for pair in combinations(FIT_ROWS, 2):
        names = tuple(make_word(grid, FIT, pair))
        mask = projected.get(names, 0)
        assert mask == direct(names)
        mask &= ~(1 << cube_chart)
        if mask:
            hard.append((pair, mask))
    assert hard and dict(hard)[tuple(grade['pair'])] & (1 << CHARTS.index(tuple(grade['planted_chart'])))
    stride = len(CHARTS)

    @lru_cache(maxsize=None)
    def literal_fits(mask, name, reply):
        return sum(1 << j for j in iter_bits(mask) if maps[j][name] == reply)

    classes = defaultdict(list)
    survivors = {}
    decisive_outside = 0
    for location in legal_places(cells):
        x, y = divmod(location, P)
        target = maps[cube_chart][grid[x][y]]
        result = actual = 0
        for i, ((a, b), mask) in enumerate(hard):
            name = grid[traded_x(a, b, x)][y]
            result |= (histogram.replies[name][target] & mask) << (stride*i)
            actual |= literal_fits(mask, name, target) << (stride*i)
        assert result == actual
        classes[result].append(location)
        survivors[location] = result
        decisive_outside += not result and x not in inside
    best, pair_count = None, None
    decisive_single = classes.get(0, [])
    paired_classes = 0
    if decisive_single:
        best = [decisive_single[0]]
    else:
        pair_count = 0
        class_worlds = {mask: set(iter_bits(mask)) for mask in classes}
        for a, b in combinations(classes, 2):
            paired_classes += 1
            separates = not (a & b)
            assert separates == class_worlds[a].isdisjoint(class_worlds[b])
            if separates:
                pair_count += len(classes[a])*len(classes[b])
                coordinates = sorted((classes[a][0], classes[b][0]))
                if best is None or coordinates < best:
                    best = coordinates
    if best:
        literal_target = tuple(maps[cube_chart][grid[p//P][p%P]] for p in best)
        for (a, b), mask in hard:
            traded_names = tuple(grid[traded_x(a, b, p//P)][p%P] for p in best)
            assert all(tuple(maps[j][z] for z in traded_names) != literal_target for j in iter_bits(mask))
    original = {}
    for arm in ARMS:
        probes = record['plan']['points'][arm]
        live = survivors[probes[0]] & survivors[probes[1]]
        original[arm] = {'remaining_at_one': popcount(survivors[probes[0]]),'remaining_at_two': popcount(live)}
    return {'fitted_hard_row_pairs': len(hard),'fitted_hard_worlds': sum(popcount(mask) for _, mask in hard),
            'eligible_coordinates': len(survivors), 'survivor_mask_classes': len(classes),
            'decisive_single_cells': len(decisive_single), 'decisive_single_outside_fit_rows': decisive_outside,
            'checked_two_probe_class_pairs': paired_classes, 'decisive_two_cell_subsets': pair_count,
            'selected': best, 'minimum': len(best) if best else None, 'fixed_reserves': fixed_reserves,
            'literal_chart_pair_types': literal_fits.cache_info().currsize, 'original': original}


def run():
    assert not (RESULTS / 'early.json').exists()
    start = process_time()
    frozen = BULK / 'early_frozen.md'
    frozen.write_bytes(NOTE.read_bytes())
    assert '### Follow-up E' in frozen.read_text()
    _, public, seal, sealed, _ = transcript_inputs()
    comparison = read_json(RESULTS / 'comparison.json')
    assert comparison['sealed_sha256'] == seal
    grades = {row['id']: row for row in comparison['tickets']}
    histogram = ChartHistogram(P)
    maps = images()
    cases = {}
    for packet in public:
        name = packet['id']
        grade = grades[name]
        if grade['kind'] != 'hard':
            continue
        start_case = process_time()
        if grade.get('affine_chart_count') != 1 or grade.get('plan_status') != 'affine_cubic':
            result = {'status': 'not_eligible'}
        else:
            try:
                remaining = min(CASE_CPU, TOTAL_CPU-(start_case-start))
                if remaining <= 0:
                    raise CpuCap()
                with cpu_cap(remaining):
                    result = {**one(packet, sealed['records'][name], grade, histogram, maps), 'status': 'verified'}
            except CpuCap:
                result = {'status': 'capped'}
        cases[name] = {**result, 'cpu_seconds': process_time()-start_case}
    totals = Counter(str(case.get('minimum')) if case['status'] == 'verified' else case['status']
                     for case in cases.values())
    report = {'source': pin(Path(__file__).resolve()), 'protocol': pin(frozen), 'seal': seal, 'totals': totals,
              'cases': cases, 'cpu_seconds': process_time()-start}
    print('Early exact SHA-256', write_json(RESULTS / 'early.json', report), totals, flush=True)


if __name__ == '__main__':
    run()
