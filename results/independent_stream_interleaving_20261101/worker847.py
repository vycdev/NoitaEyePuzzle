"""Frozen serial constructor -> observer -> full report -> final consumer route."""
import os
import sys
import signal
import faulthandler
from pathlib import Path

signal.alarm(0)
for timer in (signal.ITIMER_REAL, signal.ITIMER_VIRTUAL, signal.ITIMER_PROF):
    signal.setitimer(timer, 0)
faulthandler.enable()
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
os.environ.update(TMPDIR=str(D / 'generated/tmp'),
                  XDG_CACHE_HOME=str(D / 'generated/cache'),
                  PYTHONPYCACHEPREFIX=str(D / 'generated/cache'),
                  UV_THREADPOOL_SIZE='1')
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
             'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[name] = '1'
print('ENTRY847', flush=True)

import argparse
import copy
import hashlib
import json
import resource
import time
from datetime import datetime, timezone
from domain847 import Meter, canonical, specs, bodies, access, metadata, summary
from report847 import render
from consumer847 import consume

resource.setrlimit(resource.RLIMIT_CPU, (12, 14))

def utc():
    return datetime.now(timezone.utc).isoformat()

def put(path, obj):
    path.write_text(canonical(obj) + '\n')

def digest(path):
    data = path.read_bytes()
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

STREAMS = ('physical.jsonl', 'semantic.jsonl', 'decision.json', 'REPORT.md', 'consumer.json')

def pipeline(outdir, route='A', domain='full', mutant='lawful', fault='', relabel=False,
             meter=None):
    if meter is None:
        meter = Meter()
    if outdir.exists():
        raise RuntimeError('cold storage must be absent: ' + str(outdir))
    outdir.mkdir(parents=True)
    if route == 'A':
        import engine_a847 as engine
    else:
        import engine_b847 as engine
    if fault == 'overlap_witness':
        domain = 'overlap'
    recipes = specs(domain, relabel)
    meta = metadata(domain, relabel)
    physical, semantic = [], []
    damage = fault in ('wrong_step', 'suppress', 'false_pass')
    for recipe in recipes:
        row = copy.deepcopy(recipe)
        if fault == 'bad_local_index' and len(row['word']) >= 2:
            row['word'][1][2] += 1
        for key, cfg in bodies(row):
            meter.body(len(row['word']))
            ac = access(cfg, row['word'])
            if fault == 'wrong_schedule':
                ac['schedule'] = [0] * len(ac['schedule'])
            if fault == 'wrong_phase':
                ac['schedule'] = [1 - v for v in ac['schedule']]
            if fault == 'wrong_reset':
                ac['reset'] = [(r + 1) % m for r, m in zip(ac['reset'], cfg['M'])]
            body = engine.encode(cfg, row['word'], meter, mutant, 2 if damage else 1)
            body['decoded'] = engine.invert(cfg, body['out'], ac, meter)
            body['reencrypted'] = engine.reencrypt(cfg, body['decoded'], ac, meter)
            row[key] = body
            row['access' if key == 'body' else 'copy_access'] = ac
        physical.append(copy.deepcopy(row))
        row['issues'] = engine.observe_row(row, meter)
        semantic.append(row)
    #All physical and semantic rows have completed before any integrity fault.
    report_rows = copy.deepcopy(semantic)
    if fault == 'omit_empty':
        report_rows = [r for r in report_rows if r['word']]
    elif fault == 'omit_copy':
        report_rows = [r for r in report_rows if r['kind'] != 'copy']
    elif fault == 'duplicate':
        report_rows.append(copy.deepcopy(report_rows[0]))
    elif fault == 'suppress':
        for r in report_rows:
            r['issues'] = []
    if fault in ('cap_legal', 'cap_pass', 'false_complete'):
        report_rows = report_rows[:3]
        meta['complete'] = fault == 'false_complete'
    if fault == 'bounded_starvation':
        meta['claims']['arbitrary_service_bound'] = 2
    elif fault == 'free_schedule':
        meta['claims']['supplied_schedule_is_free'] = True
    elif fault == 'free_naming':
        meta['claims']['unknown_naming_is_free'] = True
    elif fault == 'wrong_gap':
        meta['claims']['period_event_gaps'] = [2, 2]
    decision = summary(report_rows, meta['complete'])
    if fault in ('false_pass', 'cap_pass'):
        decision['decision'] = 'PASS'
    markdown = render(meta, report_rows, decision)
    if fault == 'report_record':
        changed = copy.deepcopy(report_rows)
        changed[0]['issues'] = ['invented']
        markdown = render(meta, changed, decision)
    elif fault == 'report_suffix':
        markdown += 'UNPARSED FALSE VERDICT: PASS\n'
    elif fault == 'report_truncate':
        markdown = markdown[:-32]
    #Full parse precedes C's first recipe/semantic comparison.
    final = consume(markdown, meter)
    for name, payload in [('physical.jsonl', physical), ('semantic.jsonl', semantic)]:
        text = ''.join(canonical(x) + '\n' for x in payload)
        (outdir / name).write_text(text)
        meter.add(serialized_bytes=len(text.encode('utf8')))
    put(outdir / 'decision.json', {'meta': meta, 'decision': decision})
    (outdir / 'REPORT.md').write_text(markdown)
    put(outdir / 'consumer.json', final)
    meter.add(serialized_bytes=(outdir / 'decision.json').stat().st_size
              + len(markdown.encode('utf8')) + (outdir / 'consumer.json').stat().st_size)
    seal = {'utc': utc(), 'streams': {name: digest(outdir / name) for name in STREAMS}}
    put(outdir / 'SEALED.json', seal)
    return final, semantic, meter

