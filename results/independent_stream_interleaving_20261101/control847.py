"""Serial owned-child supervisor, gate, seal comparison and manifest delivery."""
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
os.environ.update(TMPDIR=str(D / 'generated/tmp'), XDG_CACHE_HOME=str(D / 'generated/cache'))
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
            'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'
print('CONTROLLER_ENTRY847', flush=True)
import argparse
import hashlib
import json
import resource
import select
import subprocess
import time
from datetime import datetime, timezone
from domain847 import canonical

PY = '/Users/vycdev/eyeloop/venv/bin/python'
BOOT = D.parent / 'prefix_acceptance_normalizer_20261101/boot754.py'
GEN = D / 'generated'
STREAMS = ('physical.jsonl', 'semantic.jsonl', 'decision.json', 'REPORT.md', 'consumer.json')
START = datetime(2026, 11, 1, 18, 13, tzinfo=timezone.utc)

def utc():
    return datetime.now(timezone.utc).isoformat()

def put(path, obj):
    path.write_text(canonical(obj) + '\n')

def read(path):
    return json.loads(path.read_text())

def digest(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def clock(stage):
    now = datetime.now(timezone.utc)
    receipt = {'utc': now.isoformat(), 'stage': stage, 'awake_seconds': (now - START).total_seconds()}
    with (D / 'CLOCK.jsonl').open('a') as f:
        f.write(canonical(receipt) + '\n')
    return receipt

def launch(name, job, route, mutant):
    clock('before_' + name)
    if (datetime.now(timezone.utc) - START).total_seconds() >= 9000:
        raise RuntimeError('science cutoff reached, delivery reserve protected')
    if (GEN / name).exists():
        raise RuntimeError('absent-storage condition failed')
    attempts = []
    for attempt in range(3):
        target_name = name if attempt == 0 else name + f'_relaunch{attempt}'
        target = GEN / target_name
        cmd = [PY, '-I', '-S', '-B', str(BOOT), str(D / 'worker847.py'),
               '--job', job, '--out', str(target), '--route', route, '--mutant', mutant]
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        started, wall = utc(), time.monotonic()
        child = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True)
        output, timeout = '', False
        if job == 'probe':
            #Newly created OWN handle; wait for this child's readiness, forward
            #SIGINT, and collect it before doing anything else.
            ready = False
            while True:
                remaining = 90 - (time.monotonic() - wall)
                if remaining <= 0 or not select.select([child.stdout], [], [], remaining)[0]:
                    break
                chunk = os.read(child.stdout.fileno(), 4096).decode('utf8', errors='replace')
                output += chunk
                if 'PROBE_READY847' in output:
                    ready = True
                    break
                if not chunk:
                    break
            child.send_signal(signal.SIGINT)
            try:
                more, unused = child.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill(); more, unused = child.communicate()
            output += more
            if not ready:
                timeout = True
        else:
            try:
                output, unused = child.communicate(timeout=90)
            except subprocess.TimeoutExpired:
                timeout = True
                child.send_signal(signal.SIGINT)
                try:
                    output, unused = child.communicate(timeout=5)
                except subprocess.TimeoutExpired:
                    child.kill(); output, unused = child.communicate()
        #Every path above performs wait/communicate on this owned child.
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
        elapsed = time.monotonic() - wall
        stall = timeout and elapsed >= 90 and cpu < 1
        receipt = {'name': target_name, 'job': job, 'route': route, 'mutant': mutant,
                   'command': cmd, 'started': started, 'finished': utc(),
                   'wall_seconds': elapsed, 'collected_cpu': cpu, 'exit': child.returncode,
                   'collected': True, 'entry_marker': 'ENTRY847' in output,
                   'startup_stall': stall, 'output': output}
        attempts.append(receipt)
        put(D / (name.upper() + '_LAUNCH.json'), {'attempts': attempts})
        print(canonical({k: receipt[k] for k in ('name', 'exit', 'collected_cpu', 'collected', 'startup_stall')}))
        if not stall:
            ok = child.returncode == (130 if job == 'probe' else 0)
            clock('after_' + name)
            return ok
        #Only collected STARTUP_STALL attempts permit replacement, at most two.
    clock('after_failed_' + name)
    return False

def compare(left, right, label):
    clock('before_compare_' + label)
    a, b = GEN / left, GEN / right
    sa, sb = read(a / 'SEALED.json'), read(b / 'SEALED.json')
    records, ok = [], True
    #No read of either primary stream until both complete seals exist.
    for name in STREAMS:
        ah, bh = digest(a / name), digest(b / name)
        equal = (a / name).read_bytes() == (b / name).read_bytes()
        sealed = ah == sa['streams'][name] and bh == sb['streams'][name]
        records.append({'stream': name, 'equal': equal, 'seals_valid': sealed, 'a': ah, 'b': bh})
        ok = ok and equal and sealed
    for path in (a, b):
        result = read(path / 'consumer.json')
        ok = ok and result['valid'] and result['decision'] == 'PASS'
        ok = ok and read(path / 'METER.json')['pass']
    put(D / (label.upper() + '_COMPARISON.json'), {'pass': bool(ok), 'left': left,
                                                 'right': right, 'streams': records,
                                                 'seals': [sa['utc'], sb['utc']]})
    clock('after_compare_' + label)
    print(canonical({'comparison': label, 'pass': bool(ok)}))
    return ok

