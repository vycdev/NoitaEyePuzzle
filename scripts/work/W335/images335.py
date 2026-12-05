"""Test chart-invariant separation against an expanded catalogue of trade supports."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
from time import process_time

from w335 import (BULK, CPU_CAP, FIT, P, RESULTS, charts, coordinates, eligibility, flat,
                  iter_bits, popcount, proof, read_edits, read_json, write_json)
from audit335 import lit_fit_trades
from common import CpuCap, cpu_cap
from cover335 import ordered_worlds
from follow335 import ROOT_BULK, restrict
from pairs335 import edges_by_name, fit_source, greedy, label_masks
from probe335 import ChartHistogram, TradeCatalogue
from tiny335 import AXES, FIT as SMALL_FIT, HOLDOUT as SMALL_HOLDOUT, P as SMALL, build_case
from w317_replay import literal, rename

MULTIPLIERS = (1, -1, 2, -2)


def candidates(edits, p):
    forms = []
    for gain in MULTIPLIERS:
        for transpose in (False, True):
            moved = {}
            for (x, y), z in edits.items():
                u, v = (y, x) if transpose else (x, y)
                moved[gain*u % p, gain*v % p] = gain*z % p
            forms.append(((gain, transpose), moved))
    return forms


def signed(edits, p):
    return {(x, y): (z-x-y) % p for (x, y), z in edits.items()}


def shape(edits, p):
    differences = signed(edits, p)
    return min(tuple(sorted(((x-a) % p, (y-b) % p, d) for (x, y), d in differences.items()))
               for a, b in differences)


def primary_types(edits, p):
    unique = {}
    for spec, moved in candidates(edits, p):
        unique.setdefault(shape(moved, p), (spec, moved))
    return tuple(unique.values())


def independent_types(edits, p):
    unique = []
    actions = []
    for spec, moved in candidates(edits, p):
        changes = signed(moved, p)
        orbit = None
        for i, (_, other) in enumerate(unique):
            alt = signed(other, p)
            if any({((x+dx) % p, (y+dy) % p): d for (x, y), d in alt.items()} == changes
                   for dx, dy in coordinates(p)):
                orbit = i
                break
        if orbit is None:
            orbit = len(unique)
            unique.append((spec, moved))
        actions.append((spec, orbit))
    for _, altered in unique:
        incidence = Counter()
        for (x, y), z in altered.items():
            old = (x+y) % p
            assert old != z
            for axis, value in enumerate((x, y)):
                incidence[axis, value, old] -= 1
                incidence[axis, value, z] += 1
        assert not any(incidence.values())
    return tuple(unique), actions


def group_values(models, places):
    exact = {at: defaultdict(int) for at in places}
    active = []
    for orientation, (trade, thresholds) in enumerate(models):
        local = [i for i, mask in enumerate(thresholds) if mask]
        if not local:
            continue
        shift = len(active)
        _, parts = label_masks(trade, local, places)
        for at, row in parts.items():
            for z, bits in row.items():
                exact[at][z] |= bits << shift
        active.extend((orientation, i) for i in local)
    return active, exact


def nominate(packet, fitted, base_pairs, shapes, hist):
    cubics = fitted.get('fit_cubics', ())
    if len(cubics) != 1:
        return {'status': 'cubic empty' if not cubics and not fitted.get('capped') else 'unverified fit'}
    cells = tuple(map(tuple, packet['cells']))
    allowed = eligibility(cells)
    labels = tuple(packet['labels'])
    stores = []
    commitments = []
    for _, edits in shapes:
        model = TradeCatalogue(packet['axes'], edits, hist)
        masks, digest = model.fit(cells, labels)
        matching = restrict(model, masks, FIT)
        commitments.append({'repair_sha256': digest, **proof(matching)})
        stores.append((model, matching))
    assert commitments[0]['repair_sha256'] == fitted['fit_trade_repairs']
    active, values = group_values(stores, allowed)
    if not active:
        return {'status': 'trades empty', 'fitted': commitments}
    form = cubics[0][0]
    grid = tuple(literal(form, x, y) for x, y in coordinates())
    universe = (1 << len(active))-1
    pairs = edges_by_name(grid, values, universe, allowed)
    selected, residual = greedy(pairs, universe)
    base_selected = base_pairs.get('policies', {}).get('greedy', {}).get('pairs', ())
    plans = {'expanded': [at for a, b, _ in selected for at in (a, b)],
             'one_shape': [x*P+y for a, b, c, d, _ in base_selected for x, y in ((a, b),(c, d))],
             'row_major': allowed[:12]}
    return {'status': 'both', 'fitted': commitments, 'active': active, 'plans': plans, 'eligible_pairs': len(pairs),
            'expanded_pairs': [list(pair) for pair in selected],
            'remaining': [active[i] for i in iter_bits(residual)]}


def plan():
    shapes = primary_types(read_edits(), P)
    hist = ChartHistogram(P)
    pair_digest = read_json(BULK / 'pair_commitment.json')['sha256']
    pair_plans = read_json(BULK / 'pair_seal.json', pair_digest)
    output = {'orientations': [spec for spec, _ in shapes], 'pair_sha256': pair_digest, 'cohorts': {}}
    for name, path in (('main', BULK), ('fresh', ROOT_BULK)):
        _, public, fitted, seal = fit_source(path, name == 'fresh')
        assert seal == pair_plans[name]['fit_seal_sha256']
        results = {}
        for packet in public['packets']:
            ticket = packet['id']
            start = process_time()
            try:
                with cpu_cap(CPU_CAP):
                    results[ticket] = nominate(packet, fitted[ticket], pair_plans[name]['plans'][ticket], shapes, hist)
            except CpuCap:
                results[ticket] = {'status': 'capped'}
            results[ticket]['cpu_seconds'] = round(process_time()-start, 6)
            print(f'{name} {ticket} {results[ticket]["status"]}', flush=True)
        output['cohorts'][name] = {'initial_fit_sha256': seal, 'packets': results}
    digest = write_json(BULK / 'images_sealed.json', output)
    write_json(BULK / 'images_commitment.json', {'sha256': digest})


def verify(packet, published, result, shapes):
    if result['status'] in {'capped', 'unverified fit'}:
        return {'audited': False}
    if result['status'] == 'cubic empty':
        assert not published['fit_cubics']
        return {'audited': True}
    eligible = eligibility(tuple(map(tuple, packet['cells'])))
    needed = {flat(cell) for cell in FIT}
    selected = defaultdict(list)
    for form, chart in ordered_worlds(published['fit_cubics']):
        for mode, points in result.get('plans', {}).items():
            assert len(points) <= 12 and len(set(points)) == len(points) and set(points) <= set(eligible)
            values = tuple(rename(charts(P)[chart], literal(form, *divmod(at, P))) for at in points)
            selected[mode].append((values, chart))
    labels = tuple(packet['labels'])
    shares = {mode: {'pairs': 0, 'example': None} for mode in selected}
    patches_by_shape = {}
    active = []
    for k, (_, edits) in enumerate(shapes):
        cells = tuple(map(tuple, packet['cells']))
        parent, patches, matched, digest = lit_fit_trades(packet['axes'], cells, labels, edits, P)
        qualified = [mask if needed.intersection(patch) else 0 for mask, patch in zip(matched, patches)]
        assert {'repair_sha256': digest, **proof(qualified)} == result['fitted'][k]
        for i, mask in enumerate(qualified):
            if not mask:
                continue
            active.append([k, i])
            patch = patches[i]
            patches_by_shape[k, i] = patch
            for mode, points in result['plans'].items():
                unnormalized = tuple(patch.get(at, parent[at]) for at in points)
                for j in iter_bits(mask):
                    word = tuple(rename(charts(P)[j], z) for z in unnormalized)
                    for raw, cubic_chart in selected[mode]:
                        if word == raw:
                            shares[mode]['pairs'] += 1
                            if shares[mode]['example'] is None:
                                shares[mode]['example'] = {'orientation': k, 'shift': divmod(i, P),
                                                           'trade_chart': j, 'cubic_chart': cubic_chart, 'raw': word}
    if not active:
        assert result['status'] == 'trades empty'
        return {'audited': True}
    assert active == result['active']
    form, = {tuple(value[0]) for value in published['fit_cubics']}
    residual = list(map(tuple, active))
    for a, b, gain in result['expanded_pairs']:
        assert literal(form, *divmod(a, P)) == literal(form, *divmod(b, P))
        left = [i for i in residual if patches_by_shape[i].get(a, parent[a]) == patches_by_shape[i].get(b, parent[b])]
        assert len(residual)-len(left) == gain
        residual = left
    assert residual == list(map(tuple, result['remaining']))
    assert residual or shares['expanded']['pairs'] == 0
    return {'audited': True, 'same_words': shares}


def audit():
    truthless = read_json(BULK / 'images_commitment.json')['sha256']
    sealed = read_json(BULK / 'images_sealed.json', truthless)
    assert read_json(RESULTS / 'images_tiny.json')['p'] == SMALL
    shapes, variants = independent_types(read_edits(), P)
    assert [list(spec) for spec, _ in shapes] == sealed['orientations']
    outcomes = {}
    for name, path in (('main', BULK), ('fresh', ROOT_BULK)):
        commitment, public, fits, digest = fit_source(path, name == 'fresh')
        plans = sealed['cohorts'][name]['packets']
        assert digest == sealed['cohorts'][name]['initial_fit_sha256']
        audited = {}
        for packet in public['packets']:
            ticket = packet['id']
            start = process_time()
            try:
                with cpu_cap(CPU_CAP):
                    audited[ticket] = verify(packet, fits[ticket], plans[ticket], shapes)
            except CpuCap:
                audited[ticket] = {'audited': False, 'capped': 'audit'}
            audited[ticket]['cpu_seconds'] = round(process_time()-start, 6)
            print(f'{name} {ticket} audited {audited[ticket]["audited"]}', flush=True)
        answers = read_json(path / 'answers.json', commitment['answers_sha256'])
        stats = Counter()
        packets = {}
        for ticket, outcome in audited.items():
            result = plans[ticket]
            law = answers[ticket]['law']
            packets[ticket] = {'law': law, **result, 'audit': outcome}
            if not outcome['audited']:
                stats['unverified'] += 1
                continue
            if law != 'trade':
                stats['legal_coexist'] += result['status'] == 'both'
                continue
            stats['trade_audited'] += 1
            if result['status'] == 'cubic empty':
                stats['fit_rejects'] += 1
                for method in ('expanded', 'one_shape', 'row_major'):
                    stats[method+'_certificates'] += 1
                continue
            assert result['status'] == 'both'
            stats['both_trade'] += 1
            dx, dy = answers[ticket]['shift']
            assert [0, dx*P+dy] in result['active']
            stats['pair_complete'] += not result['remaining']
            for method, measured in outcome['same_words'].items():
                stats[method+'_certificates'] += not measured['pairs']
        outcomes[name] = {'summary': dict(stats), 'packets': packets}
    write_json(RESULTS / 'images.json', {'seal_sha256': truthless, 'orbit_classification': variants,
                                       'shapes': sealed['orientations'], 'cohorts': outcomes})
    print({name: row['summary'] for name, row in outcomes.items()})


def tiny():
    edits, _, cubics = build_case()
    shapes = primary_types(edits, SMALL)
    independent, variants = independent_types(edits, SMALL)
    assert shapes == independent
    hist = ChartHistogram(SMALL)
    models = [(TradeCatalogue(AXES, moved, hist), [hist.full]*(SMALL*SMALL)) for _, moved in shapes]
    cells = eligibility(SMALL_FIT, SMALL, SMALL_FIT, SMALL_HOLDOUT)
    active, values = group_values(models, cells)
    universe = (1 << len(active))-1
    exact = [lit(orientation, shift, shapes) for orientation, shift in active]
    counts = 0
    for cubic in cubics:
        observed = edges_by_name(cubic, values, universe, cells)
        reference = [(a, b, sum(1 << i for i, row in enumerate(exact) if row[a] != row[b]))
                     for a, b in combinations(cells, 2) if cubic[a] == cubic[b]]
        assert observed == reference
        counts += len(reference)
    test = {'p': SMALL, 'orientations': variants, 'distinct_trade_tables': len(set(exact)), 'tested_pairs': counts}
    assert len(set(exact)) == len(exact)
    write_json(RESULTS / 'images_tiny.json', test)
    print(test)


def lit(orientation, shift, shapes):
    dx, dy = divmod(shift, SMALL)
    bank = shapes[orientation][1]
    output = []
    for x, y in coordinates(SMALL):
        shifted = ((x-dx) % SMALL, (y-dy) % SMALL)
        output.append((bank.get(shifted, sum(shifted))+dx+dy) % SMALL)
    return tuple(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('plan', 'audit', 'tiny'))
    args = parser.parse_args()
    {'plan': plan, 'audit': audit, 'tiny': tiny}[args.stage]()
