"""Chart-invariant probe-pair certificates and exact sparse-support limits."""

import argparse
from bisect import bisect_right
from collections import defaultdict
from itertools import combinations
from time import process_time

from w335 import (ARMS, BULK, CPU_CAP, DIRECTIONS, FIT, P, RESERVE, RESULTS, charts, coordinates,
                  eligibility, flat, iter_bits, popcount, read_edits, read_json, write_json)
from audit335 import lit_fit_trades, truth_value
from common import CpuCap, cpu_cap
from follow335 import ROOT_BULK, restrict
from probe335 import ChartHistogram, TradeCatalogue
from tiny335 import AXES, FIT as TINY_FIT, HOLDOUT as TINY_HOLDOUT, P as SMALL, build_case, direct_fit, name
from w317_replay import literal, rename


def label_masks(trade, active, candidates):
    n = len(active)
    all_shifts = (1 << n)-1
    place = {shift: 1 << k for k, shift in enumerate(active)}
    values = {}
    for cell in candidates:
        default, changes = trade.values_at(cell)
        changed = 0
        here = defaultdict(int)
        for shift, z in changes.items():
            if shift in place:
                here[z] |= place[shift]
                changed |= place[shift]
        if changed != all_shifts:
            here[default] = all_shifts ^ changed
        values[cell] = dict(here)
    return all_shifts, values


def edges_by_name(cubic, values, active, places):
    locations = defaultdict(list)
    for cell in places:
        locations[cubic[cell]].append(cell)
    edges = []
    for left in places:
        compatible = locations[cubic[left]]
        start = bisect_right(compatible, left)
        first = values[left]
        for right in compatible[start:]:
            second = values[right]
            matching = 0
            for label, mask in first.items():
                matching |= mask & second.get(label, 0)
            edges.append((left, right, active ^ matching))
    return edges


def greedy(edges, active):
    still = active
    used = set()
    plan = []
    for _ in range(6):
        if not still:
            break
        best = 0
        target = popcount(still)
        winner = None
        for left, right, hit in edges:
            if left in used or right in used:
                continue
            gain = popcount(still & hit)
            if gain > best:
                winner = left, right, hit
                best = gain
            if best == target:
                break
        if winner is None:
            break
        a, b, coverage = winner
        still &= ~coverage
        plan.append((a, b, best))
        used.update((a, b))
    return plan, still


def static(edges, active):
    used = set()
    plan = []
    still = active
    for a, b, hit in edges:
        if a in used or b in used:
            continue
        plan.append((a, b, popcount(still & hit)))
        still &= ~hit
        used.update((a, b))
        if len(plan) == 6 or not still:
            break
    return plan, still


def fit_source(path, follow):
    committed = read_json(path / 'commitment.json')
    public = read_json(path / 'input.json', committed['input_sha256'])
    digest = read_json(path / 'sealed_commitment.json')['sha256']
    seal = read_json(path / 'sealed.json', digest)
    assert seal['input_sha256'] == committed['input_sha256']
    return committed, public, seal['records' if follow else 'packets'], digest


def build_plan(packet, sealed, edits, histogram):
    if sealed.get('capped'):
        return {'capped': 'primary fit'}
    forms = [tuple(row[0]) for row in sealed['fit_cubics']]
    if not forms:
        return {'status': 'cubic empty'}
    if len(forms) > 1:
        return {'capped': 'multiple cubic tables'}
    trade = TradeCatalogue(packet['axes'], edits, histogram)
    cells = tuple(map(tuple, packet['cells']))
    masks, digest = trade.fit(cells, tuple(packet['labels']))
    assert digest == sealed['fit_trade_repairs']
    active = [i for i, mask in enumerate(restrict(trade, masks, FIT)) if mask]
    if not active:
        return {'status': 'contact trades empty'}
    cubic = bytes(literal(forms[0], x, y) for x, y in coordinates())
    locations = eligibility(cells)
    universe, values = label_masks(trade, active, locations)
    edges = edges_by_name(cubic, values, universe, locations)
    result = {'status': 'both', 'active': active, 'eligible_pairs': len(edges), 'policies': {}}
    for policy in (greedy, static):
        plan, residual = policy(edges, universe)
        record = {
            'pairs': [[*divmod(a, P), *divmod(b, P), gain] for a, b, gain in plan],
            'remaining': [active[i] for i in iter_bits(residual)],
        }
        result['policies'][policy.__name__] = record
    return result


