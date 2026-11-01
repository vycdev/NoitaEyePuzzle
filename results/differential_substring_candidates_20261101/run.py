"""Serial owned-child launcher, original source seal and binding budget gates."""
import sys, os, json, time, signal, resource, subprocess, selectors, ast
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
entry()
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=REPO/'results/prefix_acceptance_normalizer_20261101/boot754.py'
WORKER=ROOT/'worker.py'
BEGIN=datetime(2026,11,1,20,52,52,tzinfo=timezone.utc).timestamp()
SOURCE=('START.json','PROOF.md','PROTOCOL.md','BUDGET_PROOF.md','PREPARATION.md','REPRODUCE.md',
        'common.py','engine_a.py','engine_b.py','consumer_c.py','worker.py','run.py','budget_check.mjs')
STAGES={
 'probe':['probe'], 'oracle':['oracle',str(G/'oracle')], 'controls':['controls',str(G/'controls')],
 'cold_a':['full','A',str(G/'cold_a'),'none'],'cold_b':['full','B',str(G/'cold_b'),'none'],
 'mutant1':['full','A',str(G/'mutant1'),'M1'],'mutant2':['full','A',str(G/'mutant2'),'M2'],
 'pilot_compare':['compare',str(G/'cold_a'),str(G/'cold_b'),str(ROOT/'PILOT_COMPARE.json')],
 'main_a':['full','A',str(G/'main_a'),'none'],'main_b':['full','B',str(G/'main_b'),'none'],
 'main_compare':['compare',str(G/'main_a'),str(G/'main_b'),str(ROOT/'MAIN_COMPARE.json')],
}
def append(name,obj):
    with (ROOT/name).open('a') as f: f.write(blob(obj))
def cpu(who):
    r=resource.getrusage(who); return r.ru_utime+r.ru_stime
def collected():
    p=ROOT/'RUNTIME.jsonl'; return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
def checkpoint(stage,phase,**kw): append('CHECKPOINTS.jsonl',dict(stage=stage,phase=phase,utc=utc(),awake=time.time()-BEGIN,**kw))
def limits():
    signal.alarm(0)
    for k in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(k,0)
    resource.setrlimit(resource.RLIMIT_CPU,(19,20))
def pins_ok():
    record=load(ROOT/'FREEZE.json')
    return all(sha((REPO/p).read_bytes())==v['sha256'] for p,v in record['files'].items()) and sha(BOOT.read_bytes())==record['bootstrap']['sha256']

def stage(name):
    checkpoint(name,'before')
    assert time.time()-BEGIN<9000,'SCIENCE_CUTOFF'
    assert pins_ok(),'SOURCE_PIN_STOP'
    # Prior failure is sticky, not permission for scientific repair/relaunch.
    assert all(r['pass_gate'] for r in collected()),'PRIOR_REQUIRED_STAGE_STOP'
    args=STAGES[name]
    if name not in ('probe','pilot_compare','main_compare'): assert not (G/name).exists(),'STORAGE_NOT_ABSENT'
    if name.startswith('main'): assert load(ROOT/'MAIN_AUTHORIZATION.json')['pass_gate'],'MAIN_NOT_AUTHORIZED'
    if name in ('cold_a','cold_b','mutant1','mutant2'): assert load(G/'controls/receipt.json')['pass_gate']
    if name=='controls': assert load(G/'oracle/receipt.json')['pass_gate']
    pcpu=cpu(resource.RUSAGE_SELF); ccpu=cpu(resource.RUSAGE_CHILDREN)
    cmd=[PY,'-I','-S','-B',str(BOOT),str(WORKER)]+args
    proc=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=REPO,env=os.environ.copy(),preexec_fn=limits)
    prefix=b''; failure=None
    try:
        if name=='probe':
            sel=selectors.DefaultSelector(); sel.register(proc.stdout,selectors.EVENT_READ); until=time.monotonic()+60
            while b'PROBE_READY856' not in prefix:
                ready=sel.select(max(0,until-time.monotonic()))
                if not ready: raise RuntimeError('OWN_PROBE_START_TIMEOUT')
                data=os.read(proc.stdout.fileno(),4096)
                if not data: raise RuntimeError('OWN_PROBE_EOF')
                prefix+=data
            sel.close(); proc.terminate()
        stdout,stderr=proc.communicate(timeout=60)
    except BaseException as e:
        failure=repr(e); proc.kill(); stdout,stderr=proc.communicate(timeout=10)
    log=G/'logs'; log.mkdir(exist_ok=True)
    (log/(name+'.stdout')).write_bytes(prefix+stdout); (log/(name+'.stderr')).write_bytes(stderr)
    record=dict(stage=name,utc=utc(),pid=proc.pid,command=cmd,returncode=proc.returncode,collected=True,
                child_cpu=cpu(resource.RUSAGE_CHILDREN)-ccpu,supervisor_cpu=cpu(resource.RUSAGE_SELF)-pcpu,
                exception=failure,pass_gate=failure is None and proc.returncode==(130 if name=='probe' else 0))
    append('RUNTIME.jsonl',record); checkpoint(name,'after',pass_gate=record['pass_gate']); print(blob(record))
    assert record['pass_gate'],'STAGE_FAILED '+name+' '+stderr.decode(errors='replace')[-1500:]

