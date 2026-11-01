print('ENTRY826_DELIVERY_ADMIN', flush=True)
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
import datetime
import hashlib
import json
import resource
import subprocess
import time

FROZEN = ['PROOFS.md', 'PROTOCOL.md', 'REPRODUCE.md', 'cases826.py', 'model826.py',
          'oracle826.py', 'pipeline826.py', 'worker826.py', 'supervisor826.py', 'prepare826.py']
FREEZE = 'bf45b606'


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, separators=(',', ':'))+'\n').encode()


def save(name, obj):
    (D/name).write_bytes(canonical(obj))


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def usage(who):
    r = resource.getrusage(who)
    return r.ru_utime+r.ru_stime


def git(*args):
    # Synchronous, collected own subprocess only; never a process inventory.
    return subprocess.check_output(['git', '-c', 'maintenance.auto=false', '-c',
        'gc.auto=0', '-c', 'pack.threads=1', *args], cwd=D.parents[1])


def pins():
    full = git('rev-parse', FREEZE).decode().strip()
    (D/'ORIGINAL_FREEZE_COMMIT.txt').write_text(full+'\n')
    (D/'ORIGINAL_FREEZE_OBJECT.txt').write_bytes(git('cat-file', 'commit', full))
    records = []
    for name in FROZEN:
        data = (D/name).read_bytes()
        original = git('show', f'{full}:results/{D.name}/{name}')
        assert data == original, f'FROZEN_SOURCE_CHANGED:{name}'
        records.append({'path': name, 'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
    save('FROZEN_PINS.json', {'utc': utc(), 'original_freeze': full, 'files': records,
        'unchanged_since_pre_outcome_commit': True,
        'bootstrap': {'path': 'results/prefix_acceptance_normalizer_20261101/boot754.py',
          'sha256': hashlib.sha256((D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py').read_bytes()).hexdigest()}})


def accounting():
    # Administrative iteration accounting from sealed rows, not phase recognition.
    # This evaluates no additional fragment/phase or rank/unrank example.
    stats = {name: json.loads((D/'generated'/f'{name}_stats.json').read_bytes())
             for name in ('pilot_a', 'pilot_b', 'main_a', 'main_b')}
    control = json.loads((D/'CONTROLS.json').read_bytes())
    controls_op = 341  # The separately instrumented native phase81 call.
    controls_bound = 8460
    control_a_scans = 0
    control_oracle_calls = 1
    controls_labels = 0
    for target in ('baseline', 'legal_no_change', 'legitimate_edge_extension'):
        obj = json.loads((D/'generated/controls'/target/'SEMANTIC.json').read_bytes())
        for row in obj['rows']:
            n, length = row['n'], len(row['word'])
            control_a_scans += n*length
            for phase in row['phases']:
                s = phase['s']
                frames = (s+length+n-1)//n if length else 1
                allocation = frames*n
                # Exact charged-loop identity of the already frozen oracle.
                controls_op += (6*allocation+max(0, length-1)+2*n if phase['ok']
                                else 2*allocation+length+max(0, length-1))
                controls_bound += 20*(length+allocation+3*n+frames+1)
                control_oracle_calls += 1
                if phase['ok']:
                    controls_labels += allocation+2*n
    oracle = [stats[name]['operations'] for name in ('pilot_b', 'main_b')]
    primary = [stats[name]['operations'] for name in ('pilot_a', 'main_a')]
    checks = 4*22924+control['phase_calls']
    result = {'utc': utc(), 'catalogues': 4, 'rows_each': 5917,
      'phase_rows_each': 22924, 'phase_calls_total': checks,
      'literal_phase_calls': control['phase_calls'], 'literal_limit': 1000,
      'oracle_catalogue_operations_measured': sum(x['operations'] for x in oracle),
      'oracle_control_operations_accounted_from_sealed_rows': controls_op,
      'oracle_total_operations': sum(x['operations'] for x in oracle)+controls_op,
      'oracle_total_bound': sum(x['bound_sum'] for x in oracle)+controls_bound,
      'oracle_calls_total': sum(x['calls'] for x in oracle)+control_oracle_calls,
      'primary_arc_scans_total': sum(x['arc_scan_operations'] for x in primary)+control_a_scans,
      'physical_witness_labels_emitted': 4*274500+2*controls_labels,
      'oracle_candidate_permutations_enumerated': 0,
      'max_catalogue_phase_operations': max(x['max_operations'] for x in oracle),
      'catalogue_stats': stats,
      'pf_transport_rows_executed': 70, 'pf_bodies_exactly_ranked_and_reencrypted': 140,
      'pf_scope': 'supplied keys only; not unknown-key recovery',
      'operation_scope': 'Explicit oracle allocation/scan/placement/emission work units and primary arc scans. Validator, serialization, hash, report/parser, PF arithmetic and delivery costs are fully included in measured CPU; these are not CPU instruction counts.'}
    assert checks == 91945 and result['oracle_calls_total'] == 45973
    save('WORK_ACCOUNTING.json', result)


def runtime():
    records = [json.loads(line) for line in (D/'generated/RUNTIME.jsonl').read_text().splitlines()]
    admin = [json.loads(line) for line in (D/'ADMIN_CPU.jsonl').read_text().splitlines()]
    supervised = sum(r['inclusive_cpu_s'] for r in records)
    administration = sum(r['cpu'] for r in admin)
    current = usage(resource.RUSAGE_SELF)+usage(resource.RUSAGE_CHILDREN)
    children = sum(len(r['owned']) for r in records)
    charged = supervised+administration+current+120+2*(children+len(admin)+1)
    assert all(c['collected'] for r in records for c in r['owned'])
    assert charged < 600
    save('RUNTIME_SUMMARY.json', {'utc': utc(), 'supervised_inclusive_cpu_s': supervised,
      'administration_cpu_s': administration+current,
      'measured_inclusive_cpu_s': supervised+administration+current,
      'conservative_preparation_delivery_cpu_allowance': 120,
      'per_launch_tail_allowance': 2, 'charged_inclusive_cpu_s': charged,
      'scientific_worker_handles_collected': children,
      'all_collected': True, 'worker_descendants_by_construction': 0,
      'startup_stalls': sum(c['startup_stall'] for r in records for c in r['owned']),
      'relaunches': sum(r['relaunches'] for r in records),
      'records': records, 'admin_records': admin,
      'failure_or_missing_attempts': [],
      'historical_failure_retained': 'step822 PILOT_TOO_SLOW remains unchanged; no historical bulk required',
      'unmeasured_shell_git_tails_covered_by_allowance': True})


def manifest():
    entries = []
    for path in sorted((D/'generated').rglob('*')):
        if path.is_file():
            data = path.read_bytes()
            entries.append({'path': str(path.relative_to(D)), 'size': len(data),
                            'sha256': hashlib.sha256(data).hexdigest()})
    save('GENERATED_MANIFEST.json', {'utc': utc(), 'files': entries,
         'total_bytes': sum(x['size'] for x in entries), 'bulk_ignored': True})


mode = sys.argv[1]
if mode == 'pins':
    pins()
elif mode == 'accounting':
    accounting()
elif mode == 'manifest':
    manifest()
elif mode == 'runtime':
    runtime()
elif mode == 'command':
    command = sys.argv[2:]
    start = time.monotonic()
    proc = subprocess.run(command, cwd=D.parents[1], stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, check=False)
    print(proc.stdout.decode(), end='', flush=True)
    label = 'artifact_budget' if 'scripts/check_artifact_budget.py' in command else command[0]
    if label == 'artifact_budget':
        (D/'ARTIFACT_BUDGET.txt').write_bytes(proc.stdout)
    save('LAST_ADMIN_COMMAND.json', {'utc': utc(), 'label': label, 'returncode': proc.returncode,
         'wall_s': time.monotonic()-start, 'own_handle_collected': True})
    if proc.returncode:
        raise SystemExit(proc.returncode)
else:
    raise ValueError(mode)
with (D/'ADMIN_CPU.jsonl').open('a') as out:
    out.write(json.dumps({'label': mode, 'cpu': usage(resource.RUSAGE_SELF)+usage(resource.RUSAGE_CHILDREN)})+'\n')
print(json.dumps({'utc': utc(), 'mode': mode, 'self_and_children_cpu':
      usage(resource.RUSAGE_SELF)+usage(resource.RUSAGE_CHILDREN)}), flush=True)
