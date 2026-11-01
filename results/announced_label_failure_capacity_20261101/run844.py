print('ENTRY844 supervisor', flush=True)
import os
import signal
signal.alarm(0)
from pathlib import Path
ROOT = Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'), XDG_CACHE_HOME=str(ROOT/'generated/cache'))
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
            'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'
import sys
sys.path.insert(0, str(ROOT))
import faulthandler
faulthandler.enable()
import hashlib
import json
import resource
import select
import subprocess
import time
from datetime import datetime, timezone
from report844 import dump

PYTHON = '/Users/vycdev/eyeloop/venv/bin/python'
BOOT = str(ROOT.parent/'prefix_acceptance_normalizer_20261101/boot754.py')
ACTIVE = None


def utc():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def forward(sig, frame):
    if ACTIVE is not None and ACTIVE.poll() is None:
        ACTIVE.send_signal(sig)


def cpusec(who):
    usage = resource.getrusage(who)
    return usage.ru_utime+usage.ru_stime


def launch(stage):
    global ACTIVE
    parent_before = cpusec(resource.RUSAGE_SELF)
    attempts = []
    target = ROOT/('run844.py' if stage == 'probe' else 'engine844.py')
    arg = '_probe' if stage == 'probe' else stage
    for attempt in range(3):
        child_before = cpusec(resource.RUSAGE_CHILDREN)
        begin = time.monotonic()
        start = utc()
        ACTIVE = subprocess.Popen([PYTHON, '-I', '-S', '-B', BOOT, str(target), arg],
                                  cwd=str(ROOT.parents[1]), stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True, env=os.environ.copy())
        prefix = ''
        ready = select.select([ACTIVE.stdout], [], [], 90)[0]
        if ready:
            prefix = ACTIVE.stdout.readline()
        if stage == 'probe' and ready:
            # Child sets its own SIGINT handler before READY. Forward an actual
            # supervisor interrupt to this one newly owned child only.
            nextline = ACTIVE.stdout.readline()
            prefix += nextline
            assert 'READY_INTERRUPT844' in nextline
            signal.raise_signal(signal.SIGINT)
        if not ready:
            ACTIVE.terminate()
        try:
            out, err = ACTIVE.communicate(timeout=90)
        except subprocess.TimeoutExpired:
            ACTIVE.terminate()
            out, err = ACTIVE.communicate(timeout=10)
        elapsed = time.monotonic()-begin
        cpu = cpusec(resource.RUSAGE_CHILDREN)-child_before
        record = dict(stage=stage, attempt=attempt, start=start, finish=utc(),
                      wall_seconds=elapsed, child_cpu=cpu, returncode=ACTIVE.returncode,
                      pid=ACTIVE.pid, collected=True,
                      startup_stall=(not ready and elapsed >= 90 and cpu < 1))
        attempts.append(record)
        logbase = ROOT/'generated'/f'{stage}_attempt{attempt}'
        logbase.with_suffix('.stdout').write_text(prefix+out)
        logbase.with_suffix('.stderr').write_text(err)
        logbase.with_suffix('.json').write_text(dump(record)+'\n')
        ACTIVE = None
        if record['startup_stall'] and attempt < 2:
            continue  # previous handle is fully collected before replacement
        expected = 130 if stage == 'probe' else 0
        result = dict(stage=stage, attempts=attempts,
                      parent_cpu=cpusec(resource.RUSAGE_SELF)-parent_before,
                      success=record['returncode'] == expected)
        (ROOT/'generated'/(stage+'_SUPERVISOR.json')).write_text(dump(result)+'\n')
        print(dump(result), flush=True)
        assert result['success'], err[-4000:]
        return result
    raise RuntimeError('Exhausted collected startup relaunches')


def gate():
    paths = [ROOT/'generated'/x/'RESULT.json' for x in ('controls', 'pilot')]
    results = [json.loads(p.read_text()) for p in paths]
    assert results[1]['required_pilot_passed']
    supervisors = [json.loads((ROOT/'generated'/(x+'_SUPERVISOR.json')).read_text())
                   for x in ('probe', 'controls', 'pilot')]
    spent = {k: sum(r['meters'][k] for r in results) for k in results[0]['meters']}
    # Two remaining full catalogues, doubled. Fixed per-catalogue upper bounds,
    # not outcome-selected reductions; observed pilot actuals remain retained.
    per_catalogue = dict(observations=7064, labels=600000, transitions=125000,
                         pairs=540, incidences=20000, graph=0,
                         parser_consumer=41114, bytes=40*1024**2)
    delivery = dict(observations=0, labels=100000, transitions=1000, pairs=0,
                    incidences=1000, graph=0, parser_consumer=10000, bytes=8*1024**2)
    limits = dict(observations=100000, labels=6000000, transitions=1100000,
                  pairs=6000, incidences=200000, graph=0,
                  parser_consumer=500000, bytes=512*1024**2)
    forecast = {k: spent[k]+4*per_catalogue[k]+delivery[k] for k in spent}
    measured_cpu = sum(s['parent_cpu']+sum(a['child_cpu'] for a in s['attempts']) for s in supervisors)
    launch_tails = sum(len(s['attempts']) for s in supervisors)+1
    pilot_cpu = sum(a['child_cpu'] for a in supervisors[-1]['attempts'])
    cpu_forecast = 240+measured_cpu+launch_tails+2*pilot_cpu+40
    passed = all(forecast[k] <= limits[k] for k in limits) and cpu_forecast <= 600
    receipt = dict(utc=utc(), passed=passed, rule='spent+twice_remaining+delivery',
                   spent=spent, per_catalogue_bound=per_catalogue,
                   doubled_remaining_catalogues=4, delivery=delivery, forecast=forecast,
                   limits=limits, measured_cpu=measured_cpu,
                   conservative_cpu_forecast=cpu_forecast, cpu_limit=600)
    (ROOT/'generated/AUTHORIZING_FORECAST.json').write_text(dump(receipt)+'\n')
    print(dump(receipt), flush=True)
    assert passed, 'Required resource pilot failed; dependent main forbidden'


