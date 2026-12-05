"""Exhaust identity aliases whose wrong repair is at the other traded contact."""

from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from random import Random
from time import process_time

from settings384 import BULK, CHARTS, DEPTH, DIRECTIONS, FIT, FIT_ROWS, NOTE, P, RESERVE, RESULTS
from audit335 import explicit_projections
from catalogue384 import images, make_word
from chart_bound384 import discrepancies, formula, star_graph
from common import shifted
from model import CpuCap, cpu_cap, pin, read_json, write_json
from outside384 import joint
from probe335 import ChartHistogram, fit_cubic
from queries import optimum
from replay384 import legal_places
from subsets384 import literal_reserves
from w317_replay import independent_census, rename
from w335 import iter_bits
from w352_replay import repair_sequences

MAX_CASES = 256
FIT_CPU = 900
CASE_CPU = 12
CENSUS_CPU = 180
SEED = 2026120538407


def menu():
    analytical, brute = set(), set()
    for direction, site, other in product(range(4), range(len(FIT)), range(len(FIT))):
        if site == other:
            continue
        x, y = FIT[site]
        u, _ = FIT[other]
        sx, sy = DIRECTIONS[direction]
        delta = (u-x-sx) % P
        if sy:
            computed = delta*pow(sy % P, -1, P) % P
            slopes = [computed] if computed else []
        else:
            slopes = range(1, P) if delta == 0 else []
        analytical.update((direction, site, other, slope) for slope in slopes)
        brute.update((direction, site, other, slope) for slope in range(1, P)
                     if (x+sx+slope*(y+sy)) % P == (u+slope*y) % P)
    assert analytical == brute
    return sorted(analytical)


def examine(key, wrong, hist):
    direction, site, other, slope = key
    reported = FIT[:site]+(shifted(FIT[site], DIRECTIONS[direction], P),)+FIT[site+1:]
    x, _ = FIT[site]
    u, v = FIT[other]
    true_repair = 1+4*site+(direction ^ 1)
    wrong_repair = 1+4*other+wrong
    variants = tuple(repair_sequences(reported))
    assert variants[true_repair] == FIT
    read = lambda r, c: (r+slope*c) % P
    swap = tuple(sorted((read(x, v), read(*variants[wrong_repair][other]))))
    if swap[0] == swap[1]:
        return 'no_planting_swap', None
    trade = tuple(read(u if row == x else x if row == u else row, col) for row, col in FIT)
    raw = tuple(rename(swap, z) for z in trade)
    expected = tuple(read(*point) for point in variants[wrong_repair])
    if expected != raw:
        return 'no_identity_witness', None
    normal = [tuple(read(*point) for point in locations) for locations in variants]
    assert discrepancies(normal[true_repair], raw) == sorted((site, other))
    assert discrepancies(normal[0], raw) == [other]
    fast = tuple(map(hist.word_filter(raw), normal))
    project = explicit_projections(raw, P)
    assert fast == tuple(project.get(word, 0) for word in normal)
    if fast[0]:
        return 'affine_fit_at_reports', None
    if fast[true_repair]:
        return 'affine_fit_at_truth', None
    swap_bit = 1 << hist.indices[swap]
    if any(mask & swap_bit for mask in fast):
        return 'affine_fit_at_planted_chart', None
    union = 0
    for mask in fast:
        union |= mask
    chart_set = tuple(CHARTS[j] for j in iter_bits(union))
    unseen, star = star_graph(raw, chart_set, range(P), raw[other])
    reserve = tuple(read(r, c) for r, c in RESERVE)
    width = formula(reserve, unseen, star)
    assert width == len(optimum(chart_set, reserve, 8, P))
    data = {'key': key, 'cells': reported, 'raw': raw, 'chart': swap, 'repair': true_repair,
            'wrong_repair': wrong_repair, 'minimum_reserve_names': width, 'pair': tuple(sorted((x, u)))}
    return f'minimum_{width}', data


