"""Step444 complete corrected controller. One sequential computational worker.

Path plumbing/manifest comparison is adapted from completed428; new original-H
contract, metadata separation, exporter controls and independent toy oracle are
frozen here before the historical pilot. No import/execute of step428 oracle.
"""
import os
for _name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
              'NUMEXPR_NUM_THREADS', 'MKL_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[_name] = '1'
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'

import argparse
import copy
import datetime as dt
import json
import platform
import shutil
import subprocess
import sys
import time
import traceback
from collections import Counter
from pathlib import Path

import numpy as np

from construction import menu, window
from contract import check, described_span, h_metadata
from inputs import ROOT, blob, dump, export, project
from interpreter import CapError, OPEN, RNG, TraceError, replay, validate
from reporting import report
from tiny_oracle import analyze, sensitivity

START = dt.datetime(2026, 10, 30, 3, 7, 42, tzinfo=dt.timezone.utc)
CAP, RESERVE = 14400, 1200
GENERATED = ROOT/'generated'
DEFAULT = {'N': 83, 'OPEN': OPEN, 'steps': 2048, 'cap': 100000}
CODE = ['audit.py', 'inputs.py', 'interpreter.py', 'trace.cjs', 'block_null.cjs', 'encoders.cjs',
        'construction.py', 'contract.py', 'tiny_oracle.py', 'direct_enumerator.py', 'reporting.py', 'reconstruct.py',
        'PROTOCOL.json', 'SOURCE_PINS.json', 'ATTRIBUTION.json', 'IMPORTS_BEFORE_SOURCE.json']


def clock(stage, research=False, **details):
    now = dt.datetime.now(dt.timezone.utc)
    elapsed = (now-START).total_seconds()
    row = {'stage': stage, 'utc': now.isoformat(), 'charged_awake_seconds': elapsed,
           'remaining_seconds': CAP-elapsed, **details}
    with (ROOT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row, sort_keys=True)+'\n')
    print(json.dumps(row), flush=True)
    assert elapsed < CAP, 'four-hour charged-awake cap'
    if research:
        assert elapsed < CAP-RESERVE, '1200-second delivery reserve'
    return CAP-elapsed


def fresh(path):
    assert not path.exists(), 'destination must be empty: '+str(path)
    path.mkdir(parents=True)


def first_difference(a, b, path='$'):
    if type(a) != type(b):
        return {'path': path, 'expected_type': type(a).__name__, 'actual_type': type(b).__name__}
    if isinstance(a, dict):
        if a.keys() != b.keys():
            return {'path': path, 'expected_keys': sorted(a), 'actual_keys': sorted(b)}
        for k in sorted(a):
            d = first_difference(a[k], b[k], path+'.'+k)
            if d:
                return d
    elif isinstance(a, list):
        if len(a) != len(b):
            return {'path': path, 'expected_length': len(a), 'actual_length': len(b)}
        for i, (x, y) in enumerate(zip(a, b)):
            d = first_difference(x, y, path+f'[{i}]')
            if d:
                return d
    elif a != b:
        return {'path': path, 'expected': a, 'actual': b}
    return None


def equal(a, b, label):
    d = first_difference(a, b)
    assert d is None, label+': '+json.dumps(d, sort_keys=True)


def js_jobs(out, jobs, prefix=''):
    dump(out/(prefix+'jobs.json'), jobs)
    subprocess.run(['node', str(ROOT/'trace.cjs'), str(out/(prefix+'jobs.json')), str(out/(prefix+'traces.jsonl'))],
                   check=True, env=os.environ)
    traces = [json.loads(line) for line in (out/(prefix+'traces.jsonl')).read_text().splitlines()]
    assert len(traces) == len(jobs)
    return traces


def replay_job(job, trace):
    equal({k: job['packet'][k] for k in ('trial', 'id')}, trace['identity'], 'trace identity')
    equal(job.get('config'), trace['config'], 'trace config')
    c = job.get('config') or DEFAULT
    try:
        result, stats = replay(job['packet'], trace['trace'], job.get('config'))
    except CapError as error:
        equal(None, trace['result'], 'cap result')
        equal(str(error), trace['error'], 'cap exception')
        return {'status': 'CAP', 'cap_status': 'EXHAUSTED', **error.details}
    equal(None, trace['error'], 'unexpected JS error')
    equal(result, trace['result'], 'independent Python vs pinned JS')
    validate(job['packet'], result, job.get('config'))
    invariants = check(job['packet'], result, c)
    assert sum(stats['proposal_categories'].values()) == c['steps']
    return {'status': 'MATCH', 'cap_status': 'NOT_HIT', **stats, **invariants}