def forecast():
    clock('before_actual_forecast')
    names = ['controls', 'pilot_a', 'pilot_b', 'inactive', 'overlap']
    values = [read(GEN / n / 'METER.json') for n in names]
    launched = [read(D / (n.upper() + '_LAUNCH.json')) for n in ['probe'] + names]
    spent = {k: sum(v['meter'][k] for v in values) for k in values[0]['meter']}
    cpu = sum(a['collected_cpu'] for item in launched for a in item['attempts'])
    #Preparation reserve200 and comparison/launch reserve34 are inclusive,
    #not replaced by low observed worker CPU. Two remaining catalogues are
    #doubled; main rebuild is already one of those two.
    predicted = {'cpu': 200 + cpu + 4 * 12 + 20 + 14 + 60,
                 'observations': spent['observations'] + 4 * 5000 + 2000,
                 'labels': spent['labels'] + 4 * 600000 + 100000}
    elapsed = (datetime.now(timezone.utc) - START).total_seconds()
    good = all(v['pass'] for v in values)
    good = good and read(D / 'PILOT_COMPARISON.json')['pass']
    good = good and predicted['cpu'] <= 600 and predicted['observations'] <= 100000
    good = good and predicted['labels'] <= 6000000 and elapsed + 2 * 90 + 1800 < 10800
    for n in ('inactive', 'overlap'):
        effect = read(GEN / n / 'MUTANT_EFFECT.json')
        good = good and effect['all_rows_checked'] and bool(effect['unaffected'])
        good = good and effect['witness_count'] > 0
    receipt = {'utc': utc(), 'spent_meter': spent, 'spent_collected_cpu': cpu,
               'remaining_catalogues': 2, 'twice_remaining_catalogues': 4,
               'spent_plus_twice_remaining_plus_delivery': predicted,
               'elapsed_awake': elapsed, 'main_authorized': bool(good)}
    put(D / 'ACTUAL_PREMAIN_FORECAST.json', receipt)
    clock('after_actual_forecast')
    print(canonical(receipt))
    return good

def manifest():
    clock('before_delivery_manifest')
    files = {str(p.relative_to(D)): digest(p) for p in sorted(GEN.rglob('*')) if p.is_file()}
    launch_files = sorted(D.glob('*_LAUNCH.json'))
    attempts = [a for p in launch_files for a in read(p)['attempts']]
    meters = [read(GEN / n / 'METER.json') for n in
              ('controls', 'pilot_a', 'pilot_b', 'inactive', 'overlap', 'main_a', 'main_b')
              if (GEN / n / 'METER.json').exists()]
    totals = {k: sum(m['meter'][k] for m in meters) for k in meters[0]['meter']}
    cpu = sum(a['collected_cpu'] for a in attempts)
    result = {'utc': utc(), 'files': files, 'file_count': len(files),
              'total_bytes': sum(v['bytes'] for v in files.values()), 'totals': totals,
              'collected_children': sum(a['collected'] for a in attempts),
              'owned_children': len(attempts), 'worker_collected_cpu': cpu,
              'conservative_inclusive_cpu': 200 + cpu + 20 + 14 + 60,
              'startup_stalls': sum(a['startup_stall'] for a in attempts),
              'all_meter_limits_pass': all(m['pass'] for m in meters)}
    put(D / 'GENERATED_MANIFEST.json', result)
    clock('after_delivery_manifest')
    print(canonical({k: v for k, v in result.items() if k != 'files'}))
    return True

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['launch', 'compare', 'forecast', 'manifest'])
    ap.add_argument('--name', default='')
    ap.add_argument('--job', default='catalogue')
    ap.add_argument('--route', default='A')
    ap.add_argument('--mutant', default='lawful')
    ap.add_argument('--left', default='')
    ap.add_argument('--right', default='')
    args = ap.parse_args()
    if args.action == 'launch':
        if args.name.startswith('main') and not read(D / 'ACTUAL_PREMAIN_FORECAST.json')['main_authorized']:
            raise RuntimeError('main forbidden by required gate')
        ok = launch(args.name, args.job, args.route, args.mutant)
    elif args.action == 'compare':
        ok = compare(args.left, args.right, args.name)
    elif args.action == 'forecast':
        ok = forecast()
    else:
        ok = manifest()
    return 0 if ok else 2

if __name__ == '__main__':
    raise SystemExit(main())
