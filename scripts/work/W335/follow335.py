"""Frozen two-factor experiment on chart counts versus distinct displacements."""

import argparse
from collections import Counter
from copy import copy
import json
from subprocess import PIPE, Popen
import sys
from time import process_time

from w335 import (BULK, CPU_CAP, DEPTH, DIRECTIONS, FIT, P, RESERVE, RESULTS, ROOT, charts, eligibility, flat,
                  iter_bits, pin, proof, read_edits, read_json, write_json)
from audit335 import (chart_masks, cubic_state, lit_fit_trades, lit_partition, lit_scores,
                      lit_trade_partition, summarize, verify_truth)
from common import CpuCap, cpu_cap
from probe335 import ChartHistogram, CubicCatalogue, TradeCatalogue, fit_cubic, score, state
from tiny335 import (AXES, FIT as TINY_FIT, HOLDOUT as TINY_HOLDOUT, P as TINY_P, build_case,
                     direct_fit, direct_cost, name, profiles)
from w317_replay import independent_census, literal
import plant335

ROOT_BULK = BULK / 'follow'
SEED = 20261215335
ARMS = {'full_worlds': (False, False), 'contact_worlds': (True, False),
        'full_shifts': (False, True), 'contact_shifts': (True, True)}


class ShiftHistogram(ChartHistogram):
    def _pack(self, mask):
        return tuple(sum(unit for allowed, unit in zip(row, self.units) if mask & allowed) for row in self.replies)


def comparison_score(histogram, cubic_counts, trade_counts, ambiguity, shifts):
    if shifts:
        return max((histogram.count(trade_counts, reply) for reply, _ in cubic_counts), default=0), ambiguity
    return score(histogram, cubic_counts, trade_counts, ambiguity)


def rank(cubic, cube_masks, trade, trade_masks, cells, shifts):
    if not any(cube_masks):
        return [(0, 0, at) for at in cells]
    local = trade.counts_all(trade_masks) if any(trade_masks) else None
    options = {}
    scores = []
    for at in cells:
        names = cubic.labels(at)
        if names not in options:
            options[names] = cubic.options(cube_masks, names)
        counts, ambiguity = options[names]
        pair = comparison_score(trade.histogram, counts, local[at] if local else 0, ambiguity, shifts)
        scores.append((*pair, at))
    return scores


def restrict(trade, masks, cells):
    visible = set().union(*(trade.values_at(flat(cell, trade.p))[1] for cell in cells))
    return [mask if i in visible else 0 for i, mask in enumerate(masks)]


def follow_arm(name, arm, where, cubic, cube_masks, trade, trade_masks, request, shifts):
    dialogue = []
    initial = state(cubic, cube_masks, trade_masks)
    for _ in range(DEPTH):
        left, right, at = min(rank(cubic, cube_masks, trade, trade_masks, where, shifts))
        where.remove(at)
        cc, _ = cubic.options(cube_masks, cubic.labels(at))
        packed = trade.counts_at(trade_masks, at)
        split = [trade.histogram.count(packed, label) for label in range(P)]
        z = request(name, arm, at)
        cube_masks = cubic.update(cube_masks, at, z)
        trade_masks = trade.update(trade_masks, at, z)
        dialogue.append({'probe': at, 'answer': z, 'score': (left, right), 'trade_split': split,
                         'cubic_split': cc, 'state': state(cubic, cube_masks, trade_masks)})
    return {'initial': initial, 'dialogue': dialogue,
            'charts': [list(iter_bits(mask)) for mask in cube_masks]}


def run(public, request):
    world_h, shift_h = ChartHistogram(P), ShiftHistogram(P)
    edits = read_edits()
    records = {}
    for packet in public['packets']:
        name = packet['id']
        cells, raw = tuple(map(tuple, packet['cells'])), tuple(packet['labels'])
        fit_start = process_time()
        try:
            with cpu_cap(CPU_CAP):
                cubic, cube_masks, fitted = fit_cubic(cells, raw, RESERVE, world_h)
                trade = TradeCatalogue(packet['axes'], edits, world_h)
                broad_masks, repair_hash = trade.fit(cells, raw)
                restricted = restrict(trade, broad_masks, FIT)
                other_trade = copy(trade)
                other_trade.histogram = shift_h
        except CpuCap:
            records[name] = {'capped': 'fit', 'fit_cpu_seconds': round(process_time()-fit_start, 6)}
            continue
        fit_time = process_time()-fit_start
        result = {'fit_cpu_seconds': round(fit_time, 6), 'fit_cubics': fitted, 'fit_trade_repairs': repair_hash}
        for arm, (contact, shifts) in ARMS.items():
            arm_start = process_time()
            try:
                with cpu_cap(max(0.000001, CPU_CAP-fit_time)):
                    result[arm] = follow_arm(name, arm, eligibility(cells), cubic, cube_masks,
                                             other_trade if shifts else trade,
                                             restricted if contact else broad_masks, request, shifts)
            except CpuCap:
                result[arm] = {'capped': True}
            result[arm]['cpu_seconds'] = round(process_time()-arm_start, 6)
        records[name] = result
        times = '/'.join(f'{result[arm]["cpu_seconds"]:.3f}' for arm in ARMS)
        print(f'{name} four policies ready, fit {fit_time:.3f}s arm times {times}s', flush=True)
    return records


