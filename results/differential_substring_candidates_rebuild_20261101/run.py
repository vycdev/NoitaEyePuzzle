"""Owned serial process handles, sticky gates, inclusive bounds and immutable seals."""
import sys,os,signal,resource,subprocess,time,selectors,ast
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
entry()
S=load(ROOT/'schedule.json'); BEGIN=datetime.fromisoformat(S['start_utc']).timestamp()
PY='/Users/vycdev/eyeloop/venv/bin/python'; BOOT=REPO/'results/prefix_acceptance_normalizer_20261101/boot754.py'
SOURCES=['common.py','engine_a.py','engine_b.py','consumer_c.py','worker.py','run.py','budget_check.mjs','schedule.json','PROOF.md','PROTOCOL.md','BUDGET_PROOF.md','PREPARATION.md','REPRODUCE.md']
COMMANDS={
 'probe':['probe'], 'oracle':['oracle',str(G/'oracle')], 'controls':['controls',str(G/'controls')],
 'cold_a':['full',str(G/'cold_a'),'A','DIFF'], 'cold_b':['full',str(G/'cold_b'),'B','DIFF'],
 'mutant1':['full',str(G/'mutant1'),'A','PLUS'], 'mutant2':['full',str(G/'mutant2'),'A','STATE_B'],
 'pilot_compare':['compare',str(G/'pilot_compare'),str(G/'cold_a'),str(G/'cold_b')],
 'main_a':['full',str(G/'main_a'),'A','DIFF'], 'main_b':['full',str(G/'main_b'),'B','DIFF'],
 'main_compare':['compare',str(G/'main_compare'),str(G/'main_a'),str(G/'main_b')]}
ORDER=list(COMMANDS)
def append(file,x):
    with (ROOT/file).open('a') as f: f.write(blob(x))
def checkpoint(stage,phase,**extra): append('CHECKPOINTS.jsonl',dict(stage=stage,phase=phase,utc=utc(),awake_seconds=time.time()-BEGIN,**extra))
def runtime():
    return [json.loads(line) for line in (ROOT/'RUNTIME.jsonl').read_text().splitlines()] if (ROOT/'RUNTIME.jsonl').exists() else []
def cpu(who):
    r=resource.getrusage(who); return r.ru_utime+r.ru_stime
def pins():
    frozen=load(ROOT/'FREEZE.json')
    return all(sha((ROOT/name).read_bytes())==rec['sha256'] for name,rec in frozen['files'].items()) and sha(BOOT.read_bytes())==frozen['bootstrap_sha256']
def allowance(name):
    kind='CAT' if name in ('cold_a','cold_b','mutant1','mutant2','main_a','main_b') else 'COMPARE' if name.endswith('compare') else name.upper()
    return S['components'].get(kind,{k:0 for k in S['caps']})
def limits():
    signal.alarm(0)
    for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
    resource.setrlimit(resource.RLIMIT_CPU,(19,20))
def stage(name):
    checkpoint(name,'before'); assert time.time()-BEGIN<S['science_cutoff'],'TIME_STOP'
    assert pins(),'SOURCE_PIN_STOP'
    history=runtime(); assert all(r['pass_gate'] for r in history),'STICKY_REQUIRED_FAILURE'
    assert [r['stage'] for r in history]==ORDER[:ORDER.index(name)],'ORDER_OR_REPEAT_STOP'
    if name.startswith('main'): assert load(ROOT/'MAIN_AUTHORIZATION.json')['pass_gate'],'MAIN_UNAUTHORIZED'
    if name!='probe': assert not (G/name).exists(),'ABSENT_STORAGE_REQUIRED'
    cmd=[PY,'-I','-S','-B',str(BOOT),str(ROOT/'worker.py')]+COMMANDS[name]
    before=cpu(resource.RUSAGE_CHILDREN); own=cpu(resource.RUSAGE_SELF)
    child=None; out=b''; err=b''; prefix=b''; exception=None; collected=False
    try:
        child=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=REPO,env=os.environ.copy(),preexec_fn=limits)
        if name=='probe':
            selector=selectors.DefaultSelector(); selector.register(child.stdout,selectors.EVENT_READ)
            end=time.monotonic()+60
            while b'PROBE_READY859' not in prefix:
                ready=selector.select(max(0,end-time.monotonic()))
                if not ready: raise RuntimeError('OWN_PROBE_READY_TIMEOUT')
                data=os.read(child.stdout.fileno(),4096)
                if not data: raise RuntimeError('OWN_PROBE_READY_EOF')
                prefix+=data
            selector.close(); child.terminate()
        out,err=child.communicate(timeout=60); collected=True
    except BaseException as exc:
        exception=repr(exc)
        if child is not None:
            if child.poll() is None: child.kill()
            out,err=child.communicate(timeout=10); collected=True
    finally:
        logs=G/'logs'; logs.mkdir(exist_ok=True)
        (logs/(name+'.stdout')).write_bytes(prefix+out); (logs/(name+'.stderr')).write_bytes(err)
        code=None if child is None else child.returncode
        passed=exception is None and collected and code==(130 if name=='probe' else 0)
        receipt=G/name/'receipt.json'
        if name!='probe' and not receipt.exists():
            receipt.parent.mkdir(exist_ok=True); save(receipt,dict(pass_gate=False,error='WORKER_METER_LOST_FULL_ALLOWANCE',charged=allowance(name)))
        rec=dict(stage=name,utc=utc(),command=cmd,pid=None if child is None else child.pid,returncode=code,collected=collected,exception=exception,child_cpu=cpu(resource.RUSAGE_CHILDREN)-before,supervisor_cpu=cpu(resource.RUSAGE_SELF)-own,pass_gate=passed)
        append('RUNTIME.jsonl',rec); checkpoint(name,'after',pass_gate=passed)
    print(blob(rec)); assert passed,err.decode(errors='replace')[-4000:]

