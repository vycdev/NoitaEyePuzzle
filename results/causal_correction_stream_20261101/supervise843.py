"""Owned-handle serial supervisor. No scientific repairs are performed here."""
print('SUPERVISOR_ENTRY843', flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os
import sys
import time
import json
import hashlib
import subprocess
import resource
from pathlib import Path
from datetime import datetime, timezone

D = Path(__file__).resolve().parent
G = D/'generated'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
BOOT = D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py'
WORK = D/'study843.py'
CUTOFF = datetime(2026, 11, 1, 19, 55, 5, tzinfo=timezone.utc).timestamp()
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'),
                  PYTHONDONTWRITEBYTECODE='1', UV_THREADPOOL_SIZE='1')
CAPS = dict(rows=100000, labels=6000000, transitions=2000000,
            pairs=200000, graph=0, parser=2000000, bytes=300000000)
STREAMS = ['wires.json', 'errors.json', 'decoded.json', 'states.json',
           'cost.json', 'decision.json', 'FULL_REPORT.md', 'consumer.json']
DELIVERY = dict(rows=0, labels=100000, transitions=100000,
                pairs=0, graph=0, parser=10000, bytes=50000000)
OWN = None
LAUNCHES = []
RELAUNCHES = 0
EXTRA_BYTES = 0
BASE = resource.getrusage(resource.RUSAGE_CHILDREN)
SELF = time.process_time()

def utc(): return datetime.now(timezone.utc).isoformat()

def write(p, obj):
    global EXTRA_BYTES
    raw = (json.dumps(obj, sort_keys=True, indent=2)+'\n').encode()
    EXTRA_BYTES += len(raw)
    p.write_bytes(raw)

def read(p):
    global EXTRA_BYTES
    raw = p.read_bytes()
    EXTRA_BYTES += len(raw)
    return raw

def obj(p): return json.loads(read(p))

def cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime-BASE.ru_utime-BASE.ru_stime+time.process_time()-SELF

def forward(sig, frame):
    if OWN is not None and OWN.poll() is None: OWN.send_signal(sig)

signal.signal(signal.SIGINT, forward)
signal.signal(signal.SIGTERM, forward)

def collect():
    if OWN is not None:
        if OWN.poll() is None: OWN.send_signal(signal.SIGINT)
        try: return OWN.wait(timeout=5)
        except subprocess.TimeoutExpired:
            OWN.kill()
            return OWN.wait()

def launch(tag, args, probe=False):
    global OWN, RELAUNCHES
    if time.time() >= CUTOFF: raise RuntimeError('SCIENCE_CUTOFF')
    print('STAGE '+tag+' '+utc(), flush=True)
    log = G/(tag+'.log')
    receipt = dict(tag=tag, start_utc=utc(), args=args, attempts=[])
    while True:
        a = dict(start_utc=utc(), attempt=len(receipt['attempts']))
        before = cpu()
        with log.open('a') as stream:
            OWN = subprocess.Popen([PY, '-I', '-S', '-B', str(BOOT), str(WORK)]+args,
                                   stdin=subprocess.DEVNULL, stdout=stream,
                                   stderr=subprocess.STDOUT, env=os.environ.copy())
            a['pid'] = OWN.pid
            launched = time.monotonic()
            if probe:
                # Only this newly created owned PID is signalled.
                for _ in range(100):
                    if 'PROBE_READY843' in read(log).decode(): break
                    time.sleep(.02)
                else: raise RuntimeError('PROBE_NOT_READY')
                forward(signal.SIGINT, None)
                a['forwarded_interrupt'] = True
            while True:
                try:
                    rc = OWN.wait(timeout=30)
                    break
                except subprocess.TimeoutExpired:
                    if time.time() >= CUTOFF:
                        rc = collect()
                        a['science_cutoff'] = True
                        break
                    if time.monotonic()-launched >= 90:
                        # Own PID only. This is not an unrelated-process inventory.
                        txt = subprocess.check_output(['/bin/ps', '-p', str(OWN.pid),
                                                       '-o', 'time='], text=True).strip()
                        parts = txt.split(':')
                        used = float(parts[-1])+60*float(parts[-2])
                        if len(parts) > 2: used += 3600*float(parts[-3])
                        a['own_cpu_at_90_wall'] = used
                        if used < 1:
                            a['startup_stall'] = True
                            rc = collect()
                            break
                    if cpu() > 300:
                        rc = collect()
                        a['cpu_guard'] = True
                        break
            a.update(exit=rc, collected=True, end_utc=utc(), cpu=cpu()-before)
        OWN = None
        receipt['attempts'].append(a)
        write(G/(tag+'.runtime.json'), receipt)
        if a.get('startup_stall') and RELAUNCHES < 2:
            RELAUNCHES += 1
            # Any failed output storage remains; do not replace its files.
            if not probe and len(args) > 1:
                old = Path(args[1])
                if old.exists(): old.rename(old.with_name(old.name+'_stall'+str(RELAUNCHES)))
            continue
        LAUNCHES.append(receipt)
        if rc != (130 if probe else 0): raise RuntimeError('WORKER_EXIT '+tag+' '+str(rc))
        break
    print('COLLECTED '+tag+' '+utc(), flush=True)