def set_plant_context():
    plant335.BULK = ROOT_BULK
    plant335.SEED = SEED
    plant335.ARMS = tuple(ARMS)


def generate():
    set_plant_context()
    plant335.generate()
    sources = [pin(ROOT / 'scripts/work/W335' / path) for path in ('follow335.py', 'rank335.py')]
    write_json(ROOT_BULK / 'factor_settings.json', {'sources': sources, 'arms': ARMS, 'seed': SEED})


def solve():
    commitment = read_json(ROOT_BULK / 'commitment.json')
    public = read_json(ROOT_BULK / 'input.json', commitment['input_sha256'])
    with Popen([sys.executable, '-B', __file__, 'serve'], stdin=PIPE, stdout=PIPE, text=True) as server:
        def request(name, arm, at):
            server.stdin.write(json.dumps([name, arm, at])+'\n')
            server.stdin.flush()
            return int(server.stdout.readline())

        records = run(public, request)
        server.stdin.close()
        assert server.wait() == 0
    sealed = {'input_sha256': commitment['input_sha256'], 'answer_sha256': commitment['answers_sha256'],
              'records': records}
    digest = write_json(ROOT_BULK / 'sealed.json', sealed)
    write_json(ROOT_BULK / 'sealed_commitment.json', {'sha256': digest})
    print(f'Four-arm follow-up sealed {len(records)} packets at {digest}')


def direct_shift_counts(masks, point, parent, patches, relations):
    groups = Counter((mask, patch.get(point, parent[point])) for mask, patch in zip(masks, patches) if mask)
    return [sum(weight for (mask, z), weight in groups.items() if mask & relations[z][reply]) for reply in range(P)]


def audit_one(public, record, edits, relation):
    if record.get('capped'):
        return {'capped': 'primary fit'}
    cells, raw = tuple(map(tuple, public['cells'])), tuple(public['labels'])
    fit_start = process_time()
    with cpu_cap(CPU_CAP):
        replay_fit = independent_census(cells, raw, RESERVE)
        assert json.loads(json.dumps(replay_fit['tables'])) == record['fit_cubics']
        forms = tuple(form for form, _ in replay_fit['tables'])
        masks = tuple(sum(1 << i for i in {j for _, values in groups for j in values})
                      for _, groups in replay_fit['tables'])
        parent, patches, fit_trades, repair_hash = lit_fit_trades(public['axes'], cells, raw, edits, P)
        assert repair_hash == record['fit_trade_repairs']
        nominal = {flat(cell) for cell in FIT}
        restricted = [mask if nominal.intersection(patch) else 0 for mask, patch in zip(fit_trades, patches)]
    fit_time = process_time()-fit_start
    outcome = {'fit_cpu_seconds': round(fit_time, 6)}
    for arm, (touch, shift) in ARMS.items():
        if record[arm].get('capped'):
            outcome[arm] = {'capped': 'primary arm'}
            continue
        start = process_time()
        try:
            with cpu_cap(max(0.000001, CPU_CAP-fit_time)):
                cm, tm = masks, restricted if touch else fit_trades
                assert cubic_state(forms, cm, tm) == record[arm]['initial']
                available = eligibility(cells)
                dialogue = record[arm]['dialogue']
                assert len(dialogue) == DEPTH
                for step in dialogue:
                    at, answer = step['probe'], step['answer']
                    available.remove(at)
                    x, y = divmod(at, P)
                    branches = lit_partition(forms, cm, x, y)
                    parts = (direct_shift_counts(tm, at, parent, patches, relation) if shift
                             else lit_trade_partition(tm, at, parent, patches))
                    assert step['trade_split'] == parts
                    assert dict(step['cubic_split']) == {reply: len(worlds) for reply, worlds in branches.items()}
                    overlap, ambiguity = lit_scores(forms, branches, parts)
                    if shift:
                        overlap = max((parts[r] for r in branches), default=0)
                    assert step['score'] == [overlap, ambiguity]
                    survivors = [0]*len(forms)
                    for i, chart in branches.get(answer, ()):
                        survivors[i] |= 1 << chart
                    cm = tuple(survivors)
                    tm = [mask & relation[patch.get(at, parent[at])][answer] for mask, patch in zip(tm, patches)]
                    assert cubic_state(forms, cm, tm) == step['state']
                assert record[arm]['charts'] == [list(iter_bits(mask)) for mask in cm]
        except CpuCap:
            outcome[arm] = {'capped': 'independent arm'}
            continue
        outcome[arm] = {'steps': len(dialogue), 'cpu_seconds': round(process_time()-start, 6),
                        'final_trade_digest': proof(tm)['digest']}
    return outcome


