"""Frozen serial worker and owned-child supervisor. All outputs task-local."""
import os
import sys
import signal
import faulthandler
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
G = D/'generated'
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
            'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key] = '1'
for key, sub in (('TMPDIR','tmp'),('XDG_CACHE_HOME','cache'),('PYTHONPYCACHEPREFIX','cache')):
    (G/sub).mkdir(parents=True, exist_ok=True)
    os.environ[key] = str(G/sub)
for which in (signal.ITIMER_REAL, signal.ITIMER_VIRTUAL, signal.ITIMER_PROF):
    signal.setitimer(which, 0)
signal.signal(signal.SIGALRM, signal.SIG_IGN)
faulthandler.enable()
print('ENTRY846 '+str(os.getpid())+' '+repr(sys.argv[1:]), flush=True)

import json
import time
import resource
import subprocess
from datetime import datetime, timezone
from collections import Counter, defaultdict
from hashlib import sha256
from law846 import configs_a, configs_b, count_formulas, status
from recipes846 import recipes
from report846 import canonical
from consumer846 import copy_identity
from pipeline846 import pipeline, compare

BOOT = D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py'
PYTHON = '/Users/vycdev/eyeloop/venv/bin/python'
START = '2026-11-01T18:13:12+00:00'
CUTOFF = '2026-11-01T20:43:12+00:00'
FULL_BOUNDS = dict(observations=7334, label_charges=650000, transitions=320000,
                   pairs=540, incidences=30000, graphs=0,
                   parser_consumer_records=45000, bytes_touched=80*2**20)
CONTROL_BOUNDS = dict(observations=8000, label_charges=400000, transitions=200000,
                      pairs=3000, incidences=100000, graphs=0,
                      parser_consumer_records=100000, bytes_touched=64*2**20)
RESERVE = dict(observations=2000, label_charges=200000, transitions=100000,
               pairs=200, incidences=10000, graphs=0,
               parser_consumer_records=30000, bytes_touched=128*2**20)
CAPS = dict(observations=100000, label_charges=6000000, transitions=3000000,
            pairs=10000, incidences=400000, graphs=0,
            parser_consumer_records=500000, bytes_touched=1024*2**20)


def utc():
    return datetime.now(timezone.utc).isoformat()


def write(name, obj):
    (D/name).write_text(json.dumps(obj, indent=2, sort_keys=True)+'\n')


def load(name):
    return json.loads((D/name).read_text())


def checkpoint(stage, detail):
    record = dict(utc=utc(), stage=stage, detail=detail, own_cpu=time.process_time())
    with (D/'CHECKPOINTS.jsonl').open('a') as out:
        out.write(canonical(record)+'\n')
    print(canonical(record), flush=True)


def ensure_time(stage):
    checkpoint(stage+' BEFORE', 'clock checked')
    if utc() >= CUTOFF:
        raise RuntimeError('SCIENCE_CUTOFF')


def total_meters():
    state = load('ACCOUNTING_STATE.json') if (D/'ACCOUNTING_STATE.json').exists() else []
    return {k:sum(r['meters'].get(k, 0) for r in state) for k in CAPS}


def record_route(name, result, meters):
    state = load('ACCOUNTING_STATE.json') if (D/'ACCOUNTING_STATE.json').exists() else []
    state.append(dict(name=name, utc=utc(), result=result, meters=meters))
    write('ACCOUNTING_STATE.json', state)  # retain work before any assertion
    bound = FULL_BOUNDS if name.startswith(('pilot','mutant','main')) else CONTROL_BOUNDS
    for key in CAPS:
        if meters.get(key, 0) > bound[key]:
            raise RuntimeError('component estimate miss '+name+' '+key)
    for key, value in total_meters().items():
        if value+RESERVE[key] > CAPS[key]:
            raise RuntimeError('cap '+key)


def do_route(name, **kw):
    result, meters = pipeline(G/name, **kw)
    record_route(name, result, meters)
    return result


def require_lawful(result, incomplete=False):
    assert result['integrity_ok'], result
    assert result['incomplete'] if incomplete else result['law_pass'], result