def audit():
    checkpoint('static_audit','before')
    for name in SOURCE:
        if name.endswith('.py'): ast.parse((ROOT/name).read_text(),filename=name)
    rows=8*sum(3**n for n in range(4))+2*8*6
    P=8*40*3+48*27+48*30; W=8*102*3+8*11*(27+30)
    totals={k:16*CAT[k]+SMALL[k]+ORACLE[k]+DELIVERY[k]+3*COMPARE[k] for k in CAPS}
    cpu_bound=16*20+20+20+3*20+300+20+3
    passed=rows==416 and P==3696 and W==7464 and CAT['occ']==6*P+2*rows and all(totals[k]<=CAPS[k] for k in CAPS) and cpu_bound<=900 and time.time()-BEGIN<2700
    save(ROOT/'STATIC_AUDIT.json',dict(utc=utc(),rows=rows,offsets=P,weighted_events=W,totals=totals,caps=CAPS,cpu_bound=cpu_bound,no_physical_outcomes=True,pass_gate=passed))
    checkpoint('static_audit','after',pass_gate=passed); print(blob(load(ROOT/'STATIC_AUDIT.json'))); assert passed

def freeze():
    checkpoint('freeze','before')
    assert load(ROOT/'STATIC_AUDIT.json')['pass_gate'] and load(ROOT/'NODE_PREFLIGHT.json')['pass_gate']
    assert time.time()-BEGIN<2700
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    files={}
    for name in SOURCE:
        p=ROOT/name; rel=p.relative_to(REPO).as_posix()
        gitblob=subprocess.check_output(['git','rev-parse',head+':'+rel],cwd=REPO,text=True).strip()
        assert subprocess.check_output(['git','show',head+':'+rel],cwd=REPO)==p.read_bytes()
        files[rel]=dict(git_blob=gitblob,sha256=sha(p.read_bytes()),bytes=p.stat().st_size)
    rec=dict(utc=utc(),raw_git_commit=head,files=files,no_physical_outcomes=True,
             bootstrap=dict(path=BOOT.relative_to(REPO).as_posix(),sha256=sha(BOOT.read_bytes())))
    save(ROOT/'FREEZE.json',rec); checkpoint('freeze','after',raw_git_commit=head); print(blob(dict(utc=rec['utc'],raw_git_commit=head,files=len(files))))

def aggregate():
    total={k:0 for k in CAPS}; receipts={}
    for name in ('oracle','controls','cold_a','cold_b','mutant1','mutant2','main_a','main_b'):
        p=G/name/'receipt.json'
        if p.exists():
            r=load(p); receipts[name]=r
            for k,v in r['meter'].items(): total[k]+=v
    for name in ('PILOT_COMPARE.json','MAIN_COMPARE.json'):
        p=ROOT/name
        if p.exists():
            r=load(p); receipts[name]=r
            for k,v in r['meter'].items(): total[k]+=v
    return total,receipts