def audit():
    checkpoint('static','before')
    for name in SOURCES:
        if name.endswith('.py'): ast.parse((ROOT/name).read_text(),name)
    totals={k:16*S['components']['CAT'][k]+sum(S['components'][n][k] for n in ('CONTROLS','ORACLE','DELIVERY'))+3*S['components']['COMPARE'][k]+(23 if k=='cpu' else 0) for k in S['caps']}
    passed=all(v<=S['caps'][k] for k,v in totals.items()) and time.time()-BEGIN<2700
    save(ROOT/'STATIC_AUDIT.json',dict(utc=utc(),no_scientific_outcomes=True,totals=totals,pass_gate=passed)); checkpoint('static','after',pass_gate=passed); assert passed

def freeze():
    checkpoint('freeze','before'); assert not (ROOT/'FREEZE.json').exists()
    assert load(ROOT/'STATIC_AUDIT.json')['pass_gate'] and load(ROOT/'NODE_PREFLIGHT.json')['pass_gate']
    assert time.time()-BEGIN<2700
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(); files={}
    for name in SOURCES:
        p=ROOT/name; rel=p.relative_to(REPO).as_posix()
        data=subprocess.check_output(['git','show',head+':'+rel]); assert data==p.read_bytes()
        obj=subprocess.check_output(['git','rev-parse',head+':'+rel],text=True).strip()
        files[name]=dict(bytes=len(data),sha256=sha(data),git_blob=obj)
    old=load(REPO/'results/differential_substring_candidates_20261101/FREEZE.json')
    assert old['raw_git_commit']=='4d005dbbd1309aed94faf9972d068b9fe7181329'
    raw=subprocess.check_output(['git','cat-file','commit',head]); (ROOT/'ORIGINAL_COMMIT.txt').write_bytes(raw)
    oldraw=subprocess.check_output(['git','cat-file','commit',old['raw_git_commit']]); (ROOT/'HISTORICAL_856_COMMIT.txt').write_bytes(oldraw)
    save(ROOT/'FREEZE.json',dict(utc=utc(),raw_git_commit=head,files=files,bootstrap_sha256=sha(BOOT.read_bytes()),historical_856_freeze=old['raw_git_commit'],historical_files=old['files'],no_scientific_outcomes=True))
    checkpoint('freeze','after',raw_git_commit=head); print(head)

def actual():
    total={k:0 for k in S['caps']}; receipts={}
    for r in runtime():
        if r['stage']=='probe': continue
        receipt=load(G/r['stage']/'receipt.json'); receipts[r['stage']]=receipt
        for k,v in receipt['charged'].items(): total[k]+=v
    return total,receipts