def identity_preflight():
    rows = recipes()
    identities = [copy_identity(r) for r in rows]
    rebuilt = []
    for identity in identities:
        kind, fields, block, entering = json.loads(identity)
        assert kind == 'copy'
        n, a, f, order, reset = fields
        r = dict(config=dict(N=n,A=a,F=f,order=order,reset=reset),block=block,entering=entering)
        assert r in rows
        rebuilt.append(copy_identity(r))
    assert Counter(rebuilt) == Counter(identities)
    assert len(rows) == len(set(identities)) == 90
    old = defaultdict(list)
    for r in rows:
        c = r['config']
        e = [c['order'].index(x) for x in r['entering']]
        role = 'first-first' if e == [0,0] else ('first-last' if e[0] == 0 else 'last-second')
        key = canonical([c['N'],r['block'],role])
        old[key].append(copy_identity(r))
    collisions = {k:v for k,v in old.items() if len(v)>1}
    assert len(old) == 72 and len(collisions) == 18
    assert sum(len(v)-1 for v in collisions.values()) == 18
    write('IDENTITY_PREFLIGHT.json', dict(utc=utc(), recipes=90, unique=90,
          all_roundtrips=True, all_semantic_recipe_fields_in_id=True,
          discriminator='none: distinct blocks and entering pairs in every context',
          no_outcomes_yet=True, old_unique=72, old_collision_excess=18,
          old_ambiguous_rows=36, collision_groups=collisions,
          identities=sorted(identities)))


def preflight():
    formulas = count_formulas()
    assert formulas['by_allowed_size'] == formulas['by_reset_branch'] == [81,512,2550]
    assert formulas['traces'] == 6519 and formulas['tags'] == 455
    enumerated = []
    for generator in (configs_a, configs_b):
        configs = generator('full')
        counts = Counter(status(c) for c in configs)
        count = sum(sum(c['A']**l for l in range((2 if c['N']==83 else 3)+1))
                    for c in configs if status(c)=='FEASIBLE')
        labels = sum(sum(l*c['A']**l for l in range((2 if c['N']==83 else 3)+1))
                     for c in configs if status(c)=='FEASIBLE')
        assert count == 6519 and labels == 13916 and len(configs)==455
        assert counts == dict(FEASIBLE=224,IMPOSSIBLE=222,NO_RESET=9)
        enumerated.append(dict(traces=count, labels=labels, tags=dict(counts)))
    forecast = {k:8*FULL_BOUNDS[k]+CONTROL_BOUNDS[k]+RESERVE[k] for k in CAPS}
    assert forecast['observations'] <= 80000
    assert all(forecast[k] <= CAPS[k] for k in CAPS)
    write('PRELAUNCH_PROOF.json', dict(utc=utc(), formulas=formulas,
          independent_parameter_enumerations=enumerated, forecast=forecast,
          forecast_cpu=520, cpu_cap=600, actual_catalogues=6,
          equivalent_forecast_catalogues=8, full_bounds=FULL_BOUNDS,
          control_bounds=CONTROL_BOUNDS, reserves=RESERVE, caps=CAPS))
    identity_preflight()