def replay():
    committed = read_json(ROOT_BULK / 'commitment.json')
    public = read_json(ROOT_BULK / 'input.json', committed['input_sha256'])
    digest = read_json(ROOT_BULK / 'sealed_commitment.json')['sha256']
    sealed = read_json(ROOT_BULK / 'sealed.json', digest)
    assert committed['input_sha256'] == sealed['input_sha256']
    edits, relation = read_edits(), chart_masks(P)
    records = {}
    for packet in public['packets']:
        name = packet['id']
        try:
            records[name] = audit_one(packet, sealed['records'][name], edits, relation)
        except CpuCap:
            records[name] = {'capped': 'independent fit'}
        print(f'{name} audited', flush=True)
    audit_hash = write_json(ROOT_BULK / 'audit.json', {'sealed_sha256': digest, 'records': records})
    write_json(ROOT_BULK / 'audit_commitment.json', {'sha256': audit_hash})


def evaluate(public, record, checked, truth, edits):
    grid, label = verify_truth(public, truth, edits)
    local = {'id': public['id'], 'answer': truth, 'fit_cpu_seconds': record['fit_cpu_seconds'], 'audit': checked}
    if record.get('capped') or checked.get('capped'):
        return {**local, 'capped': 'fit'}
    true_chart = charts(P).index(tuple(truth['swap']))
    true_form = None
    if truth['law'] != 'trade':
        for i, (form, _) in enumerate(record['fit_cubics']):
            if all(literal(form, x, y) == grid[x][y] for x in range(P) for y in range(P)):
                true_form = i
                break
    else:
        assert truth['contact']  # every restricted catalogue includes the generating displacement
    for arm in ARMS:
        frame = record[arm]
        if frame.get('capped') or checked[arm].get('capped'):
            local[arm] = {'capped': True, 'cpu_seconds': frame['cpu_seconds']}
            continue
        steps = frame['dialogue']
        assert all(label(*divmod(step['probe'], P)) == step['answer'] for step in steps)
        last = steps[-1]['state']
        if truth['law'] == 'trade':
            assert last['trades']['worlds']  # planted world realizes every audited exact constraint
        first_empty = 0 if not frame['initial']['cubics']['worlds'] else next(
            (i for i, step in enumerate(steps, 1) if not step['state']['cubics']['worlds']), None)
        domains = last['domains']
        local[arm] = {'accepted': bool(last['cubics']['worlds']), 'first_no_cubic': first_empty,
                      'true_legal': true_form is not None and true_chart in frame['charts'][true_form],
                      'correct': sum(domain == [z] for domain, z in zip(domains, truth['reserve'])),
                      'wrong': sum(len(domain) == 1 and domain != [z] for domain, z in zip(domains, truth['reserve'])),
                      'domains': domains, 'cpu_seconds': frame['cpu_seconds'],
                      'initial_cubics': frame['initial']['cubics']['worlds'],
                      'initial_translations': frame['initial']['trades']['tables'],
                      'trade_worlds': last['trades']['worlds'], 'remaining_translations': last['trades']['tables'],
                      'trace': [[*divmod(step['probe'], P), step['answer'], step['score'],
                                 step['state']['cubics']['worlds'], step['state']['trades']['tables']] for step in steps]}
    return local


def reveal():
    commitment = read_json(ROOT_BULK / 'commitment.json')
    public = read_json(ROOT_BULK / 'input.json', commitment['input_sha256'])
    seal_hash = read_json(ROOT_BULK / 'sealed_commitment.json')['sha256']
    sealed = read_json(ROOT_BULK / 'sealed.json', seal_hash)
    audit_hash = read_json(ROOT_BULK / 'audit_commitment.json')['sha256']
    audit = read_json(ROOT_BULK / 'audit.json', audit_hash)
    assert audit['sealed_sha256'] == seal_hash
    assert sealed['answer_sha256'] == commitment['answers_sha256']
    tiny_control = read_json(RESULTS / 'shift_tiny.json')
    assert tiny_control['masks'] == 2047
    truth = read_json(ROOT_BULK / 'answers.json', commitment['answers_sha256'])
    edits = read_edits()
    records = [evaluate(item, sealed['records'][item['id']], audit['records'][item['id']], truth[item['id']], edits)
               for item in public['packets']]
    for group in range(1, 25):
        a, b = [item['answer'] for item in records if item['answer']['group'] == group]
        assert (a['law'] == 'trade') != (b['law'] == 'trade')
        assert all(a[k] == b[k] for k in ('axes', 'swap', 'site', 'reporting_shift'))
    summary = {arm: summarize(records, arm) for arm in ARMS}
    new, baseline = summary['contact_shifts'], summary['full_worlds']
    gained = (new['trade']['completed']-new['trade']['accepted']) - (baseline['trade']['completed']-baseline['trade']['accepted'])
    success = (new['legal']['true_legal'] == 24 and new['legal']['eight_correct'] >= 18
               and new['trade']['accepted']+new['trade']['caps'] <= 2 and gained >= 5
               and new['legal']['wrong']+new['trade']['wrong'] == 0 and not new['trade']['caps'])
    meta = {'qualified': success, 'extra_trades_rejected': gained, 'summary': summary}
    write_json(RESULTS / 'follow.json', {**meta, 'records': records, 'commitment': commitment,
                                        'factor_settings': read_json(ROOT_BULK / 'factor_settings.json'),
                                        'seal_sha256': seal_hash, 'audit_sha256': audit_hash})
    print(json.dumps(meta, indent=2))


