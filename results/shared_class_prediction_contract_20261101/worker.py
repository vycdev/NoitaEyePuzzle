"""Serial scientific stages. No workers/threads/descendants are created."""
import os
import sys
import signal
import faulthandler
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL,0)
faulthandler.enable()
print('ENTRY817',flush=True)
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[name]='1'
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
import hashlib
import itertools
import json
import time
import resource
from datetime import datetime,timezone

def stamp(): return datetime.now(timezone.utc).isoformat()
def dump(o): return json.dumps(o,sort_keys=True,separators=(',',':'))
def write(name,obj): (ROOT/name).write_text(dump(obj)+'\n')
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while b:=f.read(1048576): h.update(b)
    return dict(bytes=path.stat().st_size,sha256=h.hexdigest())

stage=sys.argv[1]
resource.setrlimit(resource.RLIMIT_CPU,(280,285))
start_cpu=time.process_time(); start_utc=stamp()

def census(impl,directory,limit=None):
    directory.mkdir(parents=True,exist_ok=False)
    ss={g:impl.sources(g) for g in ((0,1),(1,0))}
    (directory/'sources.json').write_text(dump({''.join(map(str,g)):v for g,v in ss.items()})+'\n')
    counters=dict(keys=0,pairs=0,suffix_iso=0,tail_iso=0,tail_not_iso=0,suffix_named_equal=0,suffix_named_unequal=0,
                  full_iso=0,full_not_iso=0,full_unaligned=0)
    witnesses={}
    with (directory/'semantics.jsonl').open('w') as semantic,(directory/'reports.jsonl').open('w') as reports:
        for kid,k in enumerate(itertools.islice(impl.keys(),limit)):
            obj=impl.record(k,kid,ss[k[2]])
            line=dump(obj)
            semantic.write(line+'\n'); reports.write(impl.row_report(obj)+'\n')
            counters['keys']+=1
            for sid,v in enumerate(obj['outcomes']):
                f=ss[k[2]][sid]
                counters['pairs']+=1; counters['suffix_iso']+=v[0]; counters['tail_iso']+=v[1]
                counters['tail_not_iso']+=1-v[1]
                if v[2]==-1: counters['full_unaligned']+=1
                elif v[2]: counters['full_iso']+=1
                else: counters['full_not_iso']+=1
                eq=v[3]==(1<<len(f['s']))-1
                counters['suffix_named_equal' if eq else 'suffix_named_unequal']+=1
                for name,condition in [('H2_counterexample',not v[1]),('H2_compatible',v[1]),('H3_counterexample',not eq)]:
                    if condition and name not in witnesses:
                        witnesses[name]=dict(key=k,source=f,outcomes=v)
    expected_keys=3456 if limit is None else limit
    assert counters['keys']==expected_keys and counters['pairs']==expected_keys*702
    assert counters['suffix_iso']==counters['pairs']
    result=dict(status='EXACT',utc=stamp(),counts=counters,witnesses=witnesses,
                files={p.name:digest(p) for p in sorted(directory.iterdir())})
    # Seal before ANY output of another implementation is opened.
    (directory/'SEAL.json').write_text(dump(result)+'\n')
    return result

if stage=='controls':
    import controls
    write('CONTROLS.json',controls.run())
elif stage=='pilot':
    import primary
    import independent
    import pipeline
    primary.row_report=pipeline.row_report
    t=time.process_time(); left=census(primary,ROOT/'generated/pilot_primary',12); ptime=time.process_time()-t
    t=time.process_time(); right=census(independent,ROOT/'generated/pilot_rebuild',12); qtime=time.process_time()-t
    assert left['files']==right['files'] and left['counts']==right['counts']
    tested=detected=0; saved=None
    t=time.process_time()
    for k in itertools.islice(primary.keys(),12):
        for f in primary.sources(k[2]):
            route=pipeline.route(k,f,fault='reverse_word')
            expected=independent.expected(k,f)
            changed=dump(route['semantic'])!=dump(expected)
            if changed:
                tested+=1
                assert json.loads(route['final_report'])['decision']=='FAILED_CONTROL'
                detected+=1
                if saved is None: saved=dict(key=k,source=f,report=route['final_report'])
    sensitivity_cpu=time.process_time()-t
    assert detected>0
    # Per-key cost scaled by full cardinality, not by observed successes.
    past=[]
    log=ROOT/'RUNTIME.jsonl'
    if log.exists(): past=[json.loads(s) for s in log.read_text().splitlines()]
    prior=sum(v['cpu_total']+3 for v in past)+20+time.process_time()
    # Include an entire full second reconstruction, cold starts and50 deliveryCPU.
    forecast=prior+2*((ptime+qtime)*288+6*3+50)
    ready=forecast<600
    write('PILOT.json',dict(status='PASS' if ready else 'PILOT_TOO_SLOW',slice_keys=12,pairs=8424,
          primary_cpu=ptime,rebuild_cpu=qtime,sensitivity_cpu=sensitivity_cpu,
          wrong_action_changed=tested,detected_in_final_report=detected,sample=saved,
          prior_charge=prior,factor2_full_forecast_cpu=forecast,limit_cpu=600,
          full_domain_bound=3456,main_authorized=ready,seal_match=True))
elif stage in ('main','rebuild'):
    pilot=json.loads((ROOT/'PILOT.json').read_text()); assert pilot['main_authorized']
    if stage=='main':
        import primary
        import pipeline
        primary.row_report=pipeline.row_report
        impl=primary
    else:
        import independent
        impl=independent
    result=census(impl,ROOT/('generated/'+stage))
    write('MAIN.json' if stage=='main' else 'REBUILD_SEAL.json',result)
elif stage=='compare':
    # First primary-output access by rebuild/compare comes AFTER independent seal.
    main=json.loads((ROOT/'MAIN.json').read_text()); second=json.loads((ROOT/'REBUILD_SEAL.json').read_text())
    assert main['files']==second['files'] and main['counts']==second['counts']
    matched=[]
    for name in main['files']:
        a=ROOT/'generated/main'/name; b=ROOT/'generated/rebuild'/name
        with a.open('rb') as x,b.open('rb') as y:
            while True:
                lx=x.read(1048576); ly=y.read(1048576)
                assert lx==ly
                if not lx: break
        matched.append(name)
    import independent
    verified=[]
    for name,w in main['witnesses'].items():
        o=independent.expected(w['key'],w['source'])
        if name=='H2_counterexample': assert not o['values'][1]
        if name=='H3_counterexample': assert o['values'][3]!=(1<<len(w['source']['s']))-1
        verified.append(name)
    write('REBUILD.json',dict(status='PASS',sealed_before_primary_read=True,byte_identical=matched,
          witness_validation=verified,decision='NO_NONTRIVIAL_PREDICTION_READY',scope='H1/H2/H3 and declared schemas only',
          N5='NOT_RUN_PROSPECTIVE',N4_schema_I='STRUCTURALLY_EMPTY',missing=0,capped=0,failed=0))
elif stage=='interrupt_child':
    def stop(signum,frame):
        print('OWN_CHILD_TERMINATION_COLLECTABLE',flush=True)
        raise SystemExit(0)
    signal.signal(signal.SIGTERM,stop)
    time.sleep(10)
    raise RuntimeError('interruption rehearsal was not forwarded')
else: raise ValueError(stage)

write('generated/'+stage+'_worker.json',dict(stage=stage,start_utc=start_utc,end_utc=stamp(),cpu=time.process_time()-start_cpu,
                                            descendants_created=0,threads_created=0))
print('DONE817 '+stage,flush=True)