def manifest(out, names):
    dump(out/'science_manifest.json', {n: blob(out/n) for n in sorted(names)})


def check_manifest(out):
    m = json.loads((out/'science_manifest.json').read_text())
    for n, pin in m.items():
        equal(pin, blob(out/n), 'manifest '+n)
    return m


def compare_outputs(a, b):
    ma, mb = check_manifest(a), check_manifest(b)
    equal(sorted(ma), sorted(mb), 'scientific product set')
    for n in sorted(ma):
        assert (a/n).read_bytes() == (b/n).read_bytes(), 'semantic rebuild mismatch: '+n
    return {'files': len(ma), 'byte_differences': 0, 'checked': sorted(ma)}


def seal(out, names):
    dump(out/'measurement_seal.json', {'files': {n: blob(out/n) for n in sorted(names)},
                                     'rule': 'all pair measurements sealed before final reductions'})


def reduce_pairs(receipts, requested, witness=None):
    matched = [r for r in receipts if r['status'] == 'MATCH']
    return {'status': 'MATCH' if len(matched) == requested else 'STOPPED', 'pairs': len(matched), 'requested_pairs': requested,
            'languages': {l: sum(r['language'] == l for r in matched) for l in sorted({r['language'] for r in receipts})},
            'differences': int(witness is not None), 'invariant_failures': int(witness is not None and witness.get('kind') == 'INVARIANT'),
            'trace_calls': sum(r['calls'] for r in receipts),
            'proposal_decisions': sum(r.get('receipt', r).get('proposals', 0) for r in receipts),
            'accepted': sum(r.get('receipt', r).get('accepted', 0) for r in receipts),
            'caps': sum(r['status'] == 'CAP' for r in receipts),
            'H_unequal_pairs': sum(not r['H_metadata']['equal'] for r in matched),
            'H_common_changed_arrow_lists': sum(r['H_metadata']['common_changed_arrows'] for r in matched),
            'H_original_only_geometries': sum(r['H_metadata']['original_only_geometries'] for r in matched),
            'H_saved_only_geometries': sum(r['H_metadata']['saved_null_only_geometries'] for r in matched),
            'first_witness': witness}


def audit_pairs(out, pairs, configs=None, serialized_trace_override=None):
    jobs = []
    for p in pairs:
        j = {'packet': p['original']}
        if configs is not None:
            config = configs[p['original']['trial']]
            if config is not None:
                j['config'] = config
        jobs.append(j)
    if serialized_trace_override is None:
        traces = js_jobs(out, jobs)
    else:
        # Development-only corruption instrument: an already emitted pinned-JS
        # trace is mutated on disk, then passed to the same independent comparator.
        dump(out/'jobs.json', jobs)
        shutil.copyfile(serialized_trace_override, out/'traces.jsonl')
        traces = [json.loads(line) for line in (out/'traces.jsonl').read_text().splitlines()]
        assert len(traces) == len(jobs)
    receipts, timings = [], []
    for p, job, trace in zip(pairs, jobs, traces):
        t0 = time.monotonic()
        original, saved = p['original'], p['null']
        identity = {k: original[k] for k in ('trial', 'id', 'language')}
        witness = None
        try:
            row = replay_job(job, trace)
            if row['status'] == 'CAP':
                row.update(identity)
                receipts.append(row)
                raise AssertionError('saved successful output but independent path hit cap')
            expected = {'S': saved['S'], 'null_receipt': saved['null_receipt']}
            equal(expected, trace['result'], 'saved S/P/all receipt fields')
            config = job.get('config') or DEFAULT
            output_invariants = check(original, expected, config)
            original_invariants = check(original, {'S': original['S'], 'null_receipt': {'P': list(range(config['N']))}}, config)
            row.update(identity)
            row.update(receipt=expected['null_receipt'], original_invariants=original_invariants['checks'],
                       saved_invariants=output_invariants['checks'], H_metadata=h_metadata(original['H'], saved['H']),
                       saved_S_match=True, saved_P_match=True, all_saved_receipt_fields_match=True,
                       construction_H='original.H only', independent_partial_proposals_checked=True)
            receipts.append(row)
        except Exception as error:
            witness = {'identity': identity, 'kind': 'PATH_OR_INVARIANT', 'exception': type(error).__name__,
                       'message': str(error), 'completed_pairs': sum(r['status'] == 'MATCH' for r in receipts)}
            dump(out/'FIRST_WITNESS.json', witness)
            dump(out/'pair_receipts.json', receipts)
            seal(out, ['pair_receipts.json', 'pairs.jsonl', 'jobs.json', 'traces.jsonl'])
            partial = {'pairs': reduce_pairs(receipts, len(pairs), witness), 'oracles': []}
            dump(out/'summary.json', partial)
            (out/'report.md').write_text(report(partial))
            raise
        finally:
            timings.append(time.monotonic()-t0)
            # Durable checkpoint after every completed independent pair.
            dump(out/'pair_receipts.json', receipts)
    seal(out, ['pair_receipts.json', 'pairs.jsonl', 'jobs.json', 'traces.jsonl'])
    # Reduction occurs only after all per-pair measurements have been sealed.
    return reduce_pairs(receipts, len(pairs)), {'pair_seconds': timings}