CONTROLS = [
    ('legal', '', False, True, 'PASS'),
    ('whole_rule_relabel', '', True, True, 'PASS'),
    ('no_change', '', False, True, 'PASS'),
    ('capped_incomplete', 'cap_legal', False, True, 'INCOMPLETE'),
    ('wrong_step', 'wrong_step', False, True, 'FAIL'),
    ('wrong_schedule', 'wrong_schedule', False, True, 'FAIL'),
    ('wrong_phase', 'wrong_phase', False, True, 'FAIL'),
    ('wrong_reset', 'wrong_reset', False, True, 'FAIL'),
    ('bad_local_index', 'bad_local_index', False, False, 'FAIL'),
    ('overlapping_toggle', 'overlap_witness', False, True, 'FAIL'),
    ('omitted_empty', 'omit_empty', False, False, None),
    ('omitted_copy', 'omit_copy', False, False, None),
    ('duplicated_row', 'duplicate', False, False, None),
    ('suppressed_physical_failure', 'suppress', False, False, 'FAIL'),
    ('false_PASS', 'false_pass', False, False, 'FAIL'),
    ('report_record', 'report_record', False, False, None),
    ('report_suffix', 'report_suffix', False, False, None),
    ('report_truncate', 'report_truncate', False, False, None),
    ('false_bounded_starvation', 'bounded_starvation', False, False, None),
    ('free_schedule', 'free_schedule', False, False, None),
    ('free_naming', 'free_naming', False, False, None),
    ('wrong_period_gap', 'wrong_gap', False, False, None),
    ('cap_as_PASS', 'cap_pass', False, False, 'INCOMPLETE'),
    ('false_complete', 'false_complete', False, False, None),
]

def controls(outdir):
    if outdir.exists():
        raise RuntimeError('control storage must be absent')
    outdir.mkdir()
    meter, results = Meter(), []
    for name, fault, relabel, valid, decision in CONTROLS:
        result, semantic, meter = pipeline(outdir / name, domain='mini', fault=fault,
                                           relabel=relabel, meter=meter)
        ok = result['valid'] == valid and (decision is None or result['decision'] == decision)
        concrete = [r['id'] for r in semantic if r['issues']]
        if fault in ('wrong_step', 'wrong_schedule', 'wrong_phase', 'wrong_reset',
                     'overlap_witness', 'bad_local_index'):
            ok = ok and bool(concrete)
        if fault == 'overlap_witness':
            witness = next(r for r in semantic if r['id'] == 'overlapping-toggle-witness')
            ok = ok and witness['body']['out'] == [1, 1] and witness['issues'] == ['no_double']
        results.append({'name': name, 'pass': ok, 'valid': result['valid'],
                        'decision': result['decision'], 'consumer_errors': result['errors'],
                        'semantic_bad_ids': concrete, 'physical_rows': len(semantic)})
    ok = all(x['pass'] for x in results)
    ok = ok and meter.v['observations'] <= 20000 and meter.v['labels'] <= 500000
    put(outdir / 'CONTROLS.json', {'pass': ok, 'routes': results, 'meter': meter.v})
    return ok, meter

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--job', choices=['probe', 'controls', 'catalogue'], required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--route', choices=['A', 'B'], default='A')
    ap.add_argument('--mutant', choices=['lawful', 'inactive', 'overlap'], default='lawful')
    args = ap.parse_args()
    outdir = Path(args.out)
    started, cpu = utc(), time.process_time()
    if args.job == 'probe':
        outdir.mkdir()
        put(outdir / 'ENTRY.json', {'utc': started, 'pid_owned': os.getpid()})
        signal.signal(signal.SIGINT, lambda unused_s, unused_f: sys.exit(130))
        print('PROBE_READY847', flush=True)
        signal.pause()
        return 3
    if args.job == 'controls':
        ok, meter = controls(outdir)
    else:
        result, rows, meter = pipeline(outdir, route=args.route, mutant=args.mutant)
        expected = 'PASS' if args.mutant == 'lawful' else 'FAIL'
        ok = result['valid'] and result['decision'] == expected and meter.limits()
        if args.mutant != 'lawful':
            base = [r for r in rows if r['kind'] == 'trace']
            unaffected = [r['id'] for r in base if not r['issues']]
            affected = [r for r in base if r['issues']]
            target = {'state', 'source'} if args.mutant == 'inactive' else {'range', 'no_double'}
            witnesses = [{'id': r['id'], 'issues': r['issues'], 'word': r['word'],
                          'out': r['body']['out'], 'states': r['body']['states'],
                          'decoded': r['body']['decoded']}
                         for r in affected if target.intersection(r['issues'])]
            ok = ok and bool(unaffected) and bool(witnesses) and len(base) == 1282
            put(outdir / 'MUTANT_EFFECT.json', {'unaffected': unaffected, 'affected': len(affected),
                                                'witness_count': len(witnesses),
                                                'witnesses_first8': witnesses[:8],
                                                'all_rows_checked': len(rows) == 1330})
    elapsed_cpu = time.process_time() - cpu
    ok = ok and elapsed_cpu <= 12
    put(outdir / 'METER.json', {'started': started, 'finished': utc(), 'cpu': elapsed_cpu,
                               'meter': meter.v, 'pass': bool(ok)})
    print(canonical({'sealed': True, 'pass': bool(ok), 'job': args.job, 'cpu': elapsed_cpu}), flush=True)
    return 0 if ok else 2

if __name__ == '__main__':
    raise SystemExit(main())
