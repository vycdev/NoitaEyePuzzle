print('ENTRY822_DELIVERY', flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os
import sys
from pathlib import Path
D = Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'))
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
            'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'
import contextlib
import datetime
import hashlib
import io
import json
import resource
import runpy


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def write(name, data):
    (D/name).write_text(json.dumps(data, sort_keys=True, indent=2)+'\n')


def records(name):
    path = D/name
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def summary():
    runs = records('generated/RUNTIME.jsonl')
    admin = records('ADMIN_CPU.jsonl')
    used = sum(r['inclusive_cpu_s'] for r in runs)+sum(r['inclusive_cpu_s'] for r in admin)
    children = [c for r in runs for c in r['owned']]
    write('RUNTIME_SUMMARY.json', {'utc': utc(), 'status': 'PILOT_TOO_SLOW',
          'supervised_cpu_s': sum(r['inclusive_cpu_s'] for r in runs),
          'administration_cpu_s': sum(r['inclusive_cpu_s'] for r in admin),
          'measured_cpu_s': used, 'preparation_delivery_allowance_s': 120,
          'launch_tail_allowance_s': 2*(len(children)+len(admin)),
          'charged_cpu_s': used+120+2*(len(children)+len(admin)),
          'owned_children': len(children), 'collected_children': sum(c['collected'] for c in children),
          'worker_descendants_by_construction': 0, 'startup_stalls': sum(c['startup_stall'] for c in children),
          'relaunches': sum(r['relaunches'] for r in runs), 'runtime_records': runs,
          'administration_records': admin, 'scientific_repairs_after_freeze': 0,
          'no_process_inventory': True})


def stop():
    runs = records('generated/RUNTIME.jsonl')
    used = sum(r['inclusive_cpu_s'] for r in runs)
    launches = sum(len(r['owned']) for r in runs)
    pilot = sum(r['inclusive_cpu_s'] for r in runs if r['label'].startswith('pilot'))
    forecast = 2*(120+used+2*launches+2*pilot+30+8)
    write('BUDGET_GATE.json', {'utc': utc(), 'status': 'PILOT_TOO_SLOW',
          'measured_so_far_cpu_s': used, 'whole_pilot_cpu_incomplete_s': pilot,
          'factor_two_cpu_forecast_lower_bound_s': forecast, 'cap_cpu_s': 600,
          'reason': 'Independent oracle hit frozen120-wall-second watchdog; incomplete pilot is already over the factor-two forecast gate.',
          'main_authorized': False, 'no_shrinking_or_repair': True})
    write('PILOT.json', {'utc': utc(), 'status': 'PILOT_TOO_SLOW',
          'primary': {'status': 'SEALED_UNVALIDATED', 'rows': 5917, 'phase_checks': 22924},
          'independent': {'status': 'UNKNOWN_CAPPED', 'sealed_catalogue': False,
                          'returncode': -9, 'completed_phase_count': 'UNKNOWN'},
          'false_claim_sensitivity': 'NOT_RUN_AFTER_REQUIRED_STOP',
          'full_report_case_sensitivity': 'NOT_RUN_IN_PILOT; literal preflight routes passed',
          'main_and_rebuild': 'NOT_RUN_AFTER_REQUIRED_STOP', 'repairs': 0})
    primary = json.loads((D/'generated/pilot_a/DECISION.json').read_bytes())
    primary.pop('case_list')
    primary.pop('transport_list')
    primary['status'] = 'UNVALIDATED_PRIMARY_ONLY'
    primary['no_independent_coverage_credit'] = True
    write('PRIMARY_UNVALIDATED.json', primary)
    files = ['PROOFS.md', 'PROTOCOL.md', 'model822.py', 'oracle822.py', 'cases822.py',
             'pipeline822.py', 'worker822.py', 'supervisor822.py']
    pins = {}
    for name in files:
        data = (D/name).read_bytes()
        pins[name] = {'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
    boot = D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py'
    pins['unchanged754_bootstrap'] = {'path': str(boot), 'sha256': hashlib.sha256(boot.read_bytes()).hexdigest()}
    write('FROZEN_PINS.json', {'original_commit': '90e293af', 'files': pins,
          'scientific_files_unchanged_after_original_freeze': True})


def check():
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        checker = runpy.run_path(str(D.parents[1]/'scripts/check_artifact_budget.py'), run_name='artifact_checker822')
        rc = checker['main']()
    (D/'ARTIFACT_BUDGET.txt').write_text(out.getvalue())
    print(out.getvalue(), end='')
    assert rc == 0


def manifest():
    files = []
    for p in sorted((D/'generated').rglob('*')):
        if p.is_file():
            data = p.read_bytes()
            files.append({'path': str(p.relative_to(D)), 'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
    write('GENERATED_MANIFEST.json', {'utc': utc(), 'bulk_ignored': True,
          'total_bytes': sum(f['size'] for f in files), 'files': files,
          'failed_oracle_log_preserved': 'generated/pilot_b.attempt0.log'})


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stop':
        stop()
    elif mode == 'check':
        check()
    elif mode == 'manifest':
        manifest()
    else:
        raise ValueError(mode)
    self_r, child_r = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    record = {'utc': utc(), 'mode': mode, 'inclusive_cpu_s': self_r.ru_utime+self_r.ru_stime+child_r.ru_utime+child_r.ru_stime}
    with (D/'ADMIN_CPU.jsonl').open('a') as log:
        log.write(json.dumps(record, sort_keys=True)+'\n')
    summary()
    print(json.dumps(record), flush=True)