def oracle_products(out):
    summaries, files = [], []
    t0 = time.monotonic()
    for carrier in menu():
        s, g, laws = analyze(carrier)
        for suffix, obj in [('summary', s), ('graph', g), ('laws', laws)]:
            n = carrier['name']+'_'+suffix+'.json'
            dump(out/n, obj)
            files.append(n)
        summaries.append(s)
    return summaries, files, time.monotonic()-t0


def artificial_jobs():
    jobs = []
    for c in menu():
        packet = {k: copy.deepcopy(c[k]) for k in ('trial', 'id', 'language', 'S', 'H')}
        packet['H'] = [described_span(packet['S'], h) for h in packet['H']]
        packet['control'] = False
        jobs.append({'packet': packet, 'config': {'N': c['N'], 'OPEN': c['OPEN'], 'steps': 16, 'cap': 128}})
    def from_carrier(index, trial, **config):
        c = menu()[index]
        packet = {k: copy.deepcopy(c[k]) for k in ('id', 'language', 'S', 'H')}
        packet.update(trial=trial, control=False)
        packet['H'] = [described_span(packet['S'], h) for h in packet['H']]
        return {'packet': packet, 'config': {'N': c['N'], 'OPEN': c['OPEN'], 'steps': 0, 'cap': 128, **config}}
    jobs.append(from_carrier(1, 444000010, cap=3, initialP=[1, 0, 2]))
    jobs.append(from_carrier(2, 444000011, initialP=[1, 2, 0]))
    jobs.append(from_carrier(0, 444000012, OPEN=[0]*3))
    # The ORIGINAL428 nine-body/N83 fixture, same bodies/span; new development identity.
    S = [[(7*t+11*i) % 83 for t in range(OPEN[i]+9)] for i in range(9)]
    H = [described_span(S, window(0, 1, 22, 22, 5))]
    jobs.append({'packet': {'trial': 444000013, 'id': 'K0', 'control': False,
                            'language': 'artificial', 'S': S, 'H': H}})
    # Select a positive-completion one-attempt failure on artificial seeds only.
    for trial in range(444000100, 444000132):
        r, pool = RNG(trial, 'K0'), [0, 0, 1, 2]
        for j in range(3, 0, -1):
            k = r.below(j+1)
            pool[j], pool[k] = pool[k], pool[j]
        if any(a == b for a, b in zip(pool, pool[1:])):
            jobs.append(from_carrier(0, trial, cap=1))
            break
    # An additional 1027-position artificial production-size carrier. Lengths are
    # already disclosed synthetic393 framing; values are this explicit formula.
    lengths = [98, 102, 117, 101, 136, 123, 118, 119, 113]
    S = [[(7*t+11*i) % 83 for t in range(length)] for i, length in enumerate(lengths)]
    jobs.append({'packet': {'trial': 444000014, 'id': 'K0', 'control': False,
                            'language': 'artificial', 'S': S,
                            'H': [described_span(S, window(0, 1, 22, 22, 5))]}})
    assert len(jobs) == 12 and all(j['packet']['trial'] >= 444000000 for j in jobs)
    return jobs


