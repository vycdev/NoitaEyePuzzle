"""Step 428 controller. One sequential worker; all bulk writes are task-local."""
import os

for _name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
              'NUMEXPR_NUM_THREADS', 'MKL_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[_name] = '1'
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'

import argparse
import copy
import datetime as dt
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from construction import menu, verify_selection
from inputs import ROOT, blob, dump, export
from interpreter import CapError, OPEN, TraceError, bases, masks, replay, validate
from oracle import ERROR, HORIZONS, analyze, sensitivity

START = dt.datetime(2026, 10, 30, 2, 13, 26, tzinfo=dt.timezone.utc)
CAP = 14400
GENERATED = ROOT / 'generated'
CODE = ['inputs.py', 'interpreter.py', 'oracle.py', 'construction.py', 'audit.py',
        'trace.cjs', 'block_null.cjs', 'encoders.cjs', 'SOURCE_PINS.json', 'PROTOCOL.json']


def clock(stage, **details):
    now = dt.datetime.now(dt.timezone.utc)
    elapsed = (now-START).total_seconds()
    receipt = {'stage': stage, 'utc': now.isoformat(), 'charged_awake_seconds': elapsed,
               'remaining_seconds': CAP-elapsed, **details}
    with (ROOT / 'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(receipt, sort_keys=True)+'\n')
    print(json.dumps(receipt), flush=True)
    assert elapsed < CAP, 'four-hour cap'
    return CAP-elapsed


def fresh(path):
    assert not path.exists(), f'owned rebuild destination must be empty: {path}'
    path.mkdir(parents=True)


def js_jobs(out, jobs):
    dump(out / 'jobs.json', jobs)
    subprocess.run(['node', str(ROOT / 'trace.cjs'), str(out / 'jobs.json'), str(out / 'traces.jsonl')],
                   check=True, env=os.environ)
    return [json.loads(line) for line in (out / 'traces.jsonl').read_text().splitlines()]


def replay_job(job, trace):
    assert trace['identity'] == {k: job['packet'][k] for k in ('trial', 'id')}
    assert trace['config'] == job.get('config')
    try:
        result, receipt = replay(job['packet'], trace['trace'], job.get('config'))
    except CapError as e:
        assert trace['result'] is None and trace['error'] == str(e)
        return {'status': 'CAP', 'calls': len(trace['trace'])}
    assert trace['error'] is None
    assert result == trace['result'], 'independent Python vs pinned JS'
    validate(job['packet'], result, job.get('config'))
    return {'status': 'PASS', **receipt}


def manifest(out, files):
    dump(out / 'science_manifest.json', {name: blob(out / name) for name in sorted(files)})


def check_manifest(out):
    saved = json.loads((out / 'science_manifest.json').read_text())
    for name, pin in saved.items():
        assert blob(out / name) == pin, f'manifest mismatch: {name}'
    return saved


def compare_outputs(a, b):
    ma, mb = check_manifest(a), check_manifest(b)
    assert ma.keys() == mb.keys(), 'missing scientific output'
    for name in ma:
        assert (a / name).read_bytes() == (b / name).read_bytes(), f'semantic rebuild mismatch: {name}'
    return {'files': len(ma), 'byte_differences': 0, 'checked': sorted(ma)}


def scientific_report(summary):
    lines = ['# Protected-block null law: generated audit', '',
             'Synthetic only. No unknown readable text was sought or appeared.', '',
             'Exact graph/count results use the declared tiny carriers, not literal N83 graphs.',
             'Finite-horizon propagation is floating point, checked by sequential and binary matrix propagation;',
             f'TV numerical allowance is {ERROR:g}. Both ideal uniform indices and independent floor-word indices are shown.',
             'The literal seeded PRNG is deterministic; neither stochastic model proves its output distribution.', '']
    if 'pairs' in summary:
        p = summary['pairs']
        lines += [f"Full-size pairs: {p['pairs']}; en={p['languages']['en']}; fi={p['languages']['fi']}.",
                  f"JS/Python/saved S, P and receipt differences: {p['differences']}; invariant failures: {p['invariant_failures']}.",
                  f"Trace calls: {p['trace_calls']}; proposal decisions: {p['proposal_decisions']}; caps: {p['caps']}.", '']
    lines += ['| Carrier | P support | Components | Identity support | Positive M | Zero M | Annotated | Distinct | Exact stationary packet TV |',
              '|---|---:|---|---:|---|---:|---:|---:|---|']
    for s in summary['oracles']:
        lines.append(f"| {s['name']} | {s['feasible_P']} | {s['components']} | {s['identity_component']} | {s['positive_M_values']} | "
                     f"{len(s['zero_completion_P'])} | {s['annotated_count']} | {s['distinct_packets']} | {s['reachable_stationary_ideal_infinite_cap_packet_TV']} |")
    lines += ['', 'M(P) is the product of the three legal completion counts.',
              'For each body q(P,i) is legal residual orders / all multiset orders under ideal indices.',
              'Cap success is A(P)=product_i(1-(1-q(P,i))^100000). Given success, a body is uniform over its legal completions only under ideal indices.',
              'At horizon h, successful P mass is proportional to mu_h(P) A(P); each annotated packet then receives that mass / M(P).',
              'Distinct-packet mass sums over all compatible P. The uniform P, uniform annotated, and completed-packet laws must be checked separately.',
              'The fixed 32-bit floor mechanism has the exact one-step marginals and residual probabilities in the graph receipts;',
              'successive literal PRNG words are not asserted independent.', '']
    for s in summary['oracles']:
        lines += [f"## {s['name']}", '', f"Exact conditional shuffle floor-word deviation, maximum body TV: {s['max_floor_shuffle_conditional_TV_exact']}.",
                  f"Packet enumeration: {s['packet_enumeration']}. Annotation multiplicities: {s['packet_annotation_multiplicities']}.",
                  '| Model:h | P TV reachable | P TV global | Success | Packet TV reachable | Packet TV global |',
                  '|---|---:|---:|---:|---:|---:|']
        for key, v in s['horizons'].items():
            vals = [v[k] for k in ('P_TV_reachable_uniform', 'P_TV_global_uniform', 'success_probability',
                                    'packet_TV_reachable_uniform', 'packet_TV_global_uniform')]
            lines.append('| '+key+' | '+' | '.join('undefined' if x is None else f'{float(x):.12g}' for x in vals)+' |')
        lines.append('')
    if 'sensitivity' in summary:
        s = summary['sensitivity']
        lines += [f"Intentionally asymmetric proposal detected: {s['asymmetric_proposal_detected']}.",
                  f"Completion-weight intervention TV: {s['completion_weight_change_TV_exact']}. Instrument sensitivity only.", '']
    lines += ['Proposal symmetry proves uniform-P detailed balance within each finite connected component in the stochastic surrogate.',
              'It proves neither full-size connectivity, 2048-step convergence, nor uniform completed packets.',
              'The six tiny oracles and 64 historical pathwise checks do not certify production mixing.',
              'No family p-values, family odds, cipher exclusions, or recovery-gate credit follow.', '']
    return '\n'.join(lines)


def oracle_products(out):
    summaries = []
    files = []
    for c in menu():
        s, g, law = analyze(c)
        name = c['name']
        for suffix, value in [('summary', s), ('graph', g), ('packets', law)]:
            f = f'{name}_{suffix}.json'
            dump(out / f, value)
            files.append(f)
        summaries.append(s)
    return summaries, files


def artificial_jobs():
    jobs = []
    for c in menu():
        jobs.append({'packet': {k: c[k] for k in ('trial', 'id', 'language', 'S', 'H')},
                     'config': {**{k: c[k] for k in ('N', 'OPEN')}, 'steps': 16, 'cap': 128}})
    # A guaranteed feasible base with no complete filling, without waiting for random selection.
    c = menu()[1]
    jobs.append({'packet': {**{k: c[k] for k in ('id', 'language', 'S', 'H')}, 'trial': 428000010},
                 'config': {'N': 3, 'OPEN': [-1]*3, 'steps': 0, 'cap': 3, 'initialP': [1, 0, 2]}})
    # Non-involutory direction fixture. Its protected label maps 0 -> 1, inverse maps 0 -> 2.
    c = menu()[2]
    jobs.append({'packet': {**{k: c[k] for k in ('id', 'language', 'S', 'H')}, 'trial': 428000011},
                 'config': {'N': 3, 'OPEN': [-1]*3, 'steps': 0, 'cap': 128, 'initialP': [1, 2, 0]}})
    c = menu()[0]
    jobs.append({'packet': {**{k: c[k] for k in ('id', 'language', 'S', 'H')}, 'trial': 428000012},
                 'config': {'N': 3, 'OPEN': [0]*3, 'steps': 0, 'cap': 128}})
    # Literal nine-body/N83 production code on disjoint artificial sequences (no source factory).
    S = [[(7*t+11*i) % 83 for t in range(OPEN[i]+9)] for i in range(9)]
    jobs.append({'packet': {'trial': 428000013, 'id': 'ARTIFICIAL', 'language': 'artificial', 'S': S,
                           'H': [{'i': 0, 'j': 1, 'start': 22, 'other_start': 22, 'length': 5}]}})
    # Positive-completion carrier with a one-attempt cap: both success and failure are possible.
    # The first seed in a bounded disjoint search that rejects is selected without producer inputs.
    from interpreter import RNG
    for trial in range(428000100, 428000132):
        r = RNG(trial, 'ARTIFICIAL')
        pool = [0, 0, 1, 2]
        for j in range(3, 0, -1):
            k = r.below(j+1)
            pool[j], pool[k] = pool[k], pool[j]
        if any(a == b for a, b in zip(pool, pool[1:])):
            c = menu()[0]
            jobs.append({'packet': {**{k: c[k] for k in ('id', 'language', 'S', 'H')}, 'trial': trial},
                         'config': {'N': 3, 'OPEN': [-1]*3, 'steps': 0, 'cap': 1}})
            break
    assert len(jobs) == 11
    return jobs


def build_artificial(out):
    fresh(out)
    files = []
    dump(out / 'carriers.json', menu())
    dump(out / 'selection.json', verify_selection())
    jobs = artificial_jobs()
    traces = js_jobs(out, jobs)
    comparisons = [replay_job(j, t) for j, t in zip(jobs, traces)]
    assert comparisons[6]['status'] == 'CAP'
    assert comparisons[10]['status'] == 'CAP'
    dump(out / 'comparisons.json', comparisons)
    summaries, oracle_files = oracle_products(out)
    unknown, _, law = analyze(menu()[2], limit=1)
    assert unknown['packet_enumeration'] == 'UNKNOWN_PRODUCT_CAP' and unknown['distinct_packets'] is None and not law
    dump(out / 'unknown.json', unknown)
    summary = {'oracles': summaries, 'sensitivity': sensitivity(menu()[2]),
               'artificial_replays': comparisons, 'unknown_product_cap_exercised': True}
    dump(out / 'summary.json', summary)
    (out / 'report.md').write_text(scientific_report(summary))
    files += ['carriers.json', 'selection.json', 'jobs.json', 'traces.jsonl', 'comparisons.json',
              'unknown.json', 'summary.json', 'report.md'] + oracle_files
    manifest(out, files)
    return jobs, traces


def must_reject(action):
    try:
        action()
    except (AssertionError, TraceError, CapError, ValueError, KeyError, IndexError):
        return True
    raise AssertionError('corruption escaped required rejection route')


def development(tag):
    clock('before development')
    a, b = GENERATED / f'{tag}_a', GENERATED / f'{tag}_empty_rebuild'
    start = time.monotonic()
    jobs, traces = build_artificial(a)
    build_artificial(b)
    checks = {'empty_rebuild': compare_outputs(a, b)}
    j, t = jobs[9], traces[9]
    omitted = t['trace'][:1]+t['trace'][2:]
    repeated = t['trace'][:1]+t['trace']
    checks['omitted_RNG_call'] = must_reject(lambda: replay(j['packet'], omitted))
    checks['repeated_RNG_call'] = must_reject(lambda: replay(j['packet'], repeated))
    value = copy.deepcopy(t['trace'])
    value[0][1] = (value[0][1]+1) % value[0][0]
    checks['changed_RNG_value'] = must_reject(lambda: replay(j['packet'], value))
    wrong_op = {'N': 83, 'OPEN': [v-1 for v in OPEN], 'steps': 2048, 'cap': 100000}
    checks['wrong_opening_endpoint'] = must_reject(lambda: replay(j['packet'], t['trace'], wrong_op))
    j, t = jobs[7], traces[7]
    assert t['result'] is not None
    inv = copy.deepcopy(t['result'])
    P = inv['null_receipt']['P']
    inv['null_receipt']['P'] = [P.index(a) for a in range(3)]
    checks['wrong_permutation_direction'] = must_reject(lambda: validate(j['packet'], inv, j['config']))
    corrupt = copy.deepcopy(t['result'])
    corrupt['S'][2][-1] = (corrupt['S'][2][-1]+1) % 3
    checks['histogram_corruption'] = must_reject(lambda: validate(j['packet'], corrupt, j['config']))
    corrupt = copy.deepcopy(t['result'])
    corrupt['null_receipt']['P'] = [0, 1, 2]
    checks['block_corruption'] = must_reject(lambda: validate(j['packet'], corrupt, j['config']))
    # Rehash a semantic change: byte-integrity checks pass but the real comparison route rejects it.
    for name in ('summary.json', 'report.md'):
        dest = GENERATED / f'{tag}_corrupt_{name.replace(".", "_")}'
        shutil.copytree(a, dest)
        if name.endswith('.json'):
            obj = json.loads((dest / name).read_text())
            obj['oracles'][2]['annotated_count'] += 1
            dump(dest / name, obj)
        else:
            text = (dest / name).read_text()
            assert 'Completion-weight intervention TV: 5/9' in text
            (dest / name).write_text(text.replace('Completion-weight intervention TV: 5/9', 'Completion-weight intervention TV: 0/1'))
        m = json.loads((dest / 'science_manifest.json').read_text())
        m[name] = blob(dest / name)
        dump(dest / 'science_manifest.json', m)
        check_manifest(dest)
        checks['rehashed_'+name] = must_reject(lambda: compare_outputs(dest, b))
    checks['cap_no_completion'] = json.loads((a / 'comparisons.json').read_text())[6]['status'] == 'CAP'
    checks['cap_positive_completion'] = json.loads((a / 'comparisons.json').read_text())[10]['status'] == 'CAP'
    checks['product_UNKNOWN'] = json.loads((a / 'unknown.json').read_text())['packet_enumeration'] == 'UNKNOWN_PRODUCT_CAP'
    checks['sensitivity'] = sensitivity(menu()[2])
    checks['seconds'] = time.monotonic()-start
    checks['artificial_only'] = True
    dump(ROOT / 'DEVELOPMENT.json', checks)
    clock('development checkpoint', seconds=checks['seconds'], routes_pass=True)


def freeze():
    clock('before freeze')
    assert (ROOT / 'DEVELOPMENT.json').exists()
    assert not (ROOT / 'FREEZE.json').exists()
    dump(ROOT / 'FREEZE.json', {'before_pilot': True, 'code': {n: blob(ROOT / n) for n in CODE},
                               'development': blob(ROOT / 'DEVELOPMENT.json'), 'carriers': menu(),
                               'dependencies': {'python': sys.version, 'numpy': np.__version__, 'platform': platform.platform(),
                                                'node': subprocess.check_output(['node', '--version'], text=True).strip()},
                               'pilot_rule': 'first two main IDs per lowercase language plus smallest nontrivial oracle; no outcome test'})
    clock('freeze checkpoint')


def verify_freeze():
    f = json.loads((ROOT / 'FREEZE.json').read_text())
    for name, pin in f['code'].items():
        assert blob(ROOT / name) == pin, f'frozen code changed: {name}'
    assert blob(ROOT / 'DEVELOPMENT.json') == f['development']
    assert menu() == f['carriers']


def audit_pairs(out, pairs):
    jobs = [{'packet': p['original']} for p in pairs]
    traces = js_jobs(out, jobs)
    receipts = []
    for p, job, t in zip(pairs, jobs, traces):
        receipt = replay_job(job, t)
        assert receipt['status'] == 'PASS', 'historical cap'
        original, saved = p['original'], p['null']
        expected = {'S': saved['S'], 'null_receipt': saved['null_receipt']}
        assert t['result'] == expected, 'JS/Python vs historical saved S/P/receipt'
        validate(original, expected)
        validate(original, {'S': original['S'], 'null_receipt': {'P': list(range(83))}})
        assert saved['H'] == original['H'], 'saved H mismatch'
        fixed, block, must = masks(original, OPEN)
        receipts.append({'trial': original['trial'], 'language': original['language'], **receipt,
                         'P': expected['null_receipt']['P'], 'receipt': expected['null_receipt'],
                         'fixed_positions': sum(map(sum, fixed)), 'block_union_positions': sum(map(sum, block)),
                         'must_labels': sorted(must), 'independent_partial_proposals_checked': True})
    dump(out / 'pair_receipts.json', receipts)
    return {'pairs': len(pairs), 'languages': {l: sum(p['original']['language'] == l for p in pairs) for l in ('en', 'fi')},
            'differences': 0, 'invariant_failures': 0, 'trace_calls': sum(len(t['trace']) for t in traces),
            'proposal_decisions': len(pairs)*2048, 'caps': 0}


def pilot(tag):
    remaining = clock('before pilot')
    verify_freeze()
    out = GENERATED / tag
    fresh(out)
    start = time.monotonic()
    pairs = export(out)
    selected = []
    for l in ('en', 'fi'):
        selected.extend([p for p in pairs if p['original']['language'] == l][:2])
    pair_start = time.monotonic()
    stats = audit_pairs(out, selected)
    pair_seconds = time.monotonic()-pair_start
    oracle_start = time.monotonic()
    # Smallest nontrivial frozen oracle: N=3, length 3, four feasible permutations.
    s, g, law = analyze(menu()[1])
    oracle_seconds = time.monotonic()-oracle_start
    for n, obj in [('pilot_oracle_summary.json', s), ('pilot_oracle_graph.json', g), ('pilot_oracle_packets.json', law)]:
        dump(out / n, obj)
    summary = {'pairs': stats, 'oracles': [s]}
    dump(out / 'summary.json', summary)
    (out / 'report.md').write_text(scientific_report(summary))
    manifest(out, ['pairs.jsonl', 'input.json', 'jobs.json', 'traces.jsonl', 'pair_receipts.json', 'summary.json', 'report.md',
                   'pilot_oracle_summary.json', 'pilot_oracle_graph.json', 'pilot_oracle_packets.json'])
    elapsed = time.monotonic()-start
    # Twice ALL remaining scientific work: remaining 60 + 64 reconstruction + repeated pilot,
    # six complete toys twice, complete artificial rebuild and delivery allowance separately.
    dev = json.loads((ROOT / 'DEVELOPMENT.json').read_text())['seconds']
    measured_oracle_floor = max(oracle_seconds, dev/2)
    estimate = (pair_seconds/4)*(60+64+4) + measured_oracle_floor*12 + dev + elapsed*2
    forecast = 2*estimate + 1200
    available = CAP-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    receipt = {'pairs': stats, 'ids': [p['original']['trial'] for p in selected], 'pair_seconds': pair_seconds,
               'oracle_seconds': oracle_seconds, 'total_seconds': elapsed, 'forecast_seconds': forecast,
               'remaining_seconds': available, 'formula': '2*[(pair_seconds/4)*128 + max(oracle_seconds,dev_seconds/2)*12 + dev_seconds + 2*pilot_total_seconds] + 1200',
               'correctness_gate': 'PASS', 'runtime_gate': 'PASS' if forecast < available else 'STOP',
               'sensitivity_gate': 'PASS', 'smallest_nontrivial_carrier': menu()[1]['name']}
    dump(ROOT / 'PILOT.json', receipt)
    clock('pilot checkpoint', **receipt)
    assert forecast < available, 'binding runtime gate'


def build_historical(out):
    fresh(out)
    pairs = export(out)
    stats = audit_pairs(out, pairs)
    oracles, files = oracle_products(out)
    summary = {'pairs': stats, 'oracles': oracles, 'sensitivity': sensitivity(menu()[2])}
    dump(out / 'summary.json', summary)
    (out / 'report.md').write_text(scientific_report(summary))
    manifest(out, ['pairs.jsonl', 'input.json', 'jobs.json', 'traces.jsonl', 'pair_receipts.json', 'summary.json', 'report.md']+files)
    return summary


def main_run(tag):
    clock('before complete audit')
    verify_freeze()
    assert json.loads((ROOT / 'PILOT.json').read_text())['runtime_gate'] == 'PASS'
    start = time.monotonic()
    summary = build_historical(GENERATED / tag)
    dump(ROOT / 'MAIN.json', summary)
    clock('complete audit checkpoint', seconds=time.monotonic()-start, pairs=summary['pairs']['pairs'], toys=len(summary['oracles']))


def rebuild(tag, reference):
    clock('before full empty reconstruction')
    verify_freeze()
    start = time.monotonic()
    out = GENERATED / tag
    build_historical(out)
    checks = {'historical': compare_outputs(out, GENERATED / reference)}
    # Complete artificial route too: no retained generated data needed for construction.
    artificial = GENERATED / (tag+'_artificial')
    build_artificial(artificial)
    devref = json.loads((ROOT / 'PROTOCOL.json').read_text())['development_tag']+'_a'
    checks['artificial'] = compare_outputs(artificial, GENERATED / devref)
    checks['seconds'] = time.monotonic()-start
    checks['input_reauthenticated'] = True
    checks['frozen_code_verified'] = True
    dump(ROOT / 'REBUILD.json', checks)
    clock('full reconstruction checkpoint', **checks)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['development', 'freeze', 'pilot', 'main', 'rebuild'])
    p.add_argument('tag', nargs='?', default='development428')
    p.add_argument('--reference', default='main428')
    a = p.parse_args()
    assert a.tag.isalnum() or all(c.isalnum() or c == '_' for c in a.tag)
    if a.mode == 'development':
        development(a.tag)
    elif a.mode == 'freeze':
        freeze()
    elif a.mode == 'pilot':
        pilot(a.tag)
    elif a.mode == 'main':
        main_run(a.tag)
    elif a.mode == 'rebuild':
        rebuild(a.tag, a.reference)
