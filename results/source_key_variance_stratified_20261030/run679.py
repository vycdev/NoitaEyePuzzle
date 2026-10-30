"""Owned step679 orchestration, authentication and frozen legal factorization."""
import os
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
          'NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[n]='1'
import datetime as dt
import difflib
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import time

D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D/'generated'
F=G/'factory'
OLD=ROOT/'results/source_key_variance_20261030'
ORIGIN=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
START=dt.datetime.fromisoformat('2026-10-30T11:26:41+00:00')
CAP=10800
RESERVE=1500
PY='/Users/vycdev/eyeloop/venv/bin/python'
ARMS=('K0','R_6_3')
FIELDS=['kind','d','deck','read','S','actions','guard','spare','output_class_F']

def save(p,x):
    p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')

def load(p):
    return json.loads(pathlib.Path(p).read_text())

def rows(p):
    with pathlib.Path(p).open() as f:
        for line in f:
            if line.strip():yield json.loads(line)

def digest(x):
    return hashlib.sha256(x).hexdigest()

def js_hash(x):
    return digest(json.dumps(x,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode())

def pin(p):
    p=pathlib.Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=digest(b))

def clock(stage,delivery=False):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    q=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,remaining_seconds=CAP-elapsed)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    left=CAP-elapsed-(0 if delivery else RESERVE)
    if left<=0:raise TimeoutError(stage)
    return left

def trial(base,residue):
    return base+(residue-base)%9

def design(stage):
    ns={'controls':679000000,'pilot':679100000,'main':679200000}[stage]
    nk=679300000 if stage=='main' else ns+20000
    specs={}
    for l,indices in [('en',[0,1,2,0]),('fi',[3,4,5,6])]:
        off=0 if l=='en' else 1000
        indices=indices if stage=='main' else indices[:2]
        n=32 if stage=='main' else 4 if stage=='pilot' else 2
        specs[l]=dict(A=27 if l=='en' else 30,
            alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ ' if l=='en' else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ ',
            sources=[dict(language=l,row=i,book_index=b,seed=trial(ns+off+i*100,b),
                          label=f'{stage}:{l}:source:{i}') for i,b in enumerate(indices)],
            keys=[dict(language=l,column=j,A=27 if l=='en' else 30,seed=nk+off+j,
                       label=f'{stage}:{l}:key:{j}') for j in range(n)])
    return dict(stage=stage,source_namespace=ns,key_namespace=nk,specs=specs,
                arm_order=list(ARMS),scientific_fields=FIELDS)

