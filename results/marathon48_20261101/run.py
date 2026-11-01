"""Serial owned-child supervisor, prospective gate and compact delivery receipts."""
import sys, os, json, time, signal, resource, subprocess, selectors, ast
from pathlib import Path
from datetime import datetime, timezone
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import ROOT,REPO,entry,utc,save,blob,digest,STREAMS
entry()
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=REPO/'results/prefix_acceptance_normalizer_20261101/boot754.py'
WORKER=ROOT/'worker.py'
G=ROOT/'generated'
BEGIN=datetime(2026,11,1,20,2,57,tzinfo=timezone.utc).timestamp()
SCICUT=BEGIN+9000
SOURCE_NAMES=('common.py','engine_a.py','engine_b.py','consumer_c.py','worker.py','run.py','PROTOCOL.md','PROOFS.md','BUDGET_PROOF.md','PREPARATION.md','REPRODUCE.md')
STAGES={
 'probe':['probe'], 'controls':['controls',str(G/'controls')],
 'cold_a':['catalogue','A',str(G/'cold_a'),'none'],
 'cold_b':['catalogue','B',str(G/'cold_b'),'none'],
 'mutant1':['catalogue','A',str(G/'mutant1'),'M1'],
 'mutant2':['catalogue','A',str(G/'mutant2'),'M2'],
 'pilot_compare':['compare',str(G/'cold_a'),str(G/'cold_b'),str(ROOT/'PILOT_COMPARE.json')],
 'main_a':['catalogue','A',str(G/'main_a'),'none'],
 'main_b':['catalogue','B',str(G/'main_b'),'none'],
 'main_compare':['compare',str(G/'main_a'),str(G/'main_b'),str(ROOT/'MAIN_COMPARE.json')],
}

def append(name,o):
    with (ROOT/name).open('a') as f: f.write(blob(o))
def load(p): return json.loads(Path(p).read_text())
def limit():
    signal.alarm(0)
    for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
    resource.setrlimit(resource.RLIMIT_CPU,(8,9))
def cpu(which):
    x=resource.getrusage(which); return x.ru_utime+x.ru_stime

def stage(name):
    now=time.time()
    if now>=SCICUT: raise RuntimeError('SCIENCE_CUTOFF')
    output=G/name
    # No implicit retry/overwriting; a failed attempt retains all storage.
    if name in ('controls','cold_a','cold_b','mutant1','mutant2','main_a','main_b') and output.exists(): raise RuntimeError('OUTPUT_NOT_ABSENT')
    if name.startswith('main'):
        if not (ROOT/'FORECAST.json').exists() or not load(ROOT/'FORECAST.json')['pass_gate']: raise RuntimeError('MAIN_NOT_AUTHORIZED')
    before=utc(); append('CHECKPOINTS.jsonl',dict(stage=name,phase='before',utc=before,awake=time.time()-BEGIN))
    pcpu=cpu(resource.RUSAGE_SELF); ccpu=cpu(resource.RUSAGE_CHILDREN)
    cmd=[PY,'-I','-S','-B',str(BOOT),str(WORKER)]+STAGES[name]
    proc=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=REPO,env=os.environ.copy(),preexec_fn=limit)
    prefix=b''; failure=None; interrupted=False
    try:
        if name=='probe':
            sel=selectors.DefaultSelector(); sel.register(proc.stdout,selectors.EVENT_READ)
            until=time.monotonic()+60
            while b'PROBE_READY852' not in prefix:
                ready=sel.select(max(0,until-time.monotonic()))
                if not ready: raise subprocess.TimeoutExpired(cmd,60)
                data=os.read(proc.stdout.fileno(),4096)
                if not data: raise RuntimeError('PROBE_EARLY_EOF')
                prefix+=data
            sel.close(); proc.terminate(); interrupted=True
        stdout,stderr=proc.communicate(timeout=60)
    except BaseException as e:
        failure=repr(e); proc.kill(); stdout,stderr=proc.communicate(timeout=10)
    used_child=cpu(resource.RUSAGE_CHILDREN)-ccpu; used_parent=cpu(resource.RUSAGE_SELF)-pcpu
    log=G/'logs'; log.mkdir(parents=True,exist_ok=True)
    (log/(name+'.stdout')).write_bytes(prefix+stdout); (log/(name+'.stderr')).write_bytes(stderr)
    ok=failure is None and proc.returncode==(130 if name=='probe' else 0)
    r=dict(stage=name,before_utc=before,after_utc=utc(),awake=time.time()-BEGIN,child_cpu=used_child,supervisor_cpu=used_parent,returncode=proc.returncode,collected=True,interrupted=interrupted,exception=failure,pass_gate=ok,command=cmd)
    append('RUNTIME.jsonl',r); append('CHECKPOINTS.jsonl',dict(stage=name,phase='after',utc=utc(),awake=time.time()-BEGIN,pass_gate=ok))
    print(blob(r))
    if not ok: raise RuntimeError('STAGE_STOP '+name+' '+repr(failure)+' '+stderr.decode(errors='replace')[-1000:])

