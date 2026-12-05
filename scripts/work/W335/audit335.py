"""Independent exact fit, forward trade replay, and post-seal evaluation."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import json
from time import process_time

from w335 import (ARMS, BULK, CPU_CAP, DEPTH, DIRECTIONS, FIT, P, RESERVE, RESULTS, charts, coordinates,
                  eligibility, flat, iter_bits, pin, proof, read_edits, read_json, repair_digest, write_json)
from common import CpuCap, cpu_cap
from w317_replay import independent_census, literal, rename


def chart_masks(p):
    groups = [[0]*p for _ in range(p)]
    for i, swap in enumerate(charts(p)):
        for z in range(p):
            groups[z][rename(swap, z)] |= 1 << i
    return groups


def explicit_projections(raw, p):
    chart_ids = defaultdict(int)
    for i, swap in enumerate(charts(p)):
        chart_ids[tuple(rename(swap, z) for z in raw)] |= 1 << i
    return chart_ids


def forward_grids(axes, edits, p):
    (a, b), (c, d), (e, f) = axes
    inv_a, inv_c = pow(a, -1, p), pow(c, -1, p)
    parent = tuple((e*((a*x+b) % p+(c*y+d) % p)+f) % p for x, y in coordinates(p))
    translated = []
    for h, k in coordinates(p):
        replacements = {}
        for (u, v), z in edits.items():
            x, y = inv_a*(u+h-b) % p, inv_c*(v+k-d) % p
            replacements[x*p+y] = (e*(z+h+k)+f) % p
        translated.append(replacements)
    return parent, translated


def lit_fit_trades(axes, cells, labels, edits, p):
    parent, replacements = forward_grids(axes, edits, p)
    coords = tuple(flat(cell, p) for cell in cells)
    alternatives = tuple((i, ((x+dx) % p)*p+(y+dy) % p) for i, (x, y) in enumerate(cells)
                         for dx, dy in DIRECTIONS)
    chart_words = explicit_projections(labels, p)
    patterns = []
    unions = []
    for patch in replacements:
        base = tuple(patch.get(i, parent[i]) for i in coords)
        candidates = [chart_words.get(base, 0)]
        for i, j in alternatives:
            value = patch.get(j, parent[j])
            variant = base[:i]+(value,)+base[i+1:]
            candidates.append(chart_words.get(variant, 0))
        masks = tuple(candidates)
        patterns.append(masks)
        combined = 0
        for mask in set(masks):
            combined |= mask
        unions.append(combined)
    return parent, replacements, unions, repair_digest(patterns, p)


@lru_cache(maxsize=256)
def reserve_values(form):
    return tuple(literal(form, x, y) for x, y in RESERVE)


def direct_domains(forms, masks):
    worlds = [(reserve_values(form), charts(P)[i])
              for form, mask in zip(forms, masks) for i in iter_bits(mask)]
    return [sorted({rename(swap, values[j]) for values, swap in worlds}) for j in range(len(RESERVE))]


def cubic_state(forms, masks, trades):
    return {'cubics': proof(masks), 'trades': proof(trades), 'domains': direct_domains(forms, masks)}


def lit_partition(forms, masks, x, y):
    branches = defaultdict(list)
    for i, (form, mask) in enumerate(zip(forms, masks)):
        z = literal(form, x, y)
        for j in iter_bits(mask):
            branches[rename(charts(P)[j], z)].append((i, j))
    return branches


def lit_trade_partition(masks, point, parent, replacements):
    groups = Counter((mask, patch.get(point, parent[point])) for mask, patch in zip(masks, replacements) if mask)
    counts = [0]*P
    for (mask, z), weight in groups.items():
        for chart in iter_bits(mask):
            counts[rename(charts(P)[chart], z)] += weight
    return counts


def lit_scores(forms, branches, trade_partition):
    worst_overlap = worst_forecast = 0
    for label, survivors in branches.items():
        worst_overlap = max(worst_overlap, min(len(survivors), trade_partition[label]))
        by_form = [0]*len(forms)
        for i, chart in survivors:
            by_form[i] |= 1 << chart
        domains = direct_domains(forms, by_form)
        worst_forecast = max(worst_forecast, sum(max(0, len(domain)-1) for domain in domains))
    return [worst_overlap, worst_forecast]


def audit(packet, sealed, edits, matches):
    cells = tuple(map(tuple, packet['cells']))
    raw = tuple(packet['labels'])
    start = process_time()
    if sealed.get('capped'):
        return {'capped': 'primary fit'}
    with cpu_cap(CPU_CAP):
        fitted = independent_census(cells, raw, RESERVE)
        assert json.loads(json.dumps(fitted['tables'])) == sealed['fit_cubics']
        forms = tuple(form for form, _ in fitted['tables'])
        cube_masks = tuple(sum(1 << i for i in {j for _, group in repairs for j in group})
                           for _, repairs in fitted['tables'])
        parent, replacements, trade_masks, digest = lit_fit_trades(packet['axes'], cells, raw, edits, P)
        assert digest == sealed['fit_trade_repairs']
        assert fitted['forecasts'] == sealed['initial']['domains']
        assert cubic_state(forms, cube_masks, trade_masks) == sealed['initial']
    fit_time = process_time()-start
    timings = {'fit_cpu_seconds': round(fit_time, 6), 'fit_cubic_repair_worlds': fitted['replayed_worlds']}
    for arm in ARMS:
        start = process_time()
        if sealed[arm].get('capped'):
            timings[arm] = {'capped': 'primary arm'}
            continue
        try:
            with cpu_cap(max(0.000001, CPU_CAP-fit_time)):
                current_cubic, current_trades = cube_masks, trade_masks
                remaining = eligibility(cells)
                dialogue = sealed[arm]['dialogue']
                assert len(dialogue) == DEPTH
                for step in dialogue:
                    point, reply = step['probe'], step['answer']
                    if arm == 'static':
                        assert point == remaining[0]
                    remaining.remove(point)
                    x, y = divmod(point, P)
                    branches = lit_partition(forms, current_cubic, x, y)
                    trade_partition = lit_trade_partition(current_trades, point, parent, replacements)
                    assert step['score'] == lit_scores(forms, branches, trade_partition)
                    direct_split = [len(branches.get(label, ())) for label in range(P)], trade_partition
                    assert step['partitions'] == list(direct_split)
                    survivor_masks = [0]*len(forms)
                    for i, chart in branches.get(reply, ()):
                        survivor_masks[i] |= 1 << chart
                    current_cubic = tuple(survivor_masks)
                    current_trades = [mask & matches[patch.get(point, parent[point])][reply]
                                      for mask, patch in zip(current_trades, replacements)]
                    assert cubic_state(forms, current_cubic, current_trades) == step['state']
                assert sealed[arm]['charts'] == [list(iter_bits(mask)) for mask in current_cubic]
                assert sealed[arm]['rejected'] == (not any(current_cubic))
        except CpuCap:
            timings[arm] = {'capped': 'independent arm'}
            continue
        timings[arm] = {'cpu_seconds': round(process_time()-start, 6), 'steps': len(dialogue)}
    return timings


def audit_all():
    commitment = read_json(BULK / 'commitment.json')
    sealed_hash = read_json(BULK / 'sealed_commitment.json')['sha256']
    sealed = read_json(BULK / 'sealed.json', sealed_hash)
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    assert sealed['input_sha256'] == commitment['input_sha256']
    edits, matches = read_edits(), chart_masks(P)
    outputs = {}
    for packet in public['packets']:
        name = packet['id']
        start = process_time()
        try:
            outputs[name] = audit(packet, sealed['packets'][name], edits, matches)
        except CpuCap:
            outputs[name] = {'capped': 'independent fit', 'cpu_seconds': round(process_time()-start, 6)}
        print(f'{name} replayed in {process_time()-start:.3f}s', flush=True)
    digest = write_json(BULK / 'audit.json', {'sealed_sha256': sealed_hash, 'packets': outputs})
    write_json(BULK / 'audit_commitment.json', {'sha256': digest})
    print(f'Independent replay sealed at {digest}')


def truth_value(answer, edits, x, y):
    (a, b), (c, d), (e, f) = answer['axes']
    u, v = (a*x+b) % P, (c*y+d) % P
    law = answer['law']
    if law == 'sum_cube':
        value = (u+v)**3
    elif law == 'cube_sum':
        value = u**3+v**3
    elif law == 'cube_linear':
        value = u**3+v
    elif law == 'trade':
        dx, dy = answer['shift']
        old = ((u-dx) % P, (v-dy) % P)
        value = edits.get(old, sum(old))+dx+dy
    else:
        raise ValueError(law)
    return (e*value+f) % P


def verify_truth(packet, answer, edits):
    assert answer['axes'] == packet['axes']
    source = lambda x, y: truth_value(answer, edits, x, y)
    label = lambda x, y: rename(answer['swap'], source(x, y))
    grid = tuple(tuple(source(x, y) for y in range(P)) for x in range(P))
    assert all(len(set(line)) == P for axis in (grid, zip(*grid)) for line in axis)
    assert [label(x, y) for x, y in FIT] == packet['labels']
    assert [label(x, y) for x, y in RESERVE] == answer['reserve']
    site = answer['site']
    direction = answer['reporting_shift']
    dx, dy = DIRECTIONS[direction]
    x, y = FIT[site]
    reports = [list(cell) for cell in FIT]
    reports[site] = [(x+dx) % P, (y+dy) % P]
    assert reports == packet['cells']
    assert answer['true_repair'] == 1+4*site+(direction ^ 1)
    return grid, label


def evaluate(packet, answer, sealed, audited, edits):
    grid, label = verify_truth(packet, answer, edits)
    truth_chart = charts(P).index(tuple(answer['swap']))
    reserve = answer['reserve']
    entry = {'id': packet['id'], 'answer': answer, 'initial': sealed.get('initial'),
             'fit_cpu_seconds': sealed.get('fit_cpu_seconds'), 'audit': audited}
    if sealed.get('capped') or audited.get('capped'):
        return {**entry, 'capped': 'fit'}
    variants = [tuple(form) for form, _ in sealed['fit_cubics']]
    true_form = None
    if answer['law'] != 'trade':
        for i, form in enumerate(variants):
            if all(literal(form, x, y) == grid[x][y] for x, y in coordinates()):
                true_form = i
                break
        entry['fit_true'] = true_form is not None and truth_chart in next(
            (indices for repair, indices in sealed['fit_cubics'][true_form][1] if repair == answer['true_repair']), ())
    for arm in ARMS:
        result = sealed[arm]
        if result.get('capped') or audited[arm].get('capped'):
            entry[arm] = {'capped': True, 'cpu_seconds': result['cpu_seconds']}
            continue
        trace = result['dialogue']
        for step in trace:
            assert label(*divmod(step['probe'], P)) == step['answer']
        last = trace[-1]['state']
        domains = last['domains']
        correct = sum(domain == [z] for domain, z in zip(domains, reserve))
        wrong = sum(len(domain) == 1 and domain != [z] for domain, z in zip(domains, reserve))
        first_rejection = next((i for i, step in enumerate(trace, 1) if not step['state']['cubics']['worlds']), None)
        if not sealed['initial']['cubics']['worlds']:
            first_rejection = 0
        first_no_trade = next((i for i, step in enumerate(trace, 1) if not step['state']['trades']['worlds']), None)
        if not sealed['initial']['trades']['worlds']:
            first_no_trade = 0
        true_legal = true_form is not None and truth_chart in result['charts'][true_form]
        if answer['law'] == 'trade':
            assert last['trades']['worlds'] > 0
        entry[arm] = {'cpu_seconds': result['cpu_seconds'], 'accepted': not result['rejected'],
                      'first_no_cubic': first_rejection, 'first_no_trade': first_no_trade,
                      'true_legal': true_legal, 'correct': correct, 'wrong': wrong,
                      'domains': domains, 'trace': [[*divmod(step['probe'], P), step['answer'], step['score'],
                                                     step['state']['cubics']['worlds'], step['state']['trades']['worlds']]
                                                    for step in trace],
                      'cubic_worlds': last['cubics']['worlds'], 'trade_worlds': last['trades']['worlds']}
    return entry


def summarize(entries, arm):
    groups = defaultdict(list)
    for row in entries:
        groups['trade' if row['answer']['law'] == 'trade' else 'legal'].append(row)
    statistics = {}
    for name, items in groups.items():
        rows = [item[arm] for item in items if not item.get('capped') and not item[arm].get('capped')]
        statistics[name] = {'total': len(items), 'completed': len(rows), 'caps': len(items)-len(rows),
                            'accepted': sum(row['accepted'] for row in rows),
                            'true_legal': sum(row['true_legal'] for row in rows),
                            'eight_correct': sum(row['correct'] >= 8 for row in rows),
                            'correct': sum(row['correct'] for row in rows), 'wrong': sum(row['wrong'] for row in rows),
                            'correct_count_histogram': dict(Counter(row['correct'] for row in rows)),
                            'rejection_depths': dict(Counter(str(row['first_no_cubic']) for row in rows))}
    return statistics


def reveal():
    commitment = read_json(BULK / 'commitment.json')
    sealed_hash = read_json(BULK / 'sealed_commitment.json')['sha256']
    sealed = read_json(BULK / 'sealed.json', sealed_hash)
    audit_hash = read_json(BULK / 'audit_commitment.json')['sha256']
    audited = read_json(BULK / 'audit.json', audit_hash)
    assert audited['sealed_sha256'] == sealed_hash
    assert sealed['answers_sha256'] == commitment['answers_sha256']
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    tiny = read_json(RESULTS / 'tiny.json')
    assert tiny['exhaustive_masks'] == 2047
    answers = read_json(BULK / 'answers.json', commitment['answers_sha256'])
    edits = read_edits()
    entries = [evaluate(packet, answers[packet['id']], sealed['packets'][packet['id']],
                        audited['packets'][packet['id']], edits) for packet in public['packets']]
    for group in range(1, 25):
        pair = [row['answer'] for row in entries if row['answer']['group'] == group]
        assert len(pair) == 2 and sum(d['law'] == 'trade' for d in pair) == 1
        for key in ('axes', 'swap', 'site', 'reporting_shift'):
            assert pair[0][key] == pair[1][key]
    summary = {arm: summarize(entries, arm) for arm in ARMS}
    a = summary['adaptive']
    passed = (a['legal']['true_legal'] == 24 and a['legal']['eight_correct'] >= 18
              and a['trade']['accepted']+a['trade']['caps'] <= 2 and a['legal']['wrong']+a['trade']['wrong'] == 0)
    report = {'summary': summary, 'qualified': passed, 'packets': entries, 'commitment': commitment,
              'sealed_sha256': sealed_hash, 'audit_sha256': audit_hash,
              'tiny': pin(RESULTS / 'tiny.json')}
    write_json(RESULTS / 'main.json', report)
    print(json.dumps({'qualified': passed, 'summary': summary}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('audit', 'reveal'))
    args = parser.parse_args()
    (audit_all if args.stage == 'audit' else reveal)()