def forecast():
    checkpoint('forecast','before'); spent,receipts=actual()
    expected=ORDER[:ORDER.index('main_a')]; history=runtime()
    prerequisites=[r['stage'] for r in history]==expected and all(r['pass_gate'] for r in history) and all(r['pass_gate'] for r in receipts.values()) and pins()
    for name in ('mutant1','mutant2'):
        study=load(G/name/'study.json'); c=study['C']; prerequisites=prerequisites and study['named_mutant']['pass_gate'] and study['named_mutant']['rows_visited']==416
        prerequisites=prerequisites and c['rows_visited']==416 and c['errors'].get('physical_source_law',0)>0 and c['errors'].get('source_inverse',0)>0
    cat=S['components']['CAT']; comparison=S['components']['COMPARE']; delivery=S['components']['DELIVERY']
    projected={k:spent[k]+2*(2*cat[k]+comparison[k])+8*cat[k]+delivery[k]+(23 if k=='cpu' else 0) for k in S['caps']}
    awake=time.time()-BEGIN+2*3*60+8*60+1800
    passed=prerequisites and all(v<=S['caps'][k] for k,v in projected.items()) and awake<10800
    save(ROOT/'FORECAST.json',dict(utc=utc(),actual=spent,projected=projected,prerequisites=prerequisites,awake_forecast=awake,pass_gate=passed)); checkpoint('forecast','after',pass_gate=passed); assert passed

def authorize():
    checkpoint('authorize','before')
    f=load(ROOT/'FORECAST.json'); node=load(ROOT/'NODE_FORECAST.json')
    passed=f['pass_gate'] and node['pass_gate'] and f['projected']==node['forecast'] and pins()
    save(ROOT/'MAIN_AUTHORIZATION.json',dict(utc=utc(),pass_gate=passed,forecast_sha256=sha((ROOT/'FORECAST.json').read_bytes()),independent_sha256=sha((ROOT/'NODE_FORECAST.json').read_bytes())))
    checkpoint('authorize','after',pass_gate=passed); assert passed

def delivery():
    checkpoint('delivery','before'); spent,receipts=actual(); history=runtime()
    total={k:spent[k]+S['components']['DELIVERY'][k]+(23 if k=='cpu' else 0) for k in S['caps']}
    passed=[r['stage'] for r in history]==ORDER and all(r['pass_gate'] and r['collected'] for r in history) and all(r['pass_gate'] for r in receipts.values()) and pins() and all(v<=S['caps'][k] for k,v in total.items()) and time.time()-BEGIN<10800
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file(): manifest.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes())))
    save(ROOT/'GENERATED_MANIFEST.json',dict(utc=utc(),files=manifest,total_bytes=sum(v['bytes'] for v in manifest)))
    compact={name:{k:v for k,v in r.items() if k!='observed'} for name,r in receipts.items()}
    for name in ('cold_a','cold_b','mutant1','mutant2','main_a','main_b'):
        p=G/name/'study.json'
        if p.exists(): compact[name]['study']=load(p)
    controls=G/'controls/progress.json'
    if controls.exists(): compact['controls']['controls']=load(controls)
    for name in ('PILOT','MAIN'):
        p=G/(name.lower()+'_compare')/'comparison.json'
        if p.exists(): compact[name+'_COMPARE']=load(p)
    save(ROOT/'RESULTS.json',dict(utc=utc(),status='EXACT_SUPPLIED_INTERFACE_COMPLETE' if passed else 'FAILED_REQUIRED_STAGE_STOP',pass_gate=passed,freeze=load(ROOT/'FREEZE.json')['raw_git_commit'],source_pins_match=pins(),charged_inclusive=total,caps=S['caps'],child_cpu=sum(r['child_cpu'] for r in history),supervisor_cpu=sum(r['supervisor_cpu'] for r in history),conservative_cpu=total['cpu'],children=len(history),collected=sum(r['collected'] for r in history),awake_seconds=time.time()-BEGIN,receipts=compact,unrun=[n for n in ORDER if n not in [r['stage'] for r in history]]))
    checkpoint('delivery','after',pass_gate=passed); print(blob(dict(pass_gate=passed,inclusive=total,children=len(history))))

if __name__=='__main__':
    task=sys.argv[1]
    if task in COMMANDS: stage(task)
    elif task=='audit': audit()
    elif task=='freeze': freeze()
    elif task=='forecast': forecast()
    elif task=='authorize': authorize()
    elif task=='delivery': delivery()
    elif task=='artifact':
        import runpy
        sys.argv=[str(REPO/'scripts/check_artifact_budget.py')]; runpy.run_path(sys.argv[0],run_name='__main__')
    else: raise ValueError(task)