def tiny_profiles(grids, masks, options):
    prof = profiles(grids, masks, options)
    return {cell: {reply: len({s for s, _ in worlds}) for reply, worlds in replies.items()}
            for cell, replies in prof.items()}


def tiny_comparison(cubic, cm, trade, tm, grids, options, cubic_profiles, trade_profiles):
    expected = {}
    for cell in options:
        branches = cubic_profiles[cell]
        overlap = max((trade_profiles[cell].get(reply, 0) for reply in branches), default=0)
        _, ambiguity = direct_cost(grids, branches, {})
        expected[cell] = (overlap, ambiguity, cell)
    assert rank(cubic, cm, trade, tm, options, True) == [expected[cell] for cell in options]
    return min(expected.values())[2]


def tiny_run():
    start = process_time()
    edits, grids, cubics = build_case()
    hist, per_shift = ChartHistogram(TINY_P), ShiftHistogram(TINY_P)
    trade = TradeCatalogue(AXES, edits, per_shift)
    known = CubicCatalogue(cubics[:1], TINY_HOLDOUT, hist)
    cells = eligibility(TINY_FIT, TINY_P, TINY_FIT, TINY_HOLDOUT)
    full, empty = [hist.full]*len(grids), [0]*len(grids)
    packed_full = tiny_profiles(grids, full, cells)
    packed_empty = tiny_profiles(grids, empty, cells)
    for mask in range(1, hist.full+1):
        cp = profiles(cubics[:1], (mask,), cells)
        tiny_comparison(known, (mask,), trade, full, cubics[:1], cells, cp, packed_full)
        tiny_comparison(known, (mask,), trade, empty, cubics[:1], cells, cp, packed_empty)
    trials = 0
    for i in range(12):
        table = cubics[i//2 % len(cubics)] if i % 2 == 0 else grids[i]
        chart = i % len(charts(TINY_P))
        raw = tuple(name(table[flat(at, TINY_P)], chart) for at in TINY_FIT)
        report = list(TINY_FIT)
        j = i % len(report)
        x, y = report[j]
        dx, dy = DIRECTIONS[i % len(DIRECTIONS)]
        report[j] = ((x+dx) % TINY_P, (y+dy) % TINY_P)
        report = tuple(report)
        masks, _ = trade.fit(report, raw)
        initial = tuple(direct_fit(raw, report, cubics))
        fitted = CubicCatalogue(cubics, TINY_HOLDOUT, hist)
        for contact in (False, True):
            cm = initial
            tm = restrict(trade, masks, TINY_FIT) if contact else masks
            allowed = eligibility(report, TINY_P, TINY_FIT, TINY_HOLDOUT)
            for _ in range(4):
                cp = profiles(cubics, cm, allowed)
                tp = tiny_profiles(grids, tm, allowed)
                at = tiny_comparison(fitted, cm, trade, tm, cubics, allowed, cp, tp)
                for reply, count in tp[at].items():
                    assert sum(bool(mask) for mask in trade.update(tm, at, reply)) == count
                reply = name(table[at], chart)
                cm = fitted.update(cm, at, reply)
                tm = trade.update(tm, at, reply)
                allowed.remove(at)
                trials += 1
    report = {'masks': hist.full, 'eligible_cells': len(cells), 'mask_trade_supports': 2,
              'fault_transcript_steps': trials, 'cpu_seconds': round(process_time()-start, 6)}
    write_json(RESULTS / 'shift_tiny.json', report)
    print(report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('generate', 'serve', 'solve', 'replay', 'reveal', 'tiny'))
    args = parser.parse_args()
    set_plant_context()
    stages = {'generate': generate, 'serve': plant335.serve, 'solve': solve,
              'replay': replay, 'reveal': reveal, 'tiny': tiny_run}
    stages[args.stage]()
