"""Serial owner-handle supervision; metadata/seal comparison only in this file."""
import datetime
import faulthandler
import fcntl
import hashlib
import json
import os
from pathlib import Path
import resource
import select
import signal
import subprocess
import sys
import time

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
G = D/'generated'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
BOOT = ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py'
BUDGET = json.loads((D/'BUDGET.json').read_text())


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def write(name, obj):
    (D/name).write_text(json.dumps(obj, sort_keys=True, indent=2)+'\n')


def append(name, obj):
    with (D/name).open('a') as f:
        f.write(json.dumps(obj, sort_keys=True)+'\n')


def static_gate():
    forecast = {}
    for k, cap in BUDGET['binding_caps'].items():
        value = 8*BUDGET['full_catalogue'][k]+BUDGET['controls'][k]+BUDGET['preparation_comparison_delivery'][k]
        assert value <= cap, (k, value, cap)
        forecast[k] = value
    cpu = 8*20+30+300+20
    assert cpu < 600 and BUDGET['binding_caps']['constructions'] <= 100000
    assert BUDGET['binding_caps']['labels'] <= 12000000
    return dict(forecast=forecast, cpu=cpu, pass_gate=True)


def pins():
    pin = json.loads((D/'FROZEN_PINS.json').read_text())
    for path, h in pin['sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == h, path
    return pin


def runtime():
    p = D/'RUNTIME.jsonl'
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def spent():
    values = dict.fromkeys(BUDGET['binding_caps'], 0)
    for name in ('controls', 'cold_a', 'cold_b', 'mutants', 'main_a', 'main_b'):
        p = G/name/'receipt.json'
        if p.exists():
            r = json.loads(p.read_text())
            for k in values:
                values[k] += r['meter'][k]
    return values


def seal_stage(stage):
    out = {}
    for p in sorted((G/stage).rglob('*')):
        if p.is_file():
            raw = p.read_bytes()
            out[str(p.relative_to(G))] = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    write(stage.upper()+'_SEALED.json', dict(utc=utc(), files=out))


def compare(kind):
    for arm in ('a', 'b'):
        assert (D/((kind+'_'+arm).upper()+'_SEALED.json')).exists()
    compared = []
    for screen in ('S1', 'S2'):
        for name in ('semantic.json', 'decision.json', 'report.md', 'parsed.json', 'consumer.json'):
            a = (G/(kind+'_a')/screen/name).read_bytes()
            b = (G/(kind+'_b')/screen/name).read_bytes()
            assert a == b, (screen, name)
            compared.append(dict(screen=screen, name=name, bytes=len(a), sha256=hashlib.sha256(a).hexdigest()))
    # A/B wire comparison visits are paid by the administrative comparison reserve.
    write(kind.upper()+'_COMPARISON.json', dict(utc=utc(), streams=compared,
          bytes=sum(x['bytes'] for x in compared), record_visits=4920,
          pair_visits=2460, labels=50000, pass_gate=True))


def forecast():
    assert json.loads((D/'COLD_COMPARISON.json').read_text())['pass_gate']
    assert (D/'MUTANTS_SEALED.json').exists()
    s, f = spent(), {}
    for k, cap in BUDGET['binding_caps'].items():
        f[k] = s[k]+4*BUDGET['full_catalogue'][k]+BUDGET['preparation_comparison_delivery'][k]
        assert f[k] <= cap, (k, f[k], cap)
    cpu = sum(r['child_cpu'] for r in runtime())+80+320
    assert cpu < 600
    write('MAIN_AUTHORIZATION.json', dict(utc=utc(), spent=s, twice_remaining_catalogues=4,
          remaining_actual_catalogues=2, forecast=f, cpu_forecast=cpu, pass_gate=True,
          rule='spent + twice remaining + delivery; all component envelopes already checked'))


def launch(stage):
    assert not (D/'STOP.json').exists(), 'retained binding stop'
    assert utc() < BUDGET['science_cutoff_utc'], 'science cutoff'
    static_gate()
    pins()
    dependencies = {'controls': 'probe', 'cold_a': 'controls', 'cold_b': 'cold_a',
                    'mutants': 'cold_b', 'main_a': 'mutants', 'main_b': 'main_a'}
    history = runtime()
    assert all(r['expected_exit'] for r in history), 'earlier launch failure'
    if stage in dependencies:
        assert any(r['stage'] == dependencies[stage] and r['expected_exit'] for r in history)
        if dependencies[stage] != 'probe':
            assert (D/(dependencies[stage].upper()+'_SEALED.json')).exists()
    assert not any(r['stage'] == stage for r in history), 'no implicit relaunch'
    if stage.startswith('main'):
        assert json.loads((D/'MAIN_AUTHORIZATION.json').read_text())['pass_gate']
    if stage == 'mutants':
        assert json.loads((D/'COLD_COMPARISON.json').read_text())['pass_gate']
    assert not (G/stage).exists(), 'route storage must start absent'
    before = utc()
    append('CHECKPOINTS.jsonl', dict(stage=stage, event='before', utc=before, spent=spent()))
    env = os.environ.copy()
    for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
                 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
        env[name] = '1'
    cpu_limit = 30 if stage == 'controls' else (40 if stage == 'mutants' else 20)
    cmd = [PY, '-I', '-S', '-B', str(BOOT), str(D/'audit.py'), stage, '--cpu', str(cpu_limit)]
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    prior_cpu = usage.ru_utime+usage.ru_stime
    t = time.monotonic()
    child = subprocess.Popen(cmd, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    # Only this newly created owned handle is ever signalled.
    prefix = b''
    interrupted = False
    try:
        if stage == 'probe':
            assert select.select([child.stdout], [], [], 10)[0], 'probe entry timeout'
            prefix += child.stdout.readline()
            # readline buffering can retain READY; use unbuffered pipe readiness
            # only for entry, then READY readline is guaranteed by this tiny probe.
            prefix += child.stdout.readline()
            assert b'READY848' in prefix
            child.send_signal(signal.SIGTERM)
            interrupted = True
        out, err = child.communicate(timeout=55)
    except BaseException:
        child.kill()
        out, err = child.communicate()
        out = prefix+out
        (G/(stage+'_stdout.txt')).write_bytes(out)
        (G/(stage+'_stderr.txt')).write_bytes(err)
        used = resource.getrusage(resource.RUSAGE_CHILDREN)
        append('RUNTIME.jsonl', dict(stage=stage, utc_before=before, utc_after=utc(),
               pid=child.pid, returncode=child.returncode, expected_exit=False, collected=True,
               child_cpu=used.ru_utime+used.ru_stime-prior_cpu,
               elapsed=time.monotonic()-t, failure='supervision/entry/timeout'))
        raise
    out = prefix+out
    (G/(stage+'_stdout.txt')).write_bytes(out)
    (G/(stage+'_stderr.txt')).write_bytes(err)
    used = resource.getrusage(resource.RUSAGE_CHILDREN)
    measured = used.ru_utime+used.ru_stime-prior_cpu
    expected = child.returncode == (23 if stage == 'probe' else 0) and b'ENTRY848' in out
    record = dict(stage=stage, utc_before=before, utc_after=utc(), pid=child.pid,
                  returncode=child.returncode, expected_exit=expected, collected=True,
                  child_cpu=measured, elapsed=time.monotonic()-t,
                  interrupted_owned_handle=interrupted, command=cmd)
    append('RUNTIME.jsonl', record)
    assert expected, record
    if stage != 'probe':
        result = json.loads((G/stage/'receipt.json').read_text())
        bound = BUDGET['controls'] if stage == 'controls' else {
            k: v*(2 if stage == 'mutants' else 1) for k, v in BUDGET['full_catalogue'].items()}
        for k, v in result['meter'].items():
            assert v <= bound[k], ('COMPONENT_ENVELOPE_STOP', stage, k, v, bound[k])
        seal_stage(stage)
    append('CHECKPOINTS.jsonl', dict(stage=stage, event='after', utc=utc(), spent=spent()))
    print(json.dumps(dict(stage=stage, cpu=measured, collected=True,
                          spent=spent(), component_gate=True), sort_keys=True))


def main():
    faulthandler.enable()
    for kind in (signal.ITIMER_REAL, signal.ITIMER_VIRTUAL, signal.ITIMER_PROF):
        signal.setitimer(kind, 0)
    signal.alarm(0)
    G.mkdir(exist_ok=True)
    (G/'tmp').mkdir(exist_ok=True)
    (G/'cache').mkdir(exist_ok=True)
    os.environ['TMPDIR'] = str(G/'tmp')
    os.environ['XDG_CACHE_HOME'] = str(G/'cache')
    with (G/'owned.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        mode = sys.argv[1]
        if mode == 'precheck':
            write('PRELAUNCH_PROOF.json', dict(utc=utc(), **static_gate()))
        elif mode == 'compare_cold':
            compare('cold')
        elif mode == 'compare_main':
            compare('main')
        elif mode == 'forecast':
            forecast()
        elif mode == 'seal':
            for stage in ('controls', 'cold_a', 'cold_b', 'mutants', 'main_a', 'main_b'):
                assert (D/(stage.upper()+'_SEALED.json')).exists()
            write('SCIENCE_SEALED.json', dict(utc=utc(), stages=['controls', 'cold_a', 'cold_b',
                  'mutants', 'main_a', 'main_b'], spent=spent(), pins=pins()))
        else:
            try:
                launch(mode)
            except BaseException as exc:
                write('STOP.json', dict(utc=utc(), mode=mode, reason=str(exc),
                      rule='dependent science stopped; original receipts retained'))
                raise


if __name__ == '__main__':
    main()