def audit():
    parsed=[]
    for name in SOURCE_NAMES:
        p=ROOT/name
        if p.suffix=='.py': ast.parse(p.read_text(),filename=str(p)); parsed.append(name)
    r=dict(utc=utc(),ast_files=parsed,physical_source_constructions=0,ideation_elapsed=time.time()-BEGIN,pass_gate=time.time()-BEGIN<2100)
    save(ROOT/'STATIC_AUDIT.json',r); print(blob(r))

def freeze():
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    files={}
    for name in SOURCE_NAMES:
        p=ROOT/name; rel=p.relative_to(REPO).as_posix()
        gitblob=subprocess.check_output(['git','rev-parse',head+':'+rel],cwd=REPO,text=True).strip()
        files[rel]=dict(git_blob=gitblob,sha256=digest(p.read_bytes()),bytes=p.stat().st_size)
    r=dict(utc=utc(),raw_git_commit=head,files=files,boot=dict(path=str(BOOT.relative_to(REPO)),sha256=digest(BOOT.read_bytes())),no_physical_outcomes=True)
    save(ROOT/'FREEZE.json',r); append('CHECKPOINTS.jsonl',dict(stage='freeze',phase='sealed',utc=utc(),awake=time.time()-BEGIN,raw_git_commit=head)); print(blob(dict(utc=r['utc'],raw_git_commit=head,source_files=len(files))))

def collected():
    p=ROOT/'RUNTIME.jsonl'; return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
def aggregate():
    total=dict(occ=0,labels=0,transitions=0,pairs=0,incidences=0,graphs=0,rows=0,nodes=0,bytes=0)
    rs=[]
    for name in ('controls','cold_a','cold_b','mutant1','mutant2','main_a','main_b'):
        p=G/name/'receipt.json'
        if p.exists():
            r=load(p); rs.append((name,r))
            for key,value in r['meter'].items(): total[key]+=value
    for name in ('PILOT_COMPARE.json','MAIN_COMPARE.json'):
        p=ROOT/name
        if p.exists():
            r=load(p)
            for key,value in r['meter'].items(): total[key]+=value
    return total,rs

def forecast():
    required=('probe','controls','cold_a','cold_b','mutant1','mutant2','pilot_compare')
    rr=collected(); good={r['stage']:r['pass_gate'] for r in rr}
    actual,_=aggregate(); child=sum(r['child_cpu'] for r in rr); parent=sum(r['supervisor_cpu'] for r in rr)
    # Twice TWO entire remaining catalogues, one comparison; eight undrawn
    # reserve equivalents PLUS the full delivery/preparation allowances.
    remaining=dict(occ=2*8416,labels=2*640000+200000,transitions=2*100000,pairs=2*6000,incidences=2*25000,graphs=0,rows=2*12000,nodes=2*250000+500000,bytes=2*20000000+40000000)
    reserve=dict(occ=8*8416,labels=8*640000,transitions=8*100000,pairs=8*6000,incidences=8*25000,graphs=0,rows=8*12000,nodes=8*250000,bytes=8*20000000)
    delivery=dict(occ=500,labels=1000000,transitions=100000,pairs=10000,incidences=100000,graphs=0,rows=20000,nodes=1000000,bytes=100000000)
    caps=dict(occ=150000,labels=12000000,transitions=2000000,pairs=200000,incidences=500000,graphs=0,rows=250000,nodes=6400000,bytes=640000000)
    projected={k:actual[k]+2*remaining[k]+reserve[k]+delivery[k] for k in caps}
    cpu_forecast=child+parent+2*3*9+8*9+300+15+3
    awake_forecast=time.time()-BEGIN+2*3*60+8*60+1800
    components={k:projected[k]<=caps[k] for k in caps}
    prerequisites=all(good.get(k,False) for k in required)
    for name in ('controls','cold_a','cold_b','mutant1','mutant2'):
        rc=load(G/name/'receipt.json')
        if name=='controls': prerequisites=prerequisites and all(r['pass_gate'] for r in rc['controls']) and rc['meter']['occ']<=2000
        else: prerequisites=prerequisites and all(r['gate']['pass_gate'] for r in rc['results']) and rc['meter']['labels']<=640000
    passed=prerequisites and all(components.values()) and cpu_forecast<=600 and awake_forecast<=10800 and time.time()<SCICUT
    r=dict(utc=utc(),actual=actual,twice_remaining=remaining,reserve_additional=reserve,delivery=delivery,forecast=projected,caps=caps,components=components,child_cpu=child,supervisor_cpu=parent,cpu_forecast=cpu_forecast,awake_forecast=awake_forecast,prerequisites=prerequisites,pass_gate=passed)
    save(ROOT/'FORECAST.json',r); append('CHECKPOINTS.jsonl',dict(stage='forecast',phase='after',utc=utc(),awake=time.time()-BEGIN,pass_gate=passed)); print(blob(r))
    if not passed: raise RuntimeError('BINDING_FORECAST_STOP')