def controls():
    ensure_time('controls')
    preflight()
    cases = [('baseline',dict(scope='micro')),
             ('whole_rule_rename',dict(scope='micro',renamed=True)),
             ('empty_collection',dict(scope='empty')),
             ('no_change',dict(scope='micro',mode='nochange')),
             ('genuine_zero',dict(scope='zero')),
             ('genuine_capped',dict(scope='micro',capped=True)),
             ('permutation',dict(scope='copyonly',fault='permutation')),
             ('equal_wire_companions',dict(scope='copyonly'))]
    faults = ['wrong_reset','wrong_order','wrong_inverse','capacity_plus_one',
              'omit_impossible','omit_no_reset','omit_epsilon','omit_zero',
              'free_mask','free_schedule','false_full_range','false_correction',
              'alter_report','alter_verdict','cap_as_exact','omit_unchanged','old_id']
    results = []
    for name, kw in cases:
        r = do_route('control_'+name, **kw)
        require_lawful(r, name == 'genuine_capped')
        results.append(dict(name=name, expected='lawful_or_incomplete', result=r))
    for name in faults:
        kw = dict(scope='copyonly' if name in ('omit_unchanged','old_id') else 'micro',
                  fault=name, capped=name=='cap_as_exact')
        r = do_route('control_'+name, **kw)
        assert not r['integrity_ok'] or not r['law_pass'], (name,r)
        if name == 'old_id':
            assert r['copy_rows']==90 and r['unique_copy_ids']==72 and r['collision_excess']==18 and r['ambiguous_rows']==36
            raw = json.loads((G/('control_'+name)/'copies.json').read_text())
            assert Counter(row['recipe']['config']['A'] for row in raw if row['recipe']['config']['N']==83) == {27:18,30:18}
            assert r['summary']['copy_law']==0 and r['summary']['copy_inverse']==0
        results.append(dict(name=name, expected='fault_detected', result=r))
    # Equal literal wires across DIFFERENT full IDs are retained and accepted.
    copies = json.loads((G/'control_equal_wire_companions/copies.json').read_text())
    groups = defaultdict(list)
    for row in copies:
        groups[canonical([row['left'],row['right']])].append(row['id'])
    companions = [ids for ids in groups.values() if len(set(ids))>1]
    assert companions
    reordered = json.loads((G/'control_permutation/copies.json').read_text())
    assert Counter(canonical(x) for x in copies) == Counter(canonical(x) for x in reordered)
    assert copies != reordered
    totals = total_meters()
    assert all(totals[k] <= CONTROL_BOUNDS[k] for k in CAPS), totals
    write('CONTROLS.json', dict(utc=utc(), lawful=8, rejected=17, cases=results,
          equal_wire_different_id_groups=companions, permutation_list_multimap_equal=True,
          all_reports_fully_parsed=True, exceptions=0, controls_meters=totals))
    checkpoint('controls AFTER', '8 legal /17 faults; all entire reports consumed')


def pilot():
    ensure_time('cold pilot')
    assert load('CONTROLS.json')['rejected']==17
    a = do_route('pilot_A', route='A')
    b = do_route('pilot_B', route='B')  # absent storage; never opens A
    comparison = compare(G/'pilot_A',G/'pilot_B')
    write('PILOT.json', dict(utc=utc(), A=a, B=b, comparison=comparison,
                            both_streams_sealed_before_comparison=True))
    require_lawful(a)
    require_lawful(b)
    assert comparison['all_equal']
    checkpoint('cold pilot AFTER', 'both6519+455+90 routes accepted and equal')


def mutants():
    ensure_time('full physical mutants')
    assert load('PILOT.json')['comparison']['all_equal']
    all_results = []
    for mode in ('forbidden','current'):
        r = do_route('mutant_'+mode, route='A', mode=mode)
        s = r['summary']
        all_results.append(dict(mode=mode, result=r))
        write('MUTANTS.json', dict(utc=utc(), results=all_results, complete=len(all_results)==2))
        assert r['integrity_ok'] and not r['law_pass'], r
        assert (s['traces'],s['tags'],s['copies']) == (6519,455,90)
        assert s['law']>0 and s['inverse']>0 and s['unaffected']>0
        if mode == 'forbidden':
            assert s['forbidden']>0 and s['mask_empty_traces']==s['mask_empty_unaffected']
        else:
            assert s['doubles']>0 and s['law']==6295 and s['unaffected']==224
    checkpoint('full physical mutants AFTER', 'both complete semantic routes rejected on law, no interface error')


