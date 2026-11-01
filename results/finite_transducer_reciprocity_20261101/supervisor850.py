print('ENTRY850_SUPERVISOR', flush=True)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import datetime as dt
import hashlib
import json
import os
import resource
import signal
import subprocess
import time
import traceback
import faulthandler
from schema850 import Meter, GLOBAL, COMPONENT, KEYS, ROOT, dump

START = dt.datetime(2026, 11, 1, 19, 4, 47, tzinfo=dt.timezone.utc)
PYTHON = '/Users/vycdev/eyeloop/venv/bin/python'
REPO = ROOT.parents[1]
BOOT = REPO/'results/prefix_acceptance_normalizer_20261101/boot754.py'
OUT = ROOT/'generated'
STREAMS = ('semantic.jsonl', 'physical.jsonl', 'certificates.jsonl', 'decisions.jsonl', 'report.json', 'consumer.json')
z = Meter(); children = []; stages = []; catalogue_meters = {}; stopped = None
signal.alarm(0); signal.setitimer(signal.ITIMER_REAL, 0)
faulthandler.enable()
os.environ.update(TMPDIR=str(OUT/'tmp'), XDG_CACHE_HOME=str(OUT/'cache'))


def save(path, value):
    raw = (dump(value)+'\n').encode(); Path(path).write_bytes(raw); z.add('bytes', len(raw))


def checkpoint(stage, phase):
    now = dt.datetime.now(dt.timezone.utc)
    row = dict(stage=stage, phase=phase, utc=now.isoformat(), awake_seconds=(now-START).total_seconds())
    stages.append(row)
    with (ROOT/'CHECKPOINTS.jsonl').open('a') as f:
        f.write(dump(row)+'\n')
    print(dump(row), flush=True)
    if phase == 'before' and row['awake_seconds'] >= 9000:
        raise RuntimeError('science cutoff: final30minutes reserved')


def launch(label, script, args=(), probe=False):
    checkpoint(label, 'before')
    cmd = [PYTHON, '-I', '-S', '-B', str(BOOT), str(ROOT/script), *map(str, args)]
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    p = subprocess.Popen(cmd, cwd=REPO, env=os.environ.copy(), stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    rec = dict(label=label, pid=p.pid, argv=cmd, collected=False, interrupted=probe)
    children.append(rec)
    try:
        if probe:
            # Blocking line read is for this newly owned handle only.
            assert p.stdout.readline().strip() == 'ENTRY850_INTERRUPT_PROBE'
            assert p.stdout.readline().strip() == 'READY_OWNED850'
            p.terminate()
        stdout, stderr = p.communicate(timeout=45)
    except BaseException:
        p.terminate()
        try:
            stdout, stderr = p.communicate(timeout=3)
        except subprocess.TimeoutExpired:
            p.kill(); stdout, stderr = p.communicate(timeout=3)
        rec.update(stall_or_exception=True, stdout=stdout, stderr=stderr)
        raise
    finally:
        rec.update(collected=p.poll() is not None, returncode=p.returncode)
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        rec['inclusive_cpu'] = after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
    rec.update(stdout=stdout, stderr=stderr, stall_or_exception=False)
    save(OUT/(label+'_child.json'), rec)
    expected = 23 if probe else 0
    if p.returncode != expected:
        raise RuntimeError(f'{label} exit {p.returncode}: {stderr}')
    if not probe and 'ENTRY850' not in stdout:
        raise RuntimeError('missing entry marker')
    checkpoint(label, 'after')


def add_meter(path):
    raw = Path(path).read_bytes(); z.add('bytes', len(raw)); n = json.loads(raw)
    for key in KEYS:
        z.add(key, n[key])
    return n


def seal(directory):
    manifests = {}
    for filename in STREAMS:
        raw = (directory/filename).read_bytes(); z.add('bytes', len(raw))
        manifests[filename] = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    save(directory/'SEALED.json', dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(), streams=manifests))
    return manifests


def full(name, algorithm, mutation='none'):
    target = OUT/name
    if target.exists():
        raise RuntimeError('absent storage precondition failed '+name)
    launch(name+'_emit', 'worker850.py', ['emit', '--algorithm', algorithm, '--mutation', mutation, '--output', target])
    producer = add_meter(target/'producer_meter.json')
    launch(name+'_consume', 'worker850.py', ['consume', '--output', target])
    consumer = add_meter(target/'consumer_meter.json')
    combined = {k: producer[k]+consumer[k] for k in KEYS}
    # Prepay seal hashing plus up to TWO complete stream comparisons per
    # catalogue in the component envelope; global meter charges actual reads.
    combined['bytes'] += 3*sum((target/f).stat().st_size for f in STREAMS)
    for k in KEYS:
        if combined[k] > COMPONENT[k]:
            raise RuntimeError(f'{name} component cap {k}: {combined[k]}>{COMPONENT[k]}')
    catalogue_meters[name] = combined
    seal(target)
    result = json.loads((target/'consumer.json').read_bytes())
    expected = 'PASS' if mutation == 'none' else 'REJECT'
    if result['status'] != expected:
        raise RuntimeError(f'{name}: expected {expected}, got {result}')
    return result