def aggregate():
    counts = {k: 0 for k in CAPS}
    for p in sorted(G.glob('*/meters.json')):
        for k, v in obj(p)['counts'].items(): counts[k] += v
    # Failed attempts also count. If absent, a full route bound is charged.
    for p in sorted(G.glob('*/FAILED_METERS.json')):
        if (p.parent/'meters.json').exists(): continue
        for k, v in obj(p)['counts'].items(): counts[k] += v
    counts['bytes'] += EXTRA_BYTES
    return counts

def previous():
    p = D/'CHECKPOINT_PROBE.json'
    return obj(p) if p.exists() else dict(measured_cpu=0, launches=[])

def checkpoint(stage, extra=None):
    prior = previous() if stage != 'PROBE' else dict(measured_cpu=0, launches=[])
    attempts = prior['launches'] + LAUNCHES
    measured = prior['measured_cpu']+cpu()
    tails = sum(len(r['attempts']) for r in attempts)
    result = dict(stage=stage, utc=utc(), counts=aggregate(), measured_cpu=measured,
                  conservative_cpu=200+measured+tails+20,
                  launches=attempts, relaunches=RELAUNCHES,
                  owned_handles=tails,
                  all_collected=all(a['collected'] for r in attempts for a in r['attempts']),
                  extra=extra)
    write(D/('CHECKPOINT_'+stage+'.json'), result)
    if any(result['counts'][k] > CAPS[k] for k in CAPS): raise RuntimeError('INCLUSIVE_OPERATION_CAP')
    if result['conservative_cpu'] > 600: raise RuntimeError('INCLUSIVE_CPU_CAP')
    return result

def consumer(tag): return obj(G/tag/'consumer.json')

def compare(left, right):
    a, b = G/left, G/right
    if not (a/'SEALED.json').exists() or not (b/'SEALED.json').exists():
        raise RuntimeError('UNSEALED_COMPARISON')
    records = []
    for name in STREAMS:
        x, y = read(a/name), read(b/name)
        records.append(dict(file=name, equal=x == y, bytes=len(x),
                            sha256=hashlib.sha256(x).hexdigest()))
    return records

def run(tag, route='A', scope='small', name='id', fault='none'):
    launch(tag, ['run', str(G/tag), route, scope, name, fault])
    return consumer(tag)

FAULTS = [('wrong_phase','small','source_correction'),
          ('drop_final','small','physical_error'),
          ('drop_empty','small','observation_coverage'),
          ('drop_nochange','small','observation_coverage'),
          ('drop_invalid','small','observation_coverage'),
          ('false_rate','small','cost_contract'),
          ('false_delay','small','cost_contract'),
          ('accept_ambiguity','reject','ambiguity_accepted'),
          ('bound_confusion','small','cost_contract'),
          ('alter_report','small','physical_error'),
          ('alter_verdict','small','decision'),
          ('cap_as_exact','small','observation_coverage')]