def authorize():
    ensure_time('pre-main forecast')
    assert load('MUTANTS.json')['complete']
    spent = total_meters()
    # Two remaining catalogues; pay twice remaining (four) plus delivery reserve.
    forecast = {k:spent[k]+4*FULL_BOUNDS[k]+RESERVE[k] for k in CAPS}
    supervisor = load('OWNED_CHILDREN.json')
    measured_cpu = sum(r['supervised_cpu'] for r in supervisor)
    # 300 seconds prep/admin/delivery; four20second full equivalents;20tail reserve.
    cpu_forecast = 300+measured_cpu+80+20
    passed = forecast['observations']<=80000 and all(forecast[k]<=CAPS[k] for k in CAPS) and cpu_forecast<=600
    write('MAIN_AUTHORIZATION.json', dict(utc=utc(), spent=spent, twice_remaining_catalogues=4,
          forecast=forecast, caps=CAPS, measured_owned_cpu=measured_cpu,
          inclusive_cpu_forecast=cpu_forecast, passed=passed))
    assert passed, 'FAILED_INCLUSIVE_FORECAST'
    checkpoint('pre-main forecast AFTER', forecast)


def main_routes():
    ensure_time('main and independent absent-storage rebuild')
    assert load('MAIN_AUTHORIZATION.json')['passed']
    a = do_route('main_A',route='A')
    b = do_route('main_B',route='B')
    comparison = compare(G/'main_A',G/'main_B')
    write('MAIN.json', dict(utc=utc(), A=a, B=b, comparison=comparison,
                           both_streams_sealed_before_comparison=True))
    require_lawful(a)
    require_lawful(b)
    assert comparison['all_equal']
    write('SCIENCE_SEALED.json', dict(utc=utc(), verdict='REPLICATION_COMPLETE',
           lawful_full_catalogues=4, mutant_full_catalogues=2, actual_full_traces=39114,
           eight_catalogue_equivalent_traces=52152, no_postpilot_repair=True,
           historical844='FAILED_REQUIRED_PILOT', all_stages_complete=True))
    checkpoint('main AFTER', 'four lawful +two mutants complete; science sealed')


def supervisor(stage):
    ensure_time('supervisor '+stage)
    command = [PYTHON,'-I','-S','-B',str(BOOT),str(D/'run846.py'),'worker',stage]
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    own_before, wall = time.process_time(), time.monotonic()
    log = G/('owned_'+stage+'.log')
    with log.open('w') as out:
        child = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, bufsize=1)
        forwarded = False
        try:
            if stage == 'probe':
                first = child.stdout.readline()
                out.write(first)
                ready = child.stdout.readline()
                out.write(ready)
                assert ready.strip() == 'PROBE_READY846'
                child.send_signal(signal.SIGINT)
                forwarded = True
            remaining, _ = child.communicate(timeout=90)
            out.write(remaining)
        except BaseException:
            if child.poll() is None:
                child.send_signal(signal.SIGTERM)
            remaining, _ = child.communicate(timeout=10)
            out.write(remaining)
            raise
        finally:
            code = child.wait()
            after = resource.getrusage(resource.RUSAGE_CHILDREN)
            used = after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
            elapsed = time.monotonic()-wall
            record = dict(stage=stage, utc=utc(), pid=child.pid, returncode=code,
                          collected=True, forwarded_SIGINT=forwarded, wall_seconds=elapsed,
                          child_cpu=used, parent_cpu=time.process_time()-own_before,
                          supervised_cpu=used+time.process_time()-own_before,
                          startup_stall=elapsed>=90 and used<1, relaunches=0)
            records = load('OWNED_CHILDREN.json') if (D/'OWNED_CHILDREN.json').exists() else []
            records.append(record)
            write('OWNED_CHILDREN.json',records)
            print(log.read_text(),end='',flush=True)
    assert code == (130 if stage=='probe' else 0), record
    checkpoint('supervisor '+stage+' AFTER', record)


if __name__ == '__main__':
    if sys.argv[1] == 'supervise':
        supervisor(sys.argv[2])
    elif sys.argv[1] == 'worker':
        resource.setrlimit(resource.RLIMIT_CPU,(180,180))
        stage = sys.argv[2]
        if stage == 'probe':
            print('PROBE_READY846',flush=True)
            try:
                signal.pause()
            except KeyboardInterrupt:
                sys.exit(130)
        else:
            dict(controls=controls,pilot=pilot,mutants=mutants,
                 authorize=authorize,main=main_routes)[stage]()
    else:
        raise SystemExit('explicit supervise/worker stage required')