def serialized_negative_products(out, pairs, jobs, traces):
    """Corrupt serialized packets/traces, run the full exporter/comparator/report
    route, and preserve its precise stop witness for the empty rebuild check.
    """
    base = next(p for p in pairs if p['original']['trial'] == 444000011)
    full = next(p for p in pairs if p['original']['trial'] == 444000013)
    specs = []
    p = copy.deepcopy(base)
    P = p['null']['null_receipt']['P']
    p['null']['null_receipt']['P'] = [P.index(x) for x in range(3)]
    specs.append(('P_direction', p, jobs[7]['config'], None))
    p = copy.deepcopy(base)
    old, previous = p['null']['S'][2][-1], p['null']['S'][2][-2]
    p['null']['S'][2][-1] = next(x for x in range(3) if x not in (old, previous))
    specs.append(('histogram', p, jobs[7]['config'], None))
    p = copy.deepcopy(base)
    p['null']['null_receipt']['P'] = [0, 1, 2]
    specs.append(('block', p, jobs[7]['config'], None))
    p = copy.deepcopy(base)
    p['original']['H'][0]['arrows'] = [[2, 2]]
    specs.append(('original_arrows', p, jobs[7]['config'], None))
    p = copy.deepcopy(base)
    p['original']['H'] = copy.deepcopy(p['null']['H'])
    specs.append(('saved_H_substitution', p, jobs[7]['config'], None))
    specs.append(('opening_endpoint', copy.deepcopy(full), {**DEFAULT, 'OPEN': [x-1 for x in OPEN]}, None))
    for name, mutate in [('omitted_rng', lambda t: t[:1]+t[2:]), ('repeated_rng', lambda t: t[:1]+t)]:
        trace = copy.deepcopy(traces[9])
        trace['trace'] = mutate(trace['trace'])
        specs.append((name, copy.deepcopy(full), None, trace))
    verdicts, files = {}, []
    for name, pair, config, trace in specs:
        d = out/('negative_'+name)
        fresh(d)
        (d/'raw.jsonl').write_text(''.join(json.dumps(pair[arm])+'\n' for arm in ('original', 'null')))
        projected = project((d/'raw.jsonl').read_text().splitlines(), 1, True)
        (d/'pairs.jsonl').write_text(json.dumps(projected[0], separators=(',', ':'))+'\n')
        supplied = None
        if trace is not None:
            supplied = d/'supplied_trace.jsonl'
            supplied.write_text(json.dumps(trace)+'\n')
        rejected = reject(lambda: audit_pairs(d, projected, {pair['original']['trial']: config}, supplied))
        witness = json.loads((d/'FIRST_WITNESS.json').read_text())
        assert witness['completed_pairs'] == 0
        assert '0/1' in (d/'report.md').read_text() and 'STOPPED' in (d/'report.md').read_text()
        verdicts[name] = {'rejected_by_whole_serialized_route': rejected, 'first_witness': witness}
        files += [str(p.relative_to(out)) for p in sorted(d.rglob('*')) if p.is_file()]
    dump(out/'negative_control_verdicts.json', verdicts)
    return verdicts, files+['negative_control_verdicts.json']