def prepare():
    clock('stage1_authentication_before')
    assert not F.exists()
    F.mkdir(parents=True)
    oldauth=load(OLD/'AUTHENTICATION.json')
    assert (OLD/'AUTHENTICATION.json').read_bytes()==subprocess.check_output(
        ['git','show','6d8bccd0757fb919891135a4d77fe593c90edc3d:results/source_key_variance_20261030/AUTHENTICATION.json'],cwd=ROOT)
    auth=[]
    for r in oldauth['implementation']:
        b=(ORIGIN/r['source']).read_bytes()
        assert len(b)==r['bytes'] and digest(b)==r['sha256']
        assert b==subprocess.check_output(['git','show',f"{oldauth['commit644']}:{r['source']}"],cwd=ROOT)
        p=F/pathlib.Path(r['owned']).relative_to('generated/factory')
        p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        auth.append({**r,'owned':str(p.relative_to(D))})
    books=[]
    for r in oldauth['books']:
        b=(ORIGIN/r['source']).read_bytes()
        assert len(b)==r['bytes'] and digest(b)==r['sha256']
        p=F/pathlib.Path(r['owned']).relative_to('generated/factory')
        p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        books.append({**r,'owned':str(p.relative_to(D))})
    changes=[]
    for rel,before,after in [
        ('worker621.cjs','[644000000,...tags]','[Number(process.env.KEY_NAMESPACE||679300000),...tags]'),
        ('reused611/vendor/results/marathon31_delayed_commit_20261030/source.cjs',
         'module.exports={packet,forks};','module.exports={packet,forks,editedSource};')]:
        p=F/rel;old=p.read_text();assert old.count(before)==1
        new=old.replace(before,after);p.write_text(new)
        changes.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),
                       fromfile='644/'+rel,tofile='679/'+rel))
    (D/'FACTORY_ADAPTER.patch').write_text(''.join(changes))
    shutil.copyfile(D/'factory679.cjs',F/'factory679.cjs')
    plan=dict(step=679,start_utc=START.isoformat(),cap_seconds=CAP,reserve_seconds=RESERVE,
        synthetic_only=True,worker_processes=1,numerical_threads=1,
        designs={s:design(s) for s in ('controls','pilot','main')},
        law='Unchanged632/644 TB3/A+BE3; TC109 m16 level3 c.015673386; RA12; K0/R_6_3',
        admissibility='Only original opening-tree/source cap100000, TC10000/action and RA12 100000/action; preserve attempts/failures; no outcome rejection',
        legality='Separate EN27/FI30 strata; no common key or matched key-column identity across languages',
        main_book_quotas=dict(en={'1400':2,'1342':1,'5186':1},fi={'11940':1,'13691':1,'13920':1,'36190':1,'7000':0,'45046':0}),
        reuse='One actual source unchanged across32 legal keys; one actual arm key unchanged across4 sources; identical paired core/deck',
        scientific_key_fields=FIELDS,scientific_source_fields=['pt','alphabet'],
        J5=dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25),
        closure_node_cap=20000000,closure_rule='Exact below69 or certified AT_LEAST69; UNKNOWN fails; triangles require zero conflicts',
        C5='J5 AND zero doubles AND45<=S2<=95 AND144*early_hits<=6*early_positive_opportunities AND144*next_hits>=8*next_positive_opportunities; offsets report-only',
        E8='sum(lag_counts[0:8])/sum(lag_counts[0:32]); None when denominator0, exactly644',
        decomposition='Cell-average squared total=source+key+interaction; exact rational identity on original complete rectangles; total0 fractions undefined',
        missingness='Arm matrices and paired intersection; deterministic complete-column(all4sources) and complete-row(all32keys) rectangles; empty => no decomposition; never impute',
        bootstrap=dict(draws=2000,seed_en=679040001,seed_fi=679040002,
            method='Python random.Random; independently resample4row and32column indices per language; same indices both arms/all9bodies; empirical finite source mixture, not book quotas or unseen books',
            interval='nearest-rank2.5/97.5percentiles; undefined excluded with counts; no significance/winner'),
        sensitivity='Leave each source row/key column once on complete metrics/rectangles',
        slow_cells={l:[dict(row=i,column=4*i+j) for i in range(4) for j in range(4)] for l in ('en','fi')},
        replay_cells={l:[dict(row=i,column=8*i) for i in range(4)] for l in ('en','fi')},
        control_failures='One preserved documented fix-and-rerun per distinct harness bug; repeated unresolved fault stops',
        runtime='After controls and excluded2x4x2per-language pilot,2*remaining_forecast+1500reserve<=remainingcap; target90min full study',
        limitations=['632 selected R_6_3;644 followup ancestry','Shared generators and canonical discovery',
                    'Only8source draws; singleton books and4rows/language do not identify stable source-population components',
                    'Binary one-observation/cell interaction is not an identified Bernoulli residual or causal random effect'],
        scope='No R/J/M,mask,depth,Eye input,source tuning,family preference,weights,key bits or recovery credit')
    save(D/'PROTOCOL.json',plan)
    save(D/'AUTHENTICATION.json',dict(status='PASS',implementation=auth,books=books,
         inherited669=pin(OLD/'AUTHENTICATION.json'),commit669='6d8bccd0757fb919891135a4d77fe593c90edc3d',
         commit632=oldauth['commit632'],commit644=oldauth['commit644'],shared_factories_and_discovery=True))
    save(D/'FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),main_draws=0,
        files=[pin(p) for p in sorted(D.iterdir()) if p.suffix in ('.py','.cjs') or p.name=='PROTOCOL.json']))
    clock('stage1_legal_factorization_freeze_checkpoint')

def checkfreeze():
    for r in load(D/'FREEZE.json')['files']:assert pin(ROOT/r['path'])==r,r['path']

def env(folder,ns,nk):
    e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE=str(ns),KEY_NAMESPACE=str(nk),
        NOITA_DATA_ROOT=str(F/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
    for n in ('tmp','cache'):(G/n).mkdir(exist_ok=True)
    return e

def generate(stage,outname=None,selected=None):
    checkfreeze();clock(stage+'_generation_before')
    q=design(stage)
    if selected is not None:q['selected_cells']=selected
    folder=F/(outname or stage);folder.mkdir(exist_ok=False)
    save(folder/'PLAN.json',q)
    t=time.monotonic()
    assert os.getpriority(os.PRIO_PROCESS,0)>=10
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(F/'factory679.cjs'),str(folder)],
        check=True,cwd=ROOT,env=env(folder,q['source_namespace'],q['key_namespace']),timeout=clock(stage+'_node_before'))
    elapsed=time.monotonic()-t
    clock(stage+'_generation_checkpoint')
    return folder,elapsed

if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:generate(sys.argv[1])
