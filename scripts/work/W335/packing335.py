"""Sparse same-chart lower bounds and directly checked full query witnesses."""

from collections import defaultdict
from functools import lru_cache
from time import process_time

from w335 import (BULK, CPU_CAP, FIT, P, RESULTS, charts, coordinates, eligibility, flat,
                  iter_bits, popcount, read_edits, read_json, write_json)
from audit335 import lit_fit_trades
from common import CpuCap, cpu_cap
from cover335 import ordered_exists, ordered_worlds
from follow335 import ROOT_BULK, restrict
from pairs335 import fit_source
from probe335 import ChartHistogram, TradeCatalogue
from w317_replay import literal, rename


def maximal_patterns(covers):
    unique = {}
    for loc, affected in covers:
        if affected:
            unique.setdefault(affected, loc)
    big = sorted(unique, key=lambda mask: (-popcount(mask), unique[mask]))
    chosen = []
    for candidate in big:
        if not any(candidate & mask == candidate for _, mask in chosen):
            chosen.append((unique[candidate], candidate))
    return chosen


def packed_optimum(covers, full):
    options = defaultdict(list)
    intersects = defaultdict(int)
    for cell, affected in covers:
        for i in iter_bits(affected):
            options[i].append((cell, affected))
            intersects[i] |= affected
    option_order = sorted(iter_bits(full), key=lambda i: (len(options[i]), i))

    def packing(missing):
        keep = []
        for i in option_order:
            if missing & (1 << i):
                keep.append(i)
                missing &= ~(intersects[i] | 1 << i)
        return keep

    @lru_cache(maxsize=24000)
    def visit(missing, budget):
        if not missing:
            return ()
        if len(packing(missing)) > budget:
            return None
        pivot = min(iter_bits(missing), key=lambda i: (len(options[i]), i))
        seen = set()
        for loc, mask in options[pivot]:
            left = missing & ~mask
            if left in seen:
                continue
            seen.add(left)
            remainder = visit(left, budget-1)
            if remainder is not None:
                return (loc, *remainder)
        return None

    initial = packing(full)
    for size in range(len(initial), 13):
        route = visit(full, size)
        if route is not None:
            return size, route, initial
    return None, (), initial


def extends_to_full(locations, c, t, parent, patches):
    cubic_words = {tuple(rename(charts(P)[chart], literal(form, *divmod(at, P))) for at in locations)
                   for form, chart in c}
    for i, mask in t:
        values = tuple(patches[i].get(at, parent[at]) for at in locations)
        if any(tuple(rename(charts(P)[chart], z) for z in values) in cubic_words for chart in iter_bits(mask)):
            return False
    return True


def check(ticket, original, pair_plan, edits, histogram):
    if len(original.get('fit_cubics', ())) != 1:
        return {'status': 'not the singleton affine form'}
    coords = tuple(map(tuple, ticket['cells']))
    raw = tuple(ticket['labels'])
    trade = TradeCatalogue(ticket['axes'], edits, histogram)
    chart_worlds = ordered_worlds(original['fit_cubics'])
    form = chart_worlds[0][0]
    if any(literal(form, x, y) != trade.parents[x*P+y] for x, y in coordinates()):
        return {'status': 'not the singleton affine form'}
    allowed = eligibility(coords)
    masks, digest = trade.fit(coords, raw)
    assert digest == original['fit_trade_repairs']
    contact = restrict(trade, masks, FIT)
    both_charts = sum(1 << chart for _, chart in chart_worlds)
    shared = [i for i, mask in enumerate(contact) if mask & both_charts]
    if not any(contact):
        return {'status': 'contact trades empty'}
    by_shift = {i: 1 << index for index, i in enumerate(shared)}
    all_shared = (1 << len(shared))-1
    primary = tuple((at, sum(by_shift.get(i, 0) for i in trade.values_at(at)[1])) for at in allowed)
    minimal = maximal_patterns(primary)
    optimum, route, packing = packed_optimum(minimal, all_shared)
    parent, patches, matched, replay_hash = lit_fit_trades(ticket['axes'], coords, raw, edits, P)
    assert replay_hash == digest
    require = {flat(at) for at in FIT}
    active = [(i, mask) for i, mask in enumerate(matched) if mask and require.intersection(patches[i])]
    assert active == [(i, mask) for i, mask in enumerate(contact) if mask]
    shadow = tuple((at, sum(by_shift[i] for i in shared if at in patches[i])) for at in allowed)
    assert shadow == primary
    allowed_set = set(allowed)
    assert all(not (set(patches[shared[i]]) & set(patches[shared[j]]) & allowed_set)
               for idx, i in enumerate(packing) for j in packing[:idx])
    if optimum is None or optimum != len(packing):
        assert not ordered_exists(maximal_patterns(shadow), all_shared, 12 if optimum is None else optimum-1)
    if optimum is not None:
        assert len(set(route)) == len(route) == optimum
        assert all(any(at in patches[i] for at in route) for i in shared)
    replay_upper = None
    if pair_plan.get('status') == 'both':
        pairs = pair_plan['policies']['greedy']['pairs']
        pair_scope = [flat(at) for x, y, u, v, _ in pairs for at in ((x, y), (u, v))]
        if extends_to_full(pair_scope, chart_worlds, active, parent, patches):
            replay_upper = len(pair_scope)
    is_exact = optimum is not None and extends_to_full(route, chart_worlds, active, parent, patches)
    lower = 13 if optimum is None else max(1, optimum)
    return {'status': 'coexisting', 'same_chart_displacements': len(shared), 'geometry_lower_bound': lower,
            'geometry_queries': [divmod(at, P) for at in route], 'geometry_packing_witness': [shared[i] for i in packing],
            'feasible_pair_upper_bound': replay_upper, 'full_exact_from_geometry': is_exact,
            'cubic_charts': len(chart_worlds), 'trade_worlds': sum(popcount(mask) for _, mask in active),
            'exact_optimum': optimum if is_exact else None}


def main():
    start_all = process_time()
    hist, edits = ChartHistogram(P), read_edits()
    plan_hash = read_json(BULK / 'pair_commitment.json')['sha256']
    pairs = read_json(BULK / 'pair_seal.json', plan_hash)
    all_records = {}
    for name, folder in (('main', BULK), ('fresh', ROOT_BULK)):
        _, public, fits, digest = fit_source(folder, name == 'fresh')
        assert pairs[name]['fit_seal_sha256'] == digest
        records = {}
        for packet in public['packets']:
            ticket = packet['id']
            start = process_time()
            remaining = 600-(start-start_all)
            if remaining <= 0:
                records[ticket] = {'status': 'route capped'}
                continue
            try:
                with cpu_cap(min(CPU_CAP, remaining)):
                    records[ticket] = check(packet, fits[ticket], pairs[name]['plans'][ticket], edits, hist)
            except CpuCap:
                records[ticket] = {'status': 'capped'}
            records[ticket]['cpu_seconds'] = round(process_time()-start, 6)
            print(f'{name} {ticket} {records[ticket]["status"]}', flush=True)
        all_records[name] = {'fit_seal_sha256': digest, 'packets': records}
    write_json(RESULTS / 'packing.json', {'pair_seal_sha256': plan_hash, 'cohorts': all_records})


if __name__ == '__main__':
    main()