def build_artificial(out):
    fresh(out)
    jobs = artificial_jobs()
    dump(out/'carriers.json', menu())
    first = js_jobs(out, jobs, 'fixture_')
    checks = [replay_job(j, t) for j, t in zip(jobs, first)]
    assert checks[6]['status'] == checks[10]['status'] == 'CAP'
    assert checks[6]['unvisited_bodies'] == 2 and checks[10]['unvisited_bodies'] == 2
    assert checks[7]['status'] == checks[9]['status'] == checks[11]['status'] == 'MATCH'
    # Serialize artificial original/null records, then use the production exporter
    # projection and the EXACT same pair comparison/invariant/report/rebuild route.
    raw, configs = [], {}
    for job, trace, result in zip(jobs, first, checks):
        if result['status'] != 'MATCH':
            continue
        source = job['packet']
        target = trace['result']
        H = [described_span(target['S'], h) for h in source['H']]
        # Explicit extra single-site metadata: no search or detector. It need not
        # coincide with an original H window and must never enter construction.
        H.append(described_span(target['S'], window(0, 1, 0, 0, 1)))
        null = {**source, 'id': 'K0_NULL', 'control': True, **target, 'H': H}
        raw += [json.dumps({**source, 'unexported_fixture_marker': 'discard this field'}), json.dumps(null)]
        configs[source['trial']] = job.get('config')
    (out/'fixture_raw.jsonl').write_text('\n'.join(raw)+'\n')
    pairs = project((out/'fixture_raw.jsonl').read_text().splitlines(), expected=len(raw)//2, artificial=True)
    assert all(set(p['original']) <= {'trial', 'id', 'control', 'language', 'S', 'H', 'null_receipt'} for p in pairs)
    (out/'pairs.jsonl').write_text(''.join(json.dumps(p, separators=(',', ':'))+'\n' for p in pairs))
    pair_summary, timings = audit_pairs(out, pairs, configs)
    assert pair_summary['H_unequal_pairs'] == len(pairs)
    direction = next(r for r in json.loads((out/'pair_receipts.json').read_text()) if r['trial'] == 444000011)
    assert direction['original_spans_with_changed_arrows'] > 0 and direction['H_metadata']['common_changed_arrows'] > 0
    negatives, negative_files = serialized_negative_products(out, pairs, jobs, first)
    summaries, files, toy_seconds = oracle_products(out)
    unknown, _, unknown_law = analyze(menu()[2], limit=1)
    assert unknown['packet_enumeration'] == 'UNKNOWN_PRODUCT_CAP' and unknown['distinct_packets'] is None
    assert unknown_law['stationary_exact'] == []
    dump(out/'unknown.json', unknown)
    dump(out/'fixture_comparisons.json', checks)
    sense = sensitivity(menu()[2])
    summary = {'pairs': pair_summary, 'oracles': summaries, 'sensitivity': sense,
               'artificial': {'jobs': len(jobs), 'pairs': len(pairs), 'caps': sum(r['status'] == 'CAP' for r in checks),
                              'cap_controls': {'no_completion': checks[6], 'positive_completion': checks[10]},
                              'product_unknown': unknown['packet_enumeration'],
                              'whole_serialized_negative_controls': len(negatives)}}
    dump(out/'summary.json', summary)
    (out/'report.md').write_text(report(summary))
    partial = reduce_pairs([], 64, {'kind': 'CONTROL', 'message': 'artificial deliberate stop'})
    (out/'stopped_control.md').write_text(report({'pairs': partial, 'oracles': []}))
    (out/'unknown_control.md').write_text(report({'oracles': [unknown]}))
    cap_partial = reduce_pairs([{**checks[6], 'language': 'artificial'}], 1,
                               {'kind': 'CAP', 'message': 'artificial no-completion cap'})
    (out/'cap_control.md').write_text(report({'pairs': cap_partial, 'oracles': []}))
    files += negative_files+['carriers.json', 'fixture_jobs.json', 'fixture_traces.jsonl', 'fixture_raw.jsonl', 'fixture_comparisons.json',
              'pairs.jsonl', 'jobs.json', 'traces.jsonl', 'pair_receipts.json', 'measurement_seal.json',
              'unknown.json', 'summary.json', 'report.md', 'stopped_control.md', 'unknown_control.md', 'cap_control.md']
    manifest(out, files)
    return {'jobs': jobs, 'traces': first, 'toy_seconds': toy_seconds, 'pair_timings': timings}


def reject(action):
    try:
        action()
    except (AssertionError, ValueError, KeyError, IndexError, TypeError):
        return True
    raise AssertionError('corruption escaped whole-route rejection')


def development(tag):
    clock('before complete artificial route', research=True)
    a, b = GENERATED/(tag+'_a'), GENERATED/(tag+'_empty')
    started = time.monotonic()
    built = build_artificial(a)
    clock('first complete artificial route checkpoint', research=True)
    rebuilt = build_artificial(b)
    checks = {'empty_rebuild': compare_outputs(a, b), 'all_required_routes_passed': False}
    jobs, traces = built['jobs'], built['traces']
    j, t = jobs[9], traces[9]
    for name, change in [('omitted_rng', lambda tr: tr[:1]+tr[2:]), ('repeated_rng', lambda tr: tr[:1]+tr)]:
        checks[name] = reject(lambda change=change: replay(j['packet'], change(copy.deepcopy(t['trace']))))
    altered = copy.deepcopy(t['trace'])
    altered[0][1] = (altered[0][1]+1) % altered[0][0]
    checks['changed_rng'] = reject(lambda: replay(j['packet'], altered))
    checks['opening_endpoint'] = reject(lambda: replay(j['packet'], t['trace'], {**DEFAULT, 'OPEN': [x-1 for x in OPEN]}))
    j, t = jobs[7], traces[7]
    wrong = copy.deepcopy(t['result'])
    P = wrong['null_receipt']['P']
    wrong['null_receipt']['P'] = [P.index(a) for a in range(3)]
    checks['P_direction'] = reject(lambda: check(j['packet'], wrong, j['config']))
    wrong_hist = copy.deepcopy(t['result'])
    old, previous = wrong_hist['S'][2][-1], wrong_hist['S'][2][-2]
    wrong_hist['S'][2][-1] = next(a for a in range(3) if a != old and a != previous)
    checks['histogram_corruption'] = reject(lambda: check(j['packet'], wrong_hist, j['config']))
    wrong_block = copy.deepcopy(t['result'])
    wrong_block['null_receipt']['P'] = [0, 1, 2]
    checks['block_corruption'] = reject(lambda: check(j['packet'], wrong_block, j['config']))
    wrong_original = copy.deepcopy(j['packet'])
    wrong_original['H'][0]['arrows'] = [[2, 2]]
    checks['original_arrows_corruption'] = reject(lambda: check(wrong_original, t['result'], j['config']))
    fixture_pairs = [json.loads(line) for line in (a/'pairs.jsonl').read_text().splitlines()]
    pair = next(p for p in fixture_pairs if p['original']['trial'] == 444000011)
    substituted = copy.deepcopy(pair['original'])
    substituted['H'] = pair['null']['H']
    checks['saved_H_cannot_replace_original'] = reject(lambda: check(substituted, t['result'], j['config']))
    checks['unequal_H_and_changed_arrows_pass_route'] = True
    checks['fixed_block_intersection'] = any(r['fixed_block_intersection_positions'] > 0
                                            for r in json.loads((a/'pair_receipts.json').read_text()))
    # Broken serialized pair identities must fail the actual exporter route.
    lines = (a/'fixture_raw.jsonl').read_text().splitlines()
    checks['missing_record_export'] = reject(lambda: project(lines[:-1], len(lines)//2, True))
    duplicate = lines.copy()
    duplicate[-1] = duplicate[0]
    checks['duplicate_record_export'] = reject(lambda: project(duplicate, len(lines)//2, True))
    # Rehashing deliberately wrong scientific values passes byte integrity but
    # must fail the SAME semantic reconstruction comparison used after main.
    for name in ['summary.json', 'report.md', 'positive_weight_variation_graph.json']:
        d = GENERATED/(tag+'_corrupt_'+name.replace('.', '_'))
        shutil.copytree(a, d)
        if name == 'summary.json':
            obj = json.loads((d/name).read_text())
            obj['oracles'][2]['annotated_count'] += 1
            dump(d/name, obj)
        elif name == 'report.md':
            text = (d/name).read_text()
            assert '5/9 TV' in text
            (d/name).write_text(text.replace('5/9 TV', '0/1 TV'))
        else:
            obj = json.loads((d/name).read_text())
            obj['ordered_proposal_counts'][0][1] += 1
            dump(d/name, obj)
        m = json.loads((d/'science_manifest.json').read_text())
        m[name] = blob(d/name)
        dump(d/'science_manifest.json', m)
        check_manifest(d)
        checks['rehashed_'+name] = reject(lambda d=d: compare_outputs(d, b))
    checks['sensitivity'] = sensitivity(menu()[2])
    checks['whole_serialized_negative_controls'] = json.loads((a/'negative_control_verdicts.json').read_text())
    # Check stopped/CAP report branch before pilot, without touching historical data.
    stopped = (a/'stopped_control.md').read_text()
    assert '0/64' in stopped and 'STOPPED' in stopped and 'First precise witness' in stopped
    checks['stopped_report_branch'] = True
    assert 'UNKNOWN_PRODUCT_CAP' in (a/'unknown_control.md').read_text()
    assert 'caps: 1' in (a/'cap_control.md').read_text()
    checks['UNKNOWN_report_branch'] = checks['CAP_report_branch'] = True
    checks['cap_branches'] = json.loads((a/'summary.json').read_text())['artificial']['cap_controls']
    checks['product_unknown_branch'] = json.loads((a/'unknown.json').read_text())['packet_enumeration']
    assert all(checks[k] for k in ('fixed_block_intersection', 'unequal_H_and_changed_arrows_pass_route'))
    checks.update(all_required_routes_passed=True, seconds=time.monotonic()-started,
                  six_toy_seconds=max(built['toy_seconds'], rebuilt['toy_seconds']),
                  artificial_only=True, new_development_namespace='444000000+')
    dump(ROOT/'DEVELOPMENT.json', checks)
    clock('complete development checkpoint', research=True, seconds=checks['seconds'], complete=True)


def freeze():
    clock('before corrected freeze', research=True)
    dev = json.loads((ROOT/'DEVELOPMENT.json').read_text())
    assert dev['all_required_routes_passed'] and dev['empty_rebuild']['byte_differences'] == 0
    assert not (ROOT/'FREEZE.json').exists()
    dump(ROOT/'FREEZE.json', {'before_pilot': True, 'new_protocol_not_resume428': True,
                              'code': {n: blob(ROOT/n) for n in CODE}, 'development': blob(ROOT/'DEVELOPMENT.json'),
                              'carriers': menu(), 'dependencies': {'python': sys.version, 'numpy': np.__version__,
                                'node': subprocess.check_output(['node', '--version'], text=True).strip(),
                                'platform': platform.platform()}, 'prior_exposures': json.loads((ROOT/'PROTOCOL.json').read_text())['prior_exposures']})
    clock('corrected freeze checkpoint', research=True)


def verify_freeze():
    f = json.loads((ROOT/'FREEZE.json').read_text())
    for n, pin in f['code'].items():
        equal(pin, blob(ROOT/n), 'frozen file '+n)
    equal(f['development'], blob(ROOT/'DEVELOPMENT.json'), 'frozen completed controls')
    equal(f['carriers'], menu(), 'frozen menu')


def forecast(pair_seconds, pilot_total, label):
    dev = json.loads((ROOT/'DEVELOPMENT.json').read_text())
    unit = pair_seconds/4
    # Redo all64 (including the four pilot pairs), all64 empty reconstruction,
    # plus4 pilot reconstruction. Two six-toy passes plus complete artificial
    # reconstruction/control allowance; serialization/reporting covered by dev
    # and two pilot totals. Double ALL remaining scientific work, reserve once.
    estimate = unit*(64+64+4) + 2*dev['six_toy_seconds'] + dev['seconds'] + 2*pilot_total
    doubled = 2*estimate+RESERVE
    available = CAP-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    return {'label': label, 'forecast_seconds': doubled, 'available_seconds': available,
            'formula': '2*[(pair_seconds/4)*132+2*six_toy_seconds+development_seconds+2*pilot_total]+1200',
            'pair_seconds': pair_seconds, 'pilot_total_seconds': pilot_total,
            'six_toy_seconds': dev['six_toy_seconds'], 'development_seconds': dev['seconds'],
            'gate': 'PASS' if doubled < available else 'STOP'}


def pilot(tag):
    clock('before historical four-pair pilot', research=True)
    verify_freeze()
    out = GENERATED/tag
    fresh(out)
    started = time.monotonic()
    pairs = export(out)
    selected = []
    for language in ('en', 'fi'):
        selected.extend([p for p in pairs if p['original']['language'] == language][:2])
    t0 = time.monotonic()
    stats, timing = audit_pairs(out, selected)
    seconds = time.monotonic()-t0
    s, g, law = analyze(menu()[1])
    for n, obj in [('pilot_oracle_summary.json', s), ('pilot_oracle_graph.json', g), ('pilot_oracle_laws.json', law)]:
        dump(out/n, obj)
    summary = {'pairs': stats, 'oracles': [s]}
    dump(out/'summary.json', summary)
    (out/'report.md').write_text(report(summary))
    manifest(out, ['pairs.jsonl', 'input.json', 'jobs.json', 'traces.jsonl', 'pair_receipts.json', 'measurement_seal.json',
                   'summary.json', 'report.md', 'pilot_oracle_summary.json', 'pilot_oracle_graph.json', 'pilot_oracle_laws.json'])
    total = time.monotonic()-started
    f = forecast(seconds, total, 'binding post-pilot doubled forecast')
    receipt = {'ids': [p['original']['trial'] for p in selected], 'pairs': stats,
               'independent_pair_timing': timing, 'pair_seconds': seconds, 'total_seconds': total,
               'forecast': f, 'correctness_gate': 'PASS', 'all_pre_pilot_controls': 'COMPLETE'}
    dump(ROOT/'PILOT.json', receipt)
    clock('historical pilot checkpoint', research=True, **receipt)
    assert f['gate'] == 'PASS', 'binding forecast does not fit'


def build_historical(out):
    fresh(out)
    pairs = export(out)
    stats, timings = audit_pairs(out, pairs)
    # Measurement seal is already written before these toy/report reductions.
    summaries, files, seconds = oracle_products(out)
    summary = {'pairs': stats, 'oracles': summaries, 'sensitivity': sensitivity(menu()[2])}
    dump(out/'summary.json', summary)
    (out/'report.md').write_text(report(summary))
    manifest(out, ['pairs.jsonl', 'input.json', 'jobs.json', 'traces.jsonl', 'pair_receipts.json', 'measurement_seal.json',
                   'summary.json', 'report.md']+files)
    return summary, {'pairs': timings, 'six_toy_seconds': seconds}


def main_run(tag):
    clock('before full64 corrected audit', research=True)
    verify_freeze()
    pilot_receipt = json.loads((ROOT/'PILOT.json').read_text())
    assert pilot_receipt['forecast']['gate'] == 'PASS'
    second = forecast(pilot_receipt['pair_seconds'], pilot_receipt['total_seconds'], 'second pre-main forecast')
    dump(ROOT/'FORECAST.json', second)
    assert second['gate'] == 'PASS'
    t0 = time.monotonic()
    summary, timing = build_historical(GENERATED/tag)
    dump(ROOT/'MAIN.json', summary)
    dump(ROOT/'MAIN_TIMING.json', {'seconds': time.monotonic()-t0, **timing})
    clock('full64 checkpoint', research=True, pairs=summary['pairs'], seconds=time.monotonic()-t0)


def rebuild(tag, reference):
    clock('before full empty reconstruction', research=True)
    verify_freeze()
    t0 = time.monotonic()
    out = GENERATED/tag
    build_historical(out)
    checks = {'historical': compare_outputs(out, GENERATED/reference)}
    art = GENERATED/(tag+'_artificial')
    build_artificial(art)
    devtag = json.loads((ROOT/'PROTOCOL.json').read_text())['development_tag']
    checks['artificial'] = compare_outputs(art, GENERATED/(devtag+'_a'))
    # Rebuild the four-pair pilot in its original selection order, as forecast.
    pilotout = GENERATED/(tag+'_pilot')
    fresh(pilotout)
    all_pairs = export(pilotout)
    selected = []
    for language in ('en', 'fi'):
        selected.extend([p for p in all_pairs if p['original']['language'] == language][:2])
    stats, _ = audit_pairs(pilotout, selected)
    s, g, laws = analyze(menu()[1])
    for n, value in [('pilot_oracle_summary.json', s), ('pilot_oracle_graph.json', g), ('pilot_oracle_laws.json', laws)]:
        dump(pilotout/n, value)
    summary = {'pairs': stats, 'oracles': [s]}
    dump(pilotout/'summary.json', summary)
    (pilotout/'report.md').write_text(report(summary))
    pilotref = GENERATED/'pilot444'
    manifest(pilotout, list(check_manifest(pilotref)))
    checks['pilot'] = compare_outputs(pilotout, pilotref)
    checks.update(input_reauthenticated=True, answer_free_export_repeated=True, all_frozen_code_verified=True,
                  retained_traces_needed=False, seconds=time.monotonic()-t0)
    dump(ROOT/'REBUILD.json', checks)
    clock('full empty reconstruction checkpoint', research=True, **checks)


def cli():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['development', 'freeze', 'pilot', 'main', 'rebuild'])
    parser.add_argument('tag', nargs='?', default='development444')
    parser.add_argument('--reference', default='main444')
    a = parser.parse_args()
    assert all(c.isalnum() or c == '_' for c in a.tag)
    try:
        {'development': lambda: development(a.tag), 'freeze': freeze, 'pilot': lambda: pilot(a.tag),
         'main': lambda: main_run(a.tag), 'rebuild': lambda: rebuild(a.tag, a.reference)}[a.mode]()
    except Exception as error:
        if a.mode in ('pilot', 'main', 'rebuild'):
            dump(ROOT/'STOP.json', {'status': 'STOPPED_NEW444_PROTOCOL', 'stage': a.mode, 'exception': type(error).__name__,
                                   'message': str(error), 'no_post_pilot_scientific_fix': True,
                                   'coverage_source': str(GENERATED/a.tag/'pair_receipts.json'),
                                   'rule': 'failure stops this protocol; 428 remains stopped; no resumed/regraded claim'})
        raise


if __name__ == '__main__':
    cli()
