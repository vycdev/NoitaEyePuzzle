print('ENTRY826_WORKER', flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os
import sys
from pathlib import Path
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'))
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
            'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'
import copy
import datetime
import hashlib
import json
import resource
import time
import cases826
import pipeline826 as pipe

PHASE_CALLS = 0


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def save(name, value):
    (D/name).write_bytes(pipe.canonical(value))


def evaluate(cases, module):
    global PHASE_CALLS
    PHASE_CALLS += sum(c['n'] for c in cases)
    rows = pipe.catalogue(cases, module)
    if len(cases) > 100:
        assert len(rows) == 5917 and sum(r['n'] for r in rows) == 22924
        assert len({r['id'] for r in rows}) == 5917
    if module.__name__ == 'model826':
        for row in rows:
            if len(row['word']) <= row['n']:
                assert module.short_phases(row['word'], row['n']) == row['feasible']
    return {'rows': rows, 'transport': pipe.transport(cases826.transport_cases(), module)}


def rejected(directory, expected):
    try:
        pipe.consume(directory, expected)
    except (AssertionError, ValueError, KeyError, TypeError) as error:
        return type(error).__name__+':'+str(error)
    raise AssertionError('SUPPRESSED_DISAGREEMENT:'+str(directory))


def run_controls():
    import model826 as primary
    import oracle826 as oracle
    literals = cases826.literal_cases()+[
        {'id': 'LATER_FRAME_FREE_PREFIX', 'n': 83, 'word': [0, 1, 0, 1, 0]},
        {'id': 'EMPTY', 'n': 3, 'word': []}]
    baseline = evaluate(literals, primary)
    independent = evaluate(literals, oracle)
    assert baseline == independent
    root = D/'generated/controls'
    root.mkdir(exist_ok=False)
    pipe.write_chain(root/'baseline', baseline)
    pipe.consume(root/'baseline', independent)
    receipts = []
    def mutation(name, edit=None, report_edit=None, decision_edit=None):
        obj = copy.deepcopy(baseline)
        if edit:
            edit(obj)
        target = root/name
        pipe.write_chain(target, obj)
        if decision_edit:
            d = json.loads((target/'DECISION.json').read_bytes())
            decision_edit(d)
            (target/'DECISION.json').write_bytes(pipe.canonical(d))
            (target/'REPORT.md').write_bytes(pipe.render(d))
        if report_edit:
            r = pipe.parse((target/'REPORT.md').read_bytes())
            report_edit(r)
            (target/'REPORT.md').write_bytes(pipe.render(r))
        # Rehash mutations: controls must detect semantics, not merely stale seals.
        pipe.reseal(target)
        caught = rejected(target, independent)
        receipts.append({'name': name, 'result': 'DETECTED', 'reason': caught})
    def false_phase(obj, name, phase):
        row = next(r for r in obj['rows'] if r['id'] == name)
        assert not row['phases'][phase]['ok']
        row['phases'][phase]['ok'] = True
        row['feasible'].append(phase)
        row['feasible'].sort()
    mutation('repeated_label_inside_frame', lambda o: false_phase(o, 'REPEAT_IN_FRAME', 0))
    mutation('inconsistent_phases_across_subwindows', lambda o: false_phase(o, 'INCONSISTENT_PHASES', 1))
    mutation('multiplicity_over_two_one_boundary', lambda o: false_phase(o, 'MULTIPLICITY_THREE', 2))
    mutation('wrong_endpoint_cut', lambda o: false_phase(o, 'ENDPOINT_CUT', 0))
    def weak_endpoint(o):
        row = next(r for r in o['rows'] if r['id'] == 'ENDPOINT_CUT')
        assert row['phases'][1]['ok']
        row['phases'][1]['ok'] = False
        row['feasible'].remove(1)
    mutation('weak_endpoint_wrongly_excluded', weak_endpoint)
    def reset_confusion(o):
        r = next(r for r in o['rows'] if r['id'] == 'RESET_VS_PHASE')
        assert 0 not in r['feasible'] and r['feasible']
        r['reset_aligned_claim'] = True
    mutation('reset_confused_with_arbitrary', reset_confusion)
    mutation('missing_boundary_no_double', lambda o: false_phase(o, 'BOUNDARY_NO_DOUBLE', 0))
    mutation('impossible_partial_completion', lambda o: false_phase(o, 'IMPOSSIBLE_PARTIAL', 1))
    mutation('impossible_later_frame_free_prefix', lambda o: false_phase(o, 'LATER_FRAME_FREE_PREFIX', 81))
    def invalid_guard(o):
        r = next(r for r in o['rows'] if r['id'] == 'LEGAL_NO_CHANGE')
        r['phases'][0]['certificate']['left'][-1] = r['phases'][0]['certificate']['core'][0]
    mutation('invalid_external_guard', invalid_guard)
    def unaligned(o):
        t = next(t for t in o['transport'] if t['id'] == 'T3_UNALIGNED')
        t['kind'] = 'aligned_same'
        t['mapping'] = list(range(3))
    mutation('unaligned_bits_called_frames', unaligned)
    mutation('invalid_global_relabelling', lambda o: o['transport'][0].update(mapping=[0, 0, 2]))
    def drop_phase(o):
        r = o['rows'][0]
        assert not r['phases'][0]['ok']
        r['phases'].pop(0)
    mutation('dropped_rejected_word_phase', drop_phase)
    mutation('dropped_rejected_word', lambda o: o['rows'].pop(0))
    mutation('capped_oracle', lambda o: o['rows'][0].update(status='UNKNOWN_CAPPED'))
    mutation('suppressed_disagreement', lambda o: false_phase(o, 'REPEAT_IN_FRAME', 0),
             decision_edit=lambda d: d.update(status='PHASE_CRITERION_COMPLETE'))
    mutation('altered_final_count', decision_edit=lambda d: d.update(phase_checks=d['phase_checks']+1))
    mutation('altered_report_count', report_edit=lambda d: d.update(rows=d['rows']+1))
    mutation('omitted_report_case', report_edit=lambda d: d['case_list'].pop())
    mutation('altered_report_case', report_edit=lambda d: d['case_list'][0].__setitem__(1, '0'*64))
    mutation('altered_report_decision', report_edit=lambda d: d.update(status='PROOF_PARTIAL'))
    mutation('duplicate_case', lambda o: o['rows'].append(copy.deepcopy(o['rows'][0])))
    def bad_witness(o):
        r = next(r for r in o['rows'] if r['id'] == 'LEGAL_NO_CHANGE')
        r['phases'][0]['certificate']['core'][0] = 2
    mutation('bad_physical_extension', bad_witness)
    # Legal relabelling changes labels/witnesses, but remains a legal fragment.
    nochange = [{'id': 'NO_CHANGE', 'n': 3, 'word': [2, 1, 0, 2, 1, 0]}]
    aa, bb = evaluate(nochange, primary), evaluate(nochange, oracle)
    pipe.write_chain(root/'legal_no_change', aa)
    pipe.consume(root/'legal_no_change', bb)
    assert all(p['ok'] for p in aa['rows'][0]['phases'])
    receipts.append({'name': 'legal_global_rename', 'result': 'NO_CHANGE'})
    original = next(r for r in independent['rows'] if r['id'] == 'REPEAT_IN_FRAME')
    p = next(p for p in original['phases'] if p['ok'])
    extension = p['certificate']['core']
    assert extension[p['s']:p['s']+len(original['word'])] == original['word']
    edge = [{'id': 'EDGE_EXTENSION', 'n': 3, 'word': extension}]
    aa, bb = evaluate(edge, primary), evaluate(edge, oracle)
    pipe.write_chain(root/'legitimate_edge_extension', aa)
    pipe.consume(root/'legitimate_edge_extension', bb)
    assert aa['rows'][0]['phases'][0]['ok']
    receipts.append({'name': 'legitimate_edge_frame_extension', 'result': 'NO_CHANGE'})
    # Instrumented prohibition, never execute a factorial candidate generator.
    bound_receipts = []
    for action in ('place', 'candidate_search'):
        meter = oracle.Meter(83, 5, 2)
        try:
            getattr(meter, action)()
        except AssertionError as error:
            bound_receipts.append({'action': action, 'result': 'DETECTED', 'reason': str(error)})
        else:
            raise AssertionError('BOUND_GUARD_WEAK')
    global PHASE_CALLS
    PHASE_CALLS += 1
    pathological = oracle.phase([0, 1, 0, 1, 0], 83, 81)
    assert not pathological['ok'] and pathological['certificate']['sites'] == [2, 4]
    assert oracle.LAST['operations'] == 341 and oracle.LAST['placements'] == 0
    assert oracle.LAST['bound'] == 8460
    save('OPERATION_CONTROL.json', {'status': 'PASS', 'faults': bound_receipts,
         'native_phase81': oracle.LAST, 'certificate': pathological,
         'candidate_permutations_enumerated': 0})
    save('CONTROLS.json', {'utc': utc(), 'status': 'PASS', 'controls': receipts,
                          'phase_calls': PHASE_CALLS, 'repair_count': 0,
                          'route': 'literal->recognition/extension->PF->rows->decision->report->parser->independent consumer'})


def compare(label, pilot=False):
    a, b = D/'generated'/f'{label}_a', D/'generated'/f'{label}_b'
    expected = json.loads((b/'SEMANTIC.json').read_bytes())
    checks = [pipe.consume(a, expected), pipe.consume(b, expected)]
    files = []
    for name in ('SEMANTIC.json', 'DECISION.json', 'REPORT.md'):
        x, y = (a/name).read_bytes(), (b/name).read_bytes()
        assert x == y
        files.append({'name': name, 'bytes': len(x), 'sha256': hashlib.sha256(x).hexdigest()})
    sensitivity = []
    if pilot:
        root = D/'generated/pilot_claims'
        root.mkdir(exist_ok=False)
        for name in ('false_phase_completeness', 'false_transport', 'omitted_report', 'altered_report'):
            obj = copy.deepcopy(expected)
            if name == 'false_phase_completeness':
                row = next(r for r in obj['rows'] if r['n'] == 3 and not r['feasible'])
                # False universal claim: every no-double word has a feasible phase.
                row['feasible'] = list(range(3))
            if name == 'false_transport':
                next(t for t in obj['transport'] if t['id'] == 'T3_UNALIGNED')['mapping'] = [0, 1, 2]
            target = root/name
            pipe.write_chain(target, obj)
            if name in ('omitted_report', 'altered_report'):
                report = pipe.parse((target/'REPORT.md').read_bytes())
                if name == 'omitted_report':
                    report['case_list'].pop()
                else:
                    report['case_list'][0][1] = 'f'*64
                (target/'REPORT.md').write_bytes(pipe.render(report))
            pipe.reseal(target)
            sensitivity.append({'name': name, 'result': 'DETECTED', 'reason': rejected(target, expected)})
    result = {'utc': utc(), 'status': 'PASS', 'consumers': checks, 'files': files,
              'sensitivity': sensitivity, 'phase_calls': PHASE_CALLS,
              'oracle_sealed_before_primary_comparison': True}
    save('PILOT.json' if pilot else 'REBUILD.json', result)
    if not pilot:
        decision = json.loads((a/'DECISION.json').read_bytes())
        summary = {k: v for k, v in decision.items() if k not in ('case_list', 'transport_list')}
        native = [r for r in expected['rows'] if r['n'] == 83]
        summary['native_feasible_phases'] = {r['id']: r['feasible'] for r in native}
        summary['transport_cases'] = [{k: t[k] for k in ('id', 'n', 'kind', 'mapping', 'k', 'reencrypt')}
                                      for t in expected['transport']]
        save('SCIENCE_FINAL.json', summary)


def budget():
    records = [json.loads(line) for line in (D/'generated/RUNTIME.jsonl').read_text().splitlines()]
    used = sum(r['inclusive_cpu_s'] for r in records)
    launches = sum(len(r['owned']) for r in records)
    pilot = sum(r['inclusive_cpu_s'] for r in records if r['label'].startswith('pilot'))
    charged = 120+used+2*launches
    # Main is one complete primary + independent rebuild + consumer, same as pilot.
    # Include a WHOLE additional pilot-sized allowance plus30s administration.
    forecast = 2*(charged+2*pilot+30+2*4)
    phase_calls = 4*(22094+830)+1000
    pilot_wall = sum(sum(c['wall_s'] for c in r['owned']) for r in records if r['label'].startswith('pilot'))
    now = datetime.datetime.now(datetime.timezone.utc)
    cutoff = datetime.datetime.fromisoformat('2026-11-01T14:40:40+00:00')
    wall_ok = (cutoff-now).total_seconds() > 4*pilot_wall+60
    result = {'utc': utc(), 'status': 'PASS' if forecast < 600 and phase_calls <= 100000 and wall_ok else 'PILOT_TOO_SLOW',
              'measured_so_far': used, 'launches': launches, 'charged_so_far': charged,
              'whole_pilot_cpu': pilot, 'factor_two_cpu_forecast': forecast,
              'phase_call_bound': phase_calls, 'word_phase_bound': 100000,
              'pilot_wall_s': pilot_wall, 'factor_two_remaining_wall_s': 4*pilot_wall+60, 'wall_gate': wall_ok,
              'science_cutoff_utc': '2026-11-01T14:40:40Z', 'hard_deadline_utc': '2026-11-01T15:10:40Z'}
    save('BUDGET_GATE.json', result)
    assert result['status'] == 'PASS', result


def manifest():
    entries = []
    for p in sorted((D/'generated').rglob('*')):
        if p.is_file() and p.name != 'RUNTIME.jsonl':
            entries.append({'path': str(p.relative_to(D)), 'size': p.stat().st_size,
                            'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
    save('GENERATED_MANIFEST.json', {'files': entries, 'bulk_ignored': True})
    records = [json.loads(line) for line in (D/'generated/RUNTIME.jsonl').read_text().splitlines()]
    measured = sum(r['inclusive_cpu_s'] for r in records)
    children = sum(len(r['owned']) for r in records)
    save('RUNTIME_SUMMARY.json', {'utc': utc(), 'measured_inclusive_cpu_before_delivery': measured,
         'children_collected_before_delivery': children, 'all_collected': all(c['collected'] for r in records for c in r['owned']),
         'relaunches': sum(r['relaunches'] for r in records), 'preparation_delivery_allowance': 120,
         'charged_cpu_before_delivery_tail': measured+120+2*(children+1),
         'runtime_records': records})


def main():
    mode = sys.argv[1]
    if mode == 'interrupt':
        print('READY826_INTERRUPT', flush=True)
        signal.pause()
        return
    if mode == 'controls':
        run_controls()
    elif mode in ('a', 'b'):
        label = sys.argv[2]
        assert not (D/'generated'/f'{label}_{mode}').exists()
        if mode == 'a':
            import model826 as module
        else:
            import oracle826 as module
        obj = evaluate(list(cases826.cases()), module)
        pipe.write_chain(D/'generated'/f'{label}_{mode}', obj)
        save(f'generated/{label}_{mode}_stats.json', {'utc': utc(), 'phase_calls': PHASE_CALLS,
             'rows': len(obj['rows']), 'module': module.__name__, 'caps': 0, 'missing': 0,
             'operations': module.STATS, 'pipeline_operations': pipe.STATS})
    elif mode == 'compare':
        compare(sys.argv[2], sys.argv[2] == 'pilot')
    elif mode == 'budget':
        budget()
    elif mode == 'manifest':
        manifest()
    else:
        raise ValueError(mode)
    print(json.dumps({'mode': mode, 'utc': utc(), 'phase_calls': PHASE_CALLS,
                      'self_cpu': resource.getrusage(resource.RUSAGE_SELF).ru_utime+
                                  resource.getrusage(resource.RUSAGE_SELF).ru_stime}), flush=True)


if __name__ == '__main__':
    main()
