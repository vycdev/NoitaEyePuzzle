"""Serial supervisor and prospective authorization. Stdlib only; owner boot754."""
import os,sys,signal,faulthandler,time,json,hashlib,subprocess,resource,ast
from pathlib import Path
from datetime import datetime,timezone
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'),TMP=str(D/'generated/tmp'),TEMP=str(D/'generated/tmp'),
                  XDG_CACHE_HOME=str(D/'generated/cache'),PYTHONPYCACHEPREFIX=str(D/'generated/cache'),
                  UV_THREADPOOL_SIZE='1',NOITA_DATA_ROOT=str(D/'generated/NO_INPUT'),EDIT_NAMESPACE='855000000')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[k]='1'
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
faulthandler.enable()
print('ENTRY supervisor '+sys.argv[1],flush=True)
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py'
START=datetime.fromisoformat('2026-11-01T20:52:51+00:00')
FILES=['PROOF.md','PROTOCOL.md','BUDGET_PROOF.md','PREPARATION.md','spec.py','engine_a.py','engine_b.py','consumer_c.py','pipeline.py','worker.py','run.py']

def now(): return datetime.now(timezone.utc)
def dump(x): return json.dumps(x,sort_keys=True,indent=2)+'\n'
def write(name,x): (D/name).write_text(dump(x))
def get(name): return json.loads((D/name).read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def check(stage,delivery=False):
    elapsed=(now()-START).total_seconds()
    if elapsed>(10800 if delivery else 9000): raise RuntimeError('measured awake deadline')
    with (D/'CHECKPOINTS.jsonl').open('a') as f: f.write(json.dumps(dict(stage=stage,utc=now().isoformat(),awake_seconds=elapsed))+'\n')
def static():
    for f in FILES:
        if f.endswith('.py'): ast.parse((D/f).read_text(),filename=f)
    # Independent closed-loop integer arithmetic; no recipe enumeration or physical execution.
    rows=12*sum(3**j for j in range(4))+24*6
    events=12*sum(j*3**j for j in range(4))+24*7
    kernel=2*(5*3+83*27+83*30)
    propagation=12*(4+3+(3+9)+(3+9+27))
    catalogue=8*rows+2*kernel+propagation
    schedules=[]
    for count in (6+8,4+2*2+8):
        rec=dict(catalogues=count,occurrences=count*catalogue+5000,labels=count*1800000+3000000,cpu=count*20+500)
        assert rec['occurrences']<=400000 and rec['labels']<=32000000 and rec['cpu']<=900
        schedules.append(rec)
    assert (rows,events,kernel,propagation,catalogue)==(624,1392,9492,696,24672)
    return dict(pass_all=True,source_rows=rows,source_events=events,kernel_action_entries=kernel,
                propagation_occurrences=propagation,catalogue_occurrences=catalogue,schedules=schedules,
                cpu_per_catalogue=20,aux=dict(transitions=19600000,incidences=14800000,rationals=164000000,nodes=148000000,bytes=1700000000))

def pinscheck():
    f=get('FREEZE.json')
    for p,v in f['sha256'].items():
        if sha(D/p)!=v: raise RuntimeError('frozen source changed: '+p)
    if sha(BOOT)!=f['bootstrap_sha256']: raise RuntimeError('bootstrap changed')

def supervise(mode):
    check(mode+'_before'); static(); pinscheck()
    if (D/'generated'/mode).exists() or (D/(mode.upper()+'.json')).exists(): raise RuntimeError('no reused stage storage')
    if mode=='controls' and (D/'generated/controls').exists(): raise RuntimeError('no control retry')
    for p in ('generated/tmp','generated/cache'): (D/p).mkdir(parents=True,exist_ok=True)
    log=D/'generated'/(mode+'.stdout'); err=D/'generated'/(mode+'.stderr')
    before=resource.getrusage(resource.RUSAGE_CHILDREN); wall=time.monotonic()
    with log.open('xb') as out,err.open('xb') as errors:
        child=subprocess.Popen([PY,'-I','-S','-B',str(BOOT),str(D/'worker.py'),mode],stdin=subprocess.DEVNULL,
                               stdout=out,stderr=errors,env=os.environ.copy(),start_new_session=True)
        handle=dict(pid=child.pid,mode=mode,spawn_utc=now().isoformat(),children_expected=0)
        if mode=='probe':
            # Readiness wait sleeps on owned pipes/files only; no busy polling, no external process action.
            deadline=time.monotonic()+10
            ready=False
            while time.monotonic()<deadline:
                if b'READY_INTERRUPT' in log.read_bytes(): ready=True; break
                if child.poll() is not None: break
                time.sleep(.05)
            handle['interrupt_ready']=ready
            if ready: child.send_signal(signal.SIGTERM)
        try: code=child.wait(timeout=40)
        except subprocess.TimeoutExpired:
            child.send_signal(signal.SIGTERM)
            try: code=child.wait(timeout=5)
            except subprocess.TimeoutExpired: child.kill(); code=child.wait()
            handle['timeout']=True
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
    handle.update(exit_code=code,collected=True,cpu=cpu,wall=time.monotonic()-wall,stdout_sha256=sha(log),stderr_sha256=sha(err))
    with (D/'RUNTIME.jsonl').open('a') as f: f.write(json.dumps(handle,sort_keys=True)+'\n')
    check(mode+'_after')
    if code!=(130 if mode=='probe' else 0) or cpu>20 or handle.get('timeout') or (mode=='probe' and not handle.get('interrupt_ready')):
        raise RuntimeError('required child/control/budget failure; stop dependent main')

def compare(prefix):
    a=D/'generated'/(prefix+'_a'); b=D/'generated'/(prefix+'_b'); result={}
    names=['physical.json','law.json','decision.json','report.json','parsed.json','consumer.json']
    for filename in names:
        x=(a/filename).read_bytes(); y=(b/filename).read_bytes()
        # Full bytes and parsed semantic objects, not merely hashes.
        result[filename]=dict(equal=x==y and json.loads(x)==json.loads(y),bytes=len(x),sha256=hashlib.sha256(x).hexdigest())
    write(prefix.upper()+'_COMPARE.json',dict(pass_all=all(x['equal'] for x in result.values()),streams=result,total_bytes=sum(x['bytes'] for x in result.values())))
    if not all(x['equal'] for x in result.values()): raise RuntimeError('full independent comparison failed')

def authorize():
    # Second arithmetic derivation uses literal long addition, not static()'s products.
    actual=24672+24672+24672+24672
    twice_remaining=24672+24672+24672+24672
    spares=sum([24672]*8)
    occurrences=actual+twice_remaining+spares+3200+800+1000
    labels=sum([1800000]*16)+3000000
    cpu=sum([20]*16)+400+50+50
    assert (occurrences,labels,cpu)==(399752,31800000,820)
    assert occurrences<=400000 and labels<=32000000 and cpu<=900
    assert get('CONTROLS.json')['pass_all'] and get('COLD_COMPARE.json')['pass_all']
    for stage in ('cold_a','cold_b'):
        r=get(stage.upper()+'.json'); assert r['consumer']['accepted'] and r['rows']==624
    for stage in ('mutant1','mutant2'):
        r=get(stage.upper()+'.json'); e=r['consumer']['errors']
        assert r['rows']==624 and r['consumer']['complete'] and not r['consumer']['accepted']
        assert all(e.get(k,0)>0 for k in ('PHYSICAL_WIRE','ACTUAL_SOURCE_INVERSE','ATOM_MASS_OR_SUPPORT','KERNEL_MASS_ROW'))
    runtime=[json.loads(s) for s in (D/'RUNTIME.jsonl').read_text().splitlines()]
    assert len(runtime)==6 and all(r['collected'] and r['cpu']<=20 and not r.get('timeout') for r in runtime)
    assert all(r['exit_code']==(130 if r['mode']=='probe' else 0) for r in runtime)
    write('FORECAST.json',dict(authorized=True,utc=now().isoformat(),spent_full_catalogues=4,twice_remaining_catalogues=4,
                               additional_spares=8,occurrences=occurrences,labels=labels,conservative_cpu=cpu,
                               observed_child_cpu=sum(r['cpu'] for r in runtime),no_observed_cost_rebate=True))

def delivery():
    runtime=[json.loads(s) for s in (D/'RUNTIME.jsonl').read_text().splitlines()]
    bulk=[]
    for p in sorted((D/'generated').rglob('*')):
        if p.is_file(): bulk.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
    write('GENERATED_MANIFEST.json',dict(files=bulk,total_bytes=sum(x['bytes'] for x in bulk)))
    measured=sum(x['cpu'] for x in runtime)
    actual_bound=6*24672+5000
    write('ACCOUNTING.json',dict(actual_full_catalogues=6,unused_additional_spares=8,occurrences_charged_bound=actual_bound,
          labels_charged_bound=6*1800000+3000000,conservative_cpu=500+measured,measured_child_cpu=measured,
          handles=len(runtime),collected=sum(x['collected'] for x in runtime),expected_descendants=0,
          original_authorizations=static()['schedules'],no_refund_or_rebate=True,
          controls_allowance=3200,preparation_allowance=800,delivery_allowance=1000,
          auxiliary_actual_bounds=dict(transitions=13600000,incidences=11800000,rationals=124000000,nodes=118000000,bytes=700000000)))
    assert get('MAIN_COMPARE.json')['pass_all'] and get('FORECAST.json')['authorized']
    assert len(runtime)==8 and all(r['collected'] for r in runtime)
    assert 500+measured<=900
    write('DELIVERY_SEAL.json',dict(utc=now().isoformat(),original_freeze=get('FREEZE.json')['original_commit'],
                                  main_compare_sha256=sha(D/'MAIN_COMPARE.json'),manifest_sha256=sha(D/'GENERATED_MANIFEST.json'),
                                  accounting_sha256=sha(D/'ACCOUNTING.json')))

def main():
    stage=sys.argv[1]; check(stage,delivery=stage=='delivery')
    if stage=='audit': write('STATIC_AUDIT.json',static())
    elif stage=='freeze':
        assert get('STATIC_AUDIT.json')['pass_all']
        original=subprocess.check_output(['git','rev-parse','HEAD'],cwd=D).decode().strip()
        blobs={f:subprocess.check_output(['git','rev-parse',original+':'+str((D/f).relative_to(D.parents[1]))],cwd=D).decode().strip() for f in FILES}
        raw=subprocess.check_output(['git','cat-file','commit',original],cwd=D)
        (D/'FREEZE_ORIGINAL.txt').write_bytes(raw)
        write('FREEZE.json',dict(original_commit=original,original_utc=now().isoformat(),start_utc=START.isoformat(),
                                sha256={f:sha(D/f) for f in FILES},git_blobs=blobs,raw_commit_sha256=hashlib.sha256(raw).hexdigest(),
                                bootstrap=str(BOOT),bootstrap_sha256=sha(BOOT)))
    else:
        pinscheck(); static()
        if stage in ('probe','controls','cold_a','cold_b','mutant1','mutant2','main_a','main_b'):
            if stage.startswith('main'):
                assert get('FORECAST.json')['authorized']
            supervise(stage)
        elif stage=='pilot_compare': compare('cold')
        elif stage=='forecast': authorize()
        elif stage=='main_compare': compare('main')
        elif stage=='delivery': delivery()
        else: raise ValueError(stage)
    check(stage+'_checkpoint',delivery=stage=='delivery')

if __name__=='__main__': main()