def main():
    if sys.argv[1:] == ['probe']:
        launch('interrupt_probe', ['probe'], True)
        checkpoint('PROBE')
        return
    controls = []
    for fault, scope, expected in FAULTS:
        c = run('control_'+fault, scope=scope, fault=fault)
        detected = not c['accepted'] and expected in c['errors']
        controls.append(dict(fault=fault, detected=detected, expected=expected,
                             errors=c['errors'], statistics=c['statistics']))
        if not detected:
            checkpoint('FAILED_CONTROLS', controls)
            raise RuntimeError('FAILED_REQUIRED_CONTROL '+fault)
    for tag, scope, name, fault in [('legal_id','small','id','none'),
                                    ('legal_reverse','small','reverse','none'),
                                    ('honest_cap','small','id','cap_honest'),
                                    ('two_error_limitations','limitations','id','none'),
                                    ('distinct_residue_reject','reject','id','none'),
                                    ('cellwise_guarantee','cellwise','id','none')]:
        c = run(tag, scope=scope, name=name, fault=fault)
        controls.append(dict(legal=tag, passed=c['accepted'], statistics=c['statistics']))
        if not c['accepted']:
            checkpoint('FAILED_CONTROLS', controls)
            raise RuntimeError('FAILED_LEGAL_CONTROL '+tag)
    checkpoint('CONTROLS', controls)
    ca = run('pilot_A', scope='full')
    cb = run('pilot_B', route='B', scope='full')
    comparison = compare('pilot_A','pilot_B')
    pilotchecks = dict(both_accepted=ca['accepted'] and cb['accepted'],
                       both_complete=ca['complete'] and cb['complete'],
                       all_streams_equal=all(r['equal'] for r in comparison),
                       entire_domain=ca['statistics']['rows'] == cb['statistics']['rows'] == 4629,
                       empty_retained=ca['statistics']['empty'] == 4,
                       actual_errors_corrected=ca['statistics']['corrected'] == 4629,
                       invalid_corrected=ca['statistics']['invalid'] > 0)
    checkpoint('PILOT', dict(checks=pilotchecks, comparison=comparison))
    if not all(pilotchecks.values()): raise RuntimeError('FAILED_REQUIRED_PILOT')
    mutants = []
    for fault in ('previous_received','omit_offset'):
        c = run('mutant_'+fault, scope='full', fault=fault)
        ok = (not c['accepted'] and 'source_correction' in c['errors'] and
              'prefix_state' in c['errors'] and c['statistics']['rows'] == 4629 and
              c['statistics']['empty'] == 4 and c['statistics']['nochange'] == 63 and
              c['statistics']['later_cell_observations'] > 0)
        if fault == 'previous_received': ok = ok and c['statistics'].get('downstream_propagation', 0) > 0
        mutants.append(dict(fault=fault, detected=ok, consumer=c))
        if not ok:
            checkpoint('FAILED_MUTANTS', mutants)
            raise RuntimeError('FAILED_PHYSICAL_MUTANT '+fault)
    spent = checkpoint('MUTANTS', mutants)
    ma, mb = obj(G/'pilot_A/meters.json'), obj(G/'pilot_B/meters.json')
    forecast = {k: spent['counts'][k] + 2*(ma['counts'].get(k,0)+mb['counts'].get(k,0))
                + DELIVERY[k] for k in CAPS}
    # Comparison/seal reads and receipt overhead not present in worker meters.
    forecast['bytes'] += 2*sum(2*r['bytes'] for r in comparison)+1000000
    remaining_cpu = sum(r['attempts'][-1]['cpu'] for r in LAUNCHES
                        if r['tag'] in ('pilot_A','pilot_B'))
    cpu_forecast = spent['conservative_cpu'] + 2*(remaining_cpu+2)
    authorization = dict(utc=utc(), formula='spent + twice(main A + B) + delivery',
                         forecast=forecast, caps=CAPS, cpu_forecast=cpu_forecast, cpu_cap=600,
                         delivery_reserve=DELIVERY,
                         passed=all(forecast[k] <= CAPS[k] for k in CAPS) and cpu_forecast <= 600)
    write(D/'AUTHORIZING_FORECAST.json', authorization)
    if not authorization['passed']: raise RuntimeError('FAILED_FACTOR_TWO_BUDGET')
    ca = run('main_A', scope='full')
    cb = run('main_B', route='B', scope='full')
    comparison = compare('main_A','main_B')
    if not (ca['accepted'] and cb['accepted'] and all(r['equal'] for r in comparison)):
        checkpoint('FAILED_MAIN', dict(comparison=comparison, A=ca, B=cb))
        raise RuntimeError('MAIN_OR_REBUILD_FAILURE')
    checkpoint('COMPLETE', dict(comparison=comparison, summary=ca,
                               controls=controls, mutants=mutants))

if __name__ == '__main__':
    try: main()
    except BaseException as e:
        rc = collect()
        write(D/'STOP.json', dict(utc=utc(), exception=repr(e), counts=aggregate(),
                                 measured_cpu=cpu(), launches=LAUNCHES,
                                 final_collection_exit=rc,
                                 owned_child_collected=OWN is None or OWN.poll() is not None))
        raise