def plan_all():
    hist, edits = ChartHistogram(P), read_edits()
    output = {}
    for name, path in (('main', BULK), ('fresh', ROOT_BULK)):
        _, public, records, digest = fit_source(path, name == 'fresh')
        tasks = {}
        for packet in public['packets']:
            i = packet['id']
            start = process_time()
            try:
                with cpu_cap(CPU_CAP):
                    tasks[i] = build_plan(packet, records[i], edits, hist)
            except CpuCap:
                tasks[i] = {'capped': 'pair selection'}
            tasks[i]['cpu_seconds'] = round(process_time()-start, 6)
            print(f'{name} {i} {tasks[i].get("status", tasks[i].get("capped"))}', flush=True)
        output[name] = {'fit_seal_sha256': digest, 'plans': tasks}
    seal = write_json(BULK / 'pair_seal.json', output)
    write_json(BULK / 'pair_commitment.json', {'sha256': seal})
    print(f'Pair certificates sealed at {seal}')


def independently_replay(packet, sealed, plan, edits):
    if plan.get('capped'):
        return False
    if plan['status'] == 'cubic empty':
        assert not sealed['fit_cubics']
        return True
    cells = tuple(map(tuple, packet['cells']))
    parent, patches, masks, digest = lit_fit_trades(packet['axes'], cells, tuple(packet['labels']), edits, P)
    assert digest == sealed['fit_trade_repairs']
    sample = {flat(at) for at in FIT}
    in_scope = {i for i, (patch, mask) in enumerate(zip(patches, masks)) if mask and sample.intersection(patch)}
    if plan['status'] == 'contact trades empty':
        assert not in_scope
        return True
    assert sorted(in_scope) == plan['active']
    usable = set(eligibility(cells))
    form, = (tuple(row[0]) for row in sealed['fit_cubics'])
    groups = defaultdict(list)
    for a in sorted(usable):
        groups[literal(form, *divmod(a, P))].append(a)
    assert plan['eligible_pairs'] == sum(len(group)*(len(group)-1)//2 for group in groups.values())
    for mode, policy in plan['policies'].items():
        remaining = set(in_scope)
        used = set()
        for x, y, u, v, gain in policy['pairs']:
            a, b = flat((x, y)), flat((u, v))
            assert a < b and {a, b} <= usable-used
            assert literal(form, x, y) == literal(form, u, v)
            if mode == 'static':
                available = [[i for i in group if i not in used] for group in groups.values()]
                first = min(tuple(group[:2]) for group in available if len(group) > 1)
                assert (a, b) == first
            hits = {i for i in remaining if patches[i].get(a, parent[a]) != patches[i].get(b, parent[b])}
            assert len(hits) == gain
            remaining.difference_update(hits)
            used.update((a, b))
        assert sorted(remaining) == policy['remaining']
    return True


def grade_plans():
    seal = read_json(BULK / 'pair_commitment.json')['sha256']
    plans = read_json(BULK / 'pair_seal.json', seal)
    tiny_report = read_json(RESULTS / 'pair_tiny.json')
    assert tiny_report['transcripts'] == 12
    edits = read_edits()
    outputs = {}
    for name, path in (('main', BULK), ('fresh', ROOT_BULK)):
        committed, public, original, digest = fit_source(path, name == 'fresh')
        assert plans[name]['fit_seal_sha256'] == digest
        replay = {}
        for packet in public['packets']:
            ticket = packet['id']
            start = process_time()
            try:
                with cpu_cap(CPU_CAP):
                    done = independently_replay(packet, original[ticket], plans[name]['plans'][ticket], edits)
            except CpuCap:
                done = False
            replay[ticket] = {'audited': done, 'cpu_seconds': round(process_time()-start, 6)}
        truth = read_json(path / 'answers.json', committed['answers_sha256'])
        counts = defaultdict(int)
        cases = {}
        for ticket, outcome in plans[name]['plans'].items():
            entry = {**outcome, **replay[ticket], 'law': truth[ticket]['law']}
            cases[ticket] = entry
            if not replay[ticket]['audited']:
                counts['unverified'] += 1
                continue
            if truth[ticket]['law'] != 'trade':
                if entry['status'] == 'both':
                    counts['coexist_legal'] += 1
                continue
            counts['audited_trade'] += 1
            if entry['status'] == 'cubic empty':
                counts['initially_rejected_trade'] += 1
                for key in ('greedy', 'static'):
                    counts[key+'_trade_certified'] += 1
                continue
            assert entry['status'] == 'both'
            counts['coexist_trade'] += 1
            actual = truth[ticket]
            chart = actual['swap']
            dx, dy = actual['shift']
            assert dx*P+dy in entry['active']
            for key, policy in entry['policies'].items():
                replies = [(rename(chart, truth_value(actual, edits, x, y)),
                            rename(chart, truth_value(actual, edits, u, v)))
                           for x, y, u, v, _ in policy['pairs']]
                policy['planted_raw_replies'] = replies
                witnesses = any(a != b for a, b in replies)
                assert witnesses == (dx*P+dy not in policy['remaining'])
                if not policy['remaining']:
                    counts[key+'_trade_certified'] += 1
                if witnesses:
                    counts[key+'_plant_detected'] += 1
        outputs[name] = {'summary': dict(counts), 'packets': cases}
    write_json(RESULTS / 'pair_certificates.json', {'cohorts': outputs, 'seal_sha256': seal})
    print({name: row['summary'] for name, row in outputs.items()})


def coverage(limit, axes, edits):
    p = P
    (a, b), (c, d), _ = axes
    internal = {((a*x+b) % p, (c*y+d) % p) for x, y in limit}
    inverse = {((u-r) % p, (v-s) % p) for u, v in internal for r, s in edits}
    forward = {(dx, dy) for dx, dy in coordinates()
               if any(((u+dx) % p, (v+dy) % p) in internal for u, v in edits)}
    assert inverse == forward
    return forward


def sparse_bound():
    edits = read_edits()
    committed, public, records, seal = fit_source(BULK, False)
    answers = read_json(BULK / 'answers.json', committed['answers_sha256'])
    all_shifts = set(coordinates())
    results = {}
    witness = None
    for packet in public['packets']:
        name = packet['id']
        answer = answers[name]
        if answer['law'] != 'trade':
            continue
        start = process_time()
        ax = packet['axes']
        fit_cover = coverage(FIT, ax, edits)
        reserve_cover = coverage(FIT+RESERVE, ax, edits)
        initial = len(all_shifts-fit_cover)
        obs = {'fit_invisible': initial, 'fit_and_reserve_invisible': len(all_shifts-reserve_cover),
               'known_chart_any_policy_upper_numerator': min(initial,12*len(edits)),
               'minimum_probes_necessary_to_cover_fit_invisible': (initial+len(edits)-1)//len(edits)}
        for arm in ARMS:
            fixed = tuple(divmod(x['probe'], P) for x in records[name][arm]['dialogue'])
            assert len(fixed) == 12
            probed = coverage(FIT+fixed, ax, edits)
            all_observed = coverage(FIT+fixed+RESERVE, ax, edits)
            invisible = all_shifts-all_observed
            obs[arm] = {'additional_shifts_seen': len(probed-fit_cover),
                        'still_invisible': len(all_shifts-probed), 'also_invisible_in_reserve': len(invisible)}
            assert len(invisible) >= P*P-(len(FIT)+len(fixed)+len(RESERVE))*len(edits)
            if witness is None:
                shift = min(invisible)
                (a, b), (c, d), (e, f) = ax
                parent = tuple(tuple((e*(a*x+b+c*y+d)+f) % P for y in range(P)) for x in range(P))
                alternative = {**answer, 'shift': shift}
                moved = tuple(tuple(truth_value(alternative, edits, x, y) for y in range(P)) for x in range(P))
                assert all(len(set(line)) == P for table in (parent, moved) for axis in (table, zip(*table)) for line in axis)
                assert sum(a != b for xs, ys in zip(parent, moved) for a, b in zip(xs, ys)) == len(edits)
                chart = answer['swap']
                scope = tuple(dict.fromkeys(FIT+fixed+RESERVE))
                raw = [rename(chart, parent[x][y]) for x, y in scope]
                assert raw == [rename(chart, moved[x][y]) for x, y in scope]
                witness = {'packet_axes_source': name, 'arm_mask': arm, 'shift': shift, 'axes': ax,
                           'swap': chart, 'site': answer['site'], 'reporting_shift': answer['reporting_shift'],
                           'true_cells_probes_reserve': scope, 'common_raw': raw}
        obs['cpu_seconds'] = round(process_time()-start, 6)
        results[name] = obs
    report = {'fit_and_probes_uniform_survivor_lower_bound': P*P-24*len(edits),
              'fit_probes_reserve_uniform_survivor_lower_bound': P*P-33*len(edits),
              'minimum_probe_lower_bound_using_only_support_size': (P*P-12*len(edits)+len(edits)-1)//len(edits),
              'witness': witness, 'records': results, 'main_seal_sha256': seal}
    write_json(RESULTS / 'sparse_bound.json', report)
    print({k: v for k, v in report.items() if k != 'records'})


def tiny():
    start = process_time()
    edits, grids, cubics = build_case()
    trade = TradeCatalogue(AXES, edits, ChartHistogram(SMALL))
    pair_checks = step_checks = 0
    for i in range(12):
        truth = cubics[i//2 % len(cubics)] if i % 2 == 0 else grids[i]
        chart = i % len(charts(SMALL))
        raw = tuple(name(truth[flat(cell, SMALL)], chart) for cell in TINY_FIT)
        cells = list(TINY_FIT)
        site, direction = i % len(TINY_FIT), i % len(DIRECTIONS)
        x, y = cells[site]
        dx, dy = DIRECTIONS[direction]
        cells[site] = ((x+dx) % SMALL, (y+dy) % SMALL)
        fitted = direct_fit(raw, tuple(cells), grids)
        primary, _ = trade.fit(tuple(cells), raw)
        assert fitted == primary
        locations = eligibility(cells, SMALL, TINY_FIT, TINY_HOLDOUT)
        visible = restrict(trade, fitted, TINY_FIT)
        for cube in cubics:
            for mask_list in (fitted, visible):
                active = [index for index, mask in enumerate(mask_list) if mask]
                universe, values = label_masks(trade, active, locations)
                edges = edges_by_name(cube, values, universe, locations)
                literal_pairs = {(a, b): {j for j in active if grids[j][a] != grids[j][b]}
                                 for a, b in combinations(locations, 2) if cube[a] == cube[b]}
                assert [(a, b) for a, b, _ in edges] == list(literal_pairs)
                for a, b, flags in edges:
                    assert {active[k] for k in iter_bits(flags)} == literal_pairs[a, b]
                    pair_checks += 1
                for policy in (greedy, static):
                    remaining = set(active)
                    available = dict(literal_pairs)
                    plan, end = policy(edges, universe)
                    for a, b, gain in plan:
                        if policy is greedy:
                            picked = min(available, key=lambda pair: (-len(remaining & available[pair]), pair))
                        else:
                            picked = min(available)
                        assert picked == (a, b) and gain == len(remaining & available[picked])
                        remaining -= available[picked]
                        available = {pair: mask for pair, mask in available.items() if a not in pair and b not in pair}
                        step_checks += 1
                    assert remaining == {active[k] for k in iter_bits(end)}
    report = {'transcripts': 12, 'eligible_pairs_audited': pair_checks, 'greedy_static_steps_audited': step_checks,
              'cpu_seconds': round(process_time()-start, 6)}
    write_json(RESULTS / 'pair_tiny.json', report)
    print(report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('plan', 'grade', 'bound', 'tiny'))
    args = parser.parse_args()
    {'plan': plan_all, 'grade': grade_plans, 'bound': sparse_bound, 'tiny': tiny}[args.stage]()