def compare(left, right):
    receipt = {}
    # Called only AFTER all six streams and consumer results of both are sealed.
    for filename in STREAMS:
        a = (OUT/left/filename).read_bytes(); b = (OUT/right/filename).read_bytes()
        z.add('bytes', len(a)+len(b)); z.add('rows')
        if a != b:
            raise RuntimeError(f'full-stream mismatch {left}/{right}/{filename}')
        receipt[filename] = dict(bytes=len(a), sha256=hashlib.sha256(a).hexdigest())
    return dict(equal=True, left=left, right=right, streams=receipt)


def gates():
    for key in KEYS:
        if z.n[key] > GLOBAL[key]:
            raise RuntimeError(f'global cap {key}: {z.n[key]}>{GLOBAL[key]}')
    if len(children) > 31:
        raise RuntimeError('child launch cap')
    own = resource.getrusage(resource.RUSAGE_SELF)
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    measured = own.ru_utime+own.ru_stime+child.ru_utime+child.ru_stime
    if measured + 320 + len(children) > 600:
        raise RuntimeError('inclusive conservative CPU cap')
    return measured


def prospective():
    envelope = dict(constructions=14*1260*5+8370+2500+400,
                    transitions=14*300000+1000000+500000+100000,
                    visits=14*500000+1000000+500000+100000,
                    labels=14*700000+1000000+500000+100000,
                    rows=14*20000+10000+100000+10000,
                    bytes=14*20000000+20000000+100000000+100000000)
    assert all(envelope[k] <= GLOBAL[k] for k in KEYS)
    assert 31*(7+1)+320 <= 600
    literal_initial = dict(constructions=2*(6*1260*5+8370+2500)+400,
                           transitions=2*(6*300000+1000000+500000)+100000,
                           visits=2*(6*500000+1000000+500000)+100000,
                           labels=2*(6*700000+1000000+500000)+100000,
                           rows=2*(6*20000+10000+100000)+10000,
                           bytes=2*(6*20000000+20000000+100000000)+100000000)
    assert all(literal_initial[k] <= GLOBAL[k] for k in KEYS)
    save(ROOT/'PRELAUNCH_BOUNDS.json', dict(full_schedule=envelope, caps=GLOBAL,
         literal_initial_spent_plus_twice_remaining_plus_delivery=literal_initial,
         initial_cpu_forecast=320+2*15*8,
         cpu_bound=568, reserve_catalogues=8, construction_breakdown='14*1260*5+8370+2500+400',
         no_scientific_outcomes_read=True, original_freeze=json.loads((ROOT/'FROZEN_PINS.json').read_bytes())))


def forecast():
    measured = gates()
    # Main A + absent-storage main B each include emit and consumer. Reserve
    # eight includes the two extra equivalents due to doubling remaining.
    remaining = {k: 2*COMPONENT[k] for k in KEYS}
    delivery = dict(constructions=400, transitions=100000, visits=100000,
                    labels=100000, rows=10000, bytes=100000000)
    literal = {k: z.n[k]+2*remaining[k]+delivery[k] for k in KEYS}
    with_reserve = {k: literal[k]+6*COMPONENT[k] for k in KEYS}
    cpu = measured + 320 + len(children) + 2*4*8 + 6*2*8
    result = dict(spent=z.n.copy(), remaining=remaining, delivery=delivery,
                  literal_spent_plus_twice_remaining_plus_delivery=literal,
                  plus_six_undrawn_reserve_catalogues=with_reserve,
                  measured_cpu=measured, conservative_cpu_forecast=cpu,
                  elapsed_awake=(dt.datetime.now(dt.timezone.utc)-START).total_seconds())
    save(ROOT/'FORECAST.json', result)
    assert all(with_reserve[k] <= GLOBAL[k] for k in KEYS), result
    assert cpu <= 600, result