def delivery():
    supers = [json.loads((ROOT/'generated'/(x+'_SUPERVISOR.json')).read_text())
              for x in ('probe', 'controls', 'pilot', 'main')]
    allresults = [json.loads((ROOT/'generated'/x/'RESULT.json').read_text())
                  for x in ('controls', 'pilot', 'main')]
    meters = {k: sum(r['meters'][k] for r in allresults) for k in allresults[0]['meters']}
    measured_cpu = sum(s['parent_cpu']+sum(a['child_cpu'] for a in s['attempts']) for s in supers)
    children = sum(len(s['attempts']) for s in supers)
    account = dict(utc=utc(), meters=meters, measured_supervised_cpu=measured_cpu,
                   owned_children=children, collected_children=children,
                   stalls=sum(a['startup_stall'] for s in supers for a in s['attempts']),
                   conservative_inclusive_cpu=math_ceil(measured_cpu+240+children+40),
                   preparation_admin_delivery_allowance=280, launch_tail_allowance=children,
                   scope='All attempts, controls, pilot routes/mutants, main/rebuild and delivery')
    assert account['conservative_inclusive_cpu'] <= 600
    manifest = []
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file():
            data = p.read_bytes()
            manifest.append(dict(path=str(p.relative_to(ROOT)), bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
    account['manifest_bytes_read'] = sum(x['bytes'] for x in manifest)
    account['conservative_label_charge'] = meters['labels']+100000
    account['conservative_byte_charge'] = meters['bytes']+account['manifest_bytes_read']+8*1024**2
    assert account['conservative_label_charge'] <= 6000000
    assert account['conservative_byte_charge'] <= 512*1024**2
    (ROOT/'GENERATED_MANIFEST.json').write_text(dump(manifest)+'\n')
    (ROOT/'DELIVERY_ACCOUNTING.json').write_text(dump(account)+'\n')
    for name, source in [('CONTROLS.json', 'controls/RESULT.json'),
                         ('PILOT.json', 'pilot/RESULT.json'), ('MAIN.json', 'main/RESULT.json'),
                         ('AUTHORIZING_FORECAST.json', 'AUTHORIZING_FORECAST.json')]:
        (ROOT/name).write_bytes((ROOT/'generated'/source).read_bytes())
    print(dump(account), flush=True)


def math_ceil(x):
    return int(x)+int(x != int(x))


def freeze():
    names = ('PROOF.md', 'PROTOCOL.md', 'engine844.py', 'consumer844.py',
             'report844.py', 'run844.py', 'REPRODUCE.md')
    def git(*args):
        return subprocess.check_output(['git', '-c', 'pack.threads=1', '-c', 'maintenance.auto=false',
                                        '-c', 'gc.auto=0', *args], cwd=str(ROOT.parents[1]))
    commit = git('rev-parse', 'HEAD').decode().strip()
    pins = []
    for name in names:
        path = ROOT/name
        data = path.read_bytes()
        rel = str(path.relative_to(ROOT.parents[1]))
        assert git('show', commit+':'+rel) == data
        pins.append(dict(path=rel, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                         git_blob=git('rev-parse', commit+':'+rel).decode().strip()))
    receipt = dict(original_freeze=commit, utc=utc(), start='2026-11-01T17:25:07Z',
                   pins=pins, unchanged_boot_sha256=hashlib.sha256(Path(BOOT).read_bytes()).hexdigest(),
                   stage='PRE_OUTCOME', authors=1,
                   independence='Separate algorithms; shared schema, definitions and renderer/parser')
    (ROOT/'FREEZE.json').write_text(dump(receipt)+'\n')
    (ROOT/'ORIGINAL_FREEZE_COMMIT.txt').write_bytes(git('cat-file', 'commit', commit))
    print(dump(receipt), flush=True)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == '_probe':
        signal.signal(signal.SIGINT, lambda *_: sys.exit(130))
        print('READY_INTERRUPT844', flush=True)
        signal.pause()
    elif mode == 'delivery':
        delivery()
    elif mode == 'freeze':
        freeze()
    else:
        signal.signal(signal.SIGINT, forward)
        signal.signal(signal.SIGTERM, forward)
        if mode == 'main':
            assert json.loads((ROOT/'generated/AUTHORIZING_FORECAST.json').read_text())['passed']
        launch(mode)
        if mode == 'pilot':
            gate()