def forecast():
    checkpoint('forecast','before'); actual,receipts=aggregate(); rr=collected()
    required=('probe','oracle','controls','cold_a','cold_b','mutant1','mutant2','pilot_compare')
    good={r['stage']:r['pass_gate'] for r in rr}
    prerequisites=all(good.get(k,False) for k in required) and all(r['pass_gate'] for r in receipts.values()) and pins_ok()
    remaining={k:2*CAT[k]+COMPARE[k] for k in CAPS}
    projected={k:actual[k]+2*remaining[k]+8*CAT[k]+DELIVERY[k] for k in CAPS}
    cpu_used=sum(r['child_cpu']+r['supervisor_cpu'] for r in rr)
    cpu_bound=cpu_used+2*3*20+8*20+300+20+3
    awake_bound=time.time()-BEGIN+2*3*60+8*60+1800
    passed=prerequisites and all(projected[k]<=CAPS[k] for k in CAPS) and cpu_bound<=900 and awake_bound<=10800 and time.time()-BEGIN<9000
    rec=dict(utc=utc(),actual=actual,twice_remaining={k:2*v for k,v in remaining.items()},unused_reserve={k:8*v for k,v in CAT.items()},delivery=DELIVERY,projected=projected,caps=CAPS,cpu_forecast=cpu_bound,awake_forecast=awake_bound,prerequisites=prerequisites,pass_gate=passed)
    save(ROOT/'FORECAST.json',rec); checkpoint('forecast','after',pass_gate=passed); print(blob(rec)); assert passed,'FORECAST_STOP'

def authorize():
    node=load(ROOT/'NODE_FORECAST.json'); f=load(ROOT/'FORECAST.json')
    passed=node['pass_gate'] and f['pass_gate'] and node['forecast']==f['projected'] and pins_ok()
    save(ROOT/'MAIN_AUTHORIZATION.json',dict(utc=utc(),pass_gate=passed,node_sha256=sha((ROOT/'NODE_FORECAST.json').read_bytes()),forecast_sha256=sha((ROOT/'FORECAST.json').read_bytes())))
    checkpoint('main_authorization','after',pass_gate=passed); assert passed

def delivery():
    checkpoint('delivery','before'); actual,receipts=aggregate(); rr=collected()
    final={k:actual[k]+DELIVERY[k] for k in CAPS}
    used=sum(r['child_cpu']+r['supervisor_cpu'] for r in rr); charged_cpu=used+300+20+3
    # Charge ALL delivery allowances now, including subsequent editorial/Git checks.
    passed=len(rr)==11 and all(r['pass_gate'] and r['collected'] for r in rr) and all(r['pass_gate'] for r in receipts.values()) and all(final[k]<=CAPS[k] for k in CAPS) and charged_cpu<=900 and pins_ok() and time.time()-BEGIN<10800
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file(): manifest.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes())))
    save(ROOT/'GENERATED_MANIFEST.json',dict(utc=utc(),files=manifest,total_bytes=sum(r['bytes'] for r in manifest)))
    result=dict(utc=utc(),status='EXACT_SUPPLIED_INTERFACE_COMPLETE' if passed else 'INCOMPLETE',pass_gate=passed,
                original_freeze=load(ROOT/'FREEZE.json')['raw_git_commit'],original_freeze_utc=load(ROOT/'FREEZE.json')['utc'],
                actual=actual,charged_inclusive=final,caps=CAPS,child_cpu=sum(r['child_cpu'] for r in rr),supervisor_cpu=sum(r['supervisor_cpu'] for r in rr),conservative_cpu=charged_cpu,
                children=len(rr),collected=sum(r['collected'] for r in rr),source_pins_match=pins_ok(),awake=time.time()-BEGIN,
                receipts=receipts,generated_bytes=sum(r['bytes'] for r in manifest))
    save(ROOT/'RESULTS.json',result)
    seals={n:dict(bytes=(ROOT/n).stat().st_size,sha256=sha((ROOT/n).read_bytes())) for n in ('FREEZE.json','STATIC_AUDIT.json','NODE_PREFLIGHT.json','FORECAST.json','NODE_FORECAST.json','MAIN_AUTHORIZATION.json','PILOT_COMPARE.json','MAIN_COMPARE.json','RESULTS.json','GENERATED_MANIFEST.json')}
    save(ROOT/'DELIVERY_SEAL.json',dict(utc=utc(),files=seals,raw_freeze=result['original_freeze']))
    checkpoint('delivery','after',pass_gate=passed); print(blob(dict(status=result['status'],actual=actual,inclusive=final,cpu=charged_cpu,children=len(rr),generated_bytes=result['generated_bytes']))); assert passed,'DELIVERY_STOP'

if __name__=='__main__':
    task=sys.argv[1]
    if task in STAGES: stage(task)
    elif task=='audit': audit()
    elif task=='freeze': freeze()
    elif task=='forecast': forecast()
    elif task=='authorize': authorize()
    elif task=='delivery': delivery()
    elif task=='artifact':
        import runpy
        sys.argv=[str(REPO/'scripts/check_artifact_budget.py')]; runpy.run_path(sys.argv[0],run_name='__main__')
    else: raise ValueError(task)