def run():
    prospective()
    launch('interrupt_rehearsal', 'probe850.py', probe=True)
    launch('controls', 'controls850.py')
    control_meter = add_meter(OUT/'control_meter.json')
    assert control_meter['constructions'] <= 2500
    controls = json.loads((OUT/'controls.json').read_bytes())
    assert controls['pass_all']
    save(ROOT/'CONTROLS.json', controls)
    cold_a = full('cold_A', 'A')
    cold_b = full('cold_B_absent', 'B')
    save(ROOT/'COLD_COMPARISON.json', compare('cold_A', 'cold_B_absent'))
    launch('tiny_oracle', 'oracle850.py')
    oracle_meter = add_meter(OUT/'oracle_meter.json')
    assert oracle_meter['constructions'] <= 8370
    oracle = json.loads((OUT/'oracle.json').read_bytes())
    report = json.loads((OUT/'cold_A/report.json').read_bytes())
    by_model = {i['table']['id']: i['certificate'] for i in report['models']}
    for row in oracle['answers']:
        z.add('rows')
        assert (row['verdict'], row['witness']) == (by_model[row['model']]['verdict'], by_model[row['model']]['witness'])
    for a in (3, 27, 30):
        assert [by_model[f'{name}_A{a}']['verdict'] for name in ('GOOD', 'BAD', 'REDUNDANT', 'FORK')] == ['YES', 'NO', 'YES', 'YES']
    assert by_model['U3_3']['verdict'] == 'NO'
    save(ROOT/'ORACLE.json', oracle)
    mutant_results = {}
    for mutation in ('second', 'inverse'):
        name = 'mutant_'+mutation
        result = full(name, 'A', mutation)
        mutant = json.loads((OUT/name/'report.json').read_bytes())
        assert len(mutant['traces']) == len(report['traces'])
        changed = unchanged = empty = 0
        for old, new in zip(report['traces'], mutant['traces']):
            z.add('rows'); z.add('visits')
            assert (old['model'], old['word']) == (new['model'], new['word'])
            if old == new:
                unchanged += 1
            else:
                changed += 1
            if not old['word']:
                assert old == new
                empty += 1
        if mutation == 'second':
            assert result['errors'].get('second_update', 0) and result['errors'].get('no_witness_source', 0)
        else:
            assert result['errors'].get('inverse_update', 0) and result['inverse_failures'] > 0
        assert changed and unchanged and empty == len(report['models'])
        mutant_results[mutation] = dict(consumer=result, changed=changed, unchanged=unchanged, empty=empty,
                                        schema_or_hash_rejection_credit=False)
    save(ROOT/'MUTANTS.json', mutant_results)
    checkpoint('required_gates_and_forecast', 'before'); forecast(); checkpoint('required_gates_and_forecast', 'after')
    main_a = full('main_A', 'A')
    main_b = full('main_B_absent', 'B')
    save(ROOT/'REBUILD.json', compare('main_A', 'main_B_absent'))
    save(ROOT/'UNCHANGED_MAIN.json', compare('cold_A', 'main_A'))
    final_report = json.loads((OUT/'main_A/report.json').read_bytes())
    certificates = [dict(model=i['table']['id'], **i['certificate']) for i in final_report['models']]
    save(ROOT/'CERTIFICATES.json', certificates)
    witness_counts = {}
    for cert in certificates:
        z.add('rows')
        if cert['witness'] is not None:
            length = str(len(cert['witness']))
            witness_counts[length] = witness_counts.get(length, 0)+1
    summary = dict(status='FINITE_TRANSDUCER_RECIPROCITY_COMPLETE', consumer=main_a,
                   exact_witness_length_counts=witness_counts,
                   extra_witness_traces=main_a['traces']-1196,
                   oracle_words=oracle['words'], models=final_report['summary'],
                   reachable_pair_total=sum(len(c['pairs']) for c in certificates),
                   unreachable_pair_total=sum(len(c['unreachable']) for c in certificates),
                   controls=len(controls['routes']), readable_eye_text=False,
                   native_scope='Eight fixed embeddings, six literal words each; no native table search')
    save(ROOT/'SUMMARY.json', summary)
    gates()


try:
    run()
except BaseException as error:
    stopped = dict(type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
    save(ROOT/'STOP.json', stopped)
    print(dump(stopped), flush=True)
finally:
    measured = gates()
    save(ROOT/'ACCOUNTING.json', dict(meter=z.n, catalogue_meters=catalogue_meters,
          measured_scientific_and_controller_cpu=measured, conservative_inclusive_cpu=measured+320+len(children),
          preparations_delivery_admin_allowance=320, launch_tail_allowance=len(children),
          children=children, collected=sum(c['collected'] for c in children), launched=len(children),
          stalls=sum(c.get('stall_or_exception', False) for c in children),
          relaunches=0, stopped=stopped))
    # Every generated stream has an exact compact manifest; no bulk is staged.
    manifest = []
    for path in sorted(OUT.rglob('*')):
        if path.is_file() and 'cache' not in path.parts and 'tmp' not in path.parts:
            raw = path.read_bytes()
            manifest.append(dict(path=str(path.relative_to(ROOT)), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()))
    (ROOT/'GENERATED_MANIFEST.json').write_text(dump(manifest)+'\n')
    checkpoint('science_finish', 'after')
if stopped:
    sys.exit(1)