def verify(data, hist, transforms):
    cells, raw = data['cells'], data['raw']
    cubic, masks, fitting = fit_cubic(cells, raw, RESERVE, hist)
    reference = independent_census(cells, raw, RESERVE)
    assert reference['tables'] == fitting
    assert reference['forecasts'] == cubic.domains(masks)
    slope = data['key'][-1]
    form = (0, slope, 0, 0, 1, *([0]*11))
    parent = [groups for coefficients, groups in fitting if coefficients == form]
    assert len(parent) == 1
    groups = parent[0]
    assert 0 in dict(groups)[data['wrong_repair']]
    assert all(r not in (0, data['repair']) for r, _ in groups)
    ids = sorted({j for _, menu in groups for j in menu})
    assert hist.indices[data['chart']] not in ids
    if len(fitting) != 1:
        return {'status': 'competing_cubic', 'fitted_tables': len(fitting)}
    mask = masks[0]
    variants = tuple(repair_sequences(cells))
    inside = {x for variant in variants for x, _ in variant}
    outside = sorted(set(range(P))-inside)
    parent_grid = [[(x+slope*y) % P for y in range(P)] for x in range(P)]
    projection = explicit_projections(raw, P)
    worlds = [(pair, j) for pair in combinations(FIT_ROWS, 2)
              for j in iter_bits(projection.get(tuple(make_word(parent_grid, FIT, pair)), 0) & ~mask)]
    assert (data['pair'], hist.indices[data['chart']]) in worlds
    errors = discrepancies(tuple(parent_grid[x][y] for x, y in cells), raw)
    assert len(errors) == 1
    unseen, star = star_graph(raw, tuple(CHARTS[i] for i in ids), range(P), raw[errors[0]])
    target = bytes(parent_grid[x][y] for x, y in RESERVE)
    queries = joint(target, unseen, star, {CHARTS[j] for _, j in worlds})
    if len(queries) > DEPTH:
        return {'status': 'exceeds_12', 'minimum_names': len(queries)}
    coords = [(x, parent_grid[x].index(z)) for x, z in zip(outside, queries)]
    places = [x*P+y for x, y in coords]
    assert set(places) <= set(legal_places(cells))
    expected = {bytes(queries).translate(transforms[i]) for i in ids}
    for pair, j in worlds:
        assert make_word(parent_grid, coords, pair).translate(transforms[j]) not in expected
    worst = literal_reserves(places, parent_grid, ids, target, transforms)
    assert worst >= 8
    return {'status': 'verified', 'minimum_names': len(queries), 'worst_reserve': worst,
            'fitted_hard_worlds': len(worlds), 'chart_count': len(ids), 'points': places}


def run():
    assert not (RESULTS / 'wrong_site.json').exists()
    started = process_time()
    snap = BULK / 'wrong_site_frozen.md'
    snap.write_bytes(NOTE.read_bytes())
    assert '### Follow-up G' in snap.read_text()
    hist = ChartHistogram(P)
    transforms = images()
    submitted = menu()
    outcomes = defaultdict(Counter)
    catalogue = {}
    checked = 0
    try:
        with cpu_cap(CENSUS_CPU):
            for key, wrong in product(submitted, range(4)):
                outcome, data = examine(key, wrong, hist)
                checked += 1
                outcomes[key[0]][outcome] += 1
                if data:
                    identity = (key, data['chart'], data['raw'])
                    catalogue.setdefault(identity, data)
    except CpuCap:
        capped = True
    else:
        capped = False
    census_seconds = process_time()-started
    eligible = [record for record in catalogue.values() if record['minimum_reserve_names'] >= 7]
    rng = Random(SEED)
    selected = eligible if len(eligible) <= MAX_CASES else rng.sample(eligible, MAX_CASES)
    began = process_time()
    records = []
    for row in selected:
        one_started = process_time()
        try:
            remaining = min(CASE_CPU, FIT_CPU-(one_started-began))
            if remaining <= 0:
                raise CpuCap()
            with cpu_cap(remaining):
                result = verify(row, hist, transforms)
        except CpuCap:
            result = {'status': 'capped'}
        records.append({'key': row['key'], 'plant_chart': row['chart'], 'true_repair': row['repair'],
                        'wrong_repair': row['wrong_repair'], 'minimum_reserve_names': row['minimum_reserve_names'],
                        **result, 'cpu_seconds': process_time()-one_started})
    status = Counter(row['status'] for row in records)
    widths = Counter(row['minimum_names'] for row in records if 'minimum_names' in row)
    result = {'candidate_slope_tuples': len(submitted), 'candidate_repairs_checked': checked,
              'census_capped': capped, 'raw_outcomes': outcomes,
              'distinct_canonical_cases': len(catalogue),
              'distinct_by_direction_and_reserve_names': dict(Counter(
                  f'{row["key"][0]}/{row["minimum_reserve_names"]}' for row in catalogue.values())),
              'eligible_for_cubic_audit': len(eligible), 'selected_for_cubic_audit': len(selected),
              'selected_status': status, 'outside_probe_counts': widths,
              'census_cpu_seconds': census_seconds, 'cubic_audit_cpu_seconds': process_time()-began,
              'seed': SEED, 'protocol': pin(snap), 'source': pin(Path(__file__).resolve()), 'records': records}
    print('Wrong-site family SHA-256', write_json(RESULTS / 'wrong_site.json', result), status, widths, flush=True)


if __name__ == '__main__':
    run()