def delivery():
    actual,rs=aggregate(); rr=collected(); freeze_record=load(ROOT/'FREEZE.json')
    pins={p:dict(sha256=digest((REPO/p).read_bytes()),matches=digest((REPO/p).read_bytes())==v['sha256']) for p,v in freeze_record['files'].items()}
    boot_match=digest(BOOT.read_bytes())==freeze_record['boot']['sha256']
    files=[]
    for p in sorted(G.rglob('*')):
        if p.is_file(): files.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=digest(p.read_bytes())))
    manifest=dict(utc=utc(),files=files,total_bytes=sum(p['bytes'] for p in files),count=len(files))
    save(ROOT/'GENERATED_MANIFEST.json',manifest)
    charged=dict(actual)
    admin=dict(occ=500,labels=1000000,transitions=100000,pairs=10000,incidences=100000,graphs=0,rows=20000,nodes=1000000,bytes=100000000)
    for k in charged: charged[k]+=admin[k]
    child=sum(r['child_cpu'] for r in rr); parent=sum(r['supervisor_cpu'] for r in rr)
    cpu_charge=child+parent+300+15+3
    caps=dict(occ=150000,labels=12000000,transitions=2000000,pairs=200000,incidences=500000,graphs=0,rows=250000,nodes=6400000,bytes=640000000)
    budget_ok=all(charged[k]<=caps[k] for k in caps)
    budget_ok=budget_ok and capsules_within(rs)
    stages_ok=len(rr)==10 and all(r['pass_gate'] and r['collected'] for r in rr)
    # 1probe+1controls+4pilot/mutants+1comparison+2main+1comparison =10.
    pass_all=stages_ok and budget_ok and all(v['matches'] for v in pins.values()) and boot_match and load(ROOT/'MAIN_COMPARE.json')['pass_gate'] and cpu_charge<600 and time.time()-BEGIN<10800
    capsules={name:r for name,r in rs}
    save(ROOT/'RESULTS.json',dict(catalogues=capsules,actual=actual,charged_delivery=charged,measured_child_cpu=child,measured_supervisor_cpu=parent,conservative_inclusive_cpu=cpu_charge,children=len(rr),collected=sum(r['collected'] for r in rr),original_freeze=freeze_record['raw_git_commit'],original_freeze_utc=freeze_record['utc'],pins=pins,boot_match=boot_match,awake=time.time()-BEGIN,utc=utc(),status='CONSTRUCTIVE_SCREEN_COMPLETE' if pass_all else 'INCOMPLETE',pass_gate=pass_all))
    compact={n:dict(sha256=digest((ROOT/n).read_bytes()),bytes=(ROOT/n).stat().st_size) for n in ('FREEZE.json','RESULTS.json','GENERATED_MANIFEST.json','FORECAST.json','PILOT_COMPARE.json','MAIN_COMPARE.json')}
    save(ROOT/'DELIVERY_SEAL.json',dict(utc=utc(),files=compact,original_freeze=freeze_record['raw_git_commit'],sha256=digest(blob(compact).encode())))
    print(blob(dict(status='CONSTRUCTIVE_SCREEN_COMPLETE' if pass_all else 'INCOMPLETE',actual=actual,charged=charged,cpu_charge=cpu_charge,children=len(rr),manifest_bytes=manifest['total_bytes'],delivery_sha256=digest((ROOT/'DELIVERY_SEAL.json').read_bytes()))))
    if not pass_all: raise RuntimeError('DELIVERY_GATE_FAILED')

def capsules_within(rs):
    for name,r in rs:
        if name=='controls':
            if r['meter']['occ']>2000 or not all(x['pass_gate'] for x in r['controls']): return False
        elif r['meter']['labels']>640000 or r['meter']['occ']>8416 or not all(x['gate']['pass_gate'] for x in r['results']): return False
    return True

if __name__=='__main__':
    task=sys.argv[1]
    if task in STAGES: stage(task)
    elif task=='audit': audit()
    elif task=='freeze': freeze()
    elif task=='forecast': forecast()
    elif task=='delivery': delivery()
    elif task=='artifact':
        import runpy
        sys.argv=[str(REPO/'scripts/check_artifact_budget.py')]
        runpy.run_path(sys.argv[0],run_name='__main__')
    else: raise ValueError(task)
