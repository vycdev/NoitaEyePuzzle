"""Step229: serial, synthetic-only Marathon15 runtime."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
import datetime as dt, hashlib, importlib.util, json, math, statistics, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent; ROOT=OUT.parents[1]; GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T17:44:56+00:00'); CAP=12600
ARMS=['TB3','DP2','GX']; CELLS=[a+'-'+s for s in ['S0','S1'] for a in ARMS]; OPEN=[24,24,24,5,9,5,20,20,20]
LENGTHS=[98,102,117,101,136,123,118,119,113]
SCALAR_EYE=dict(flatness=155.4469328140214,b=110.9041095890411,bc=92.26900584795321,T_b=7116.508650519031,T_bc=6863.093117408906,EW_b=.08782557042401293)
MARGINAL_NAMES=['F_early','F_late','log_rate_slope','R_early_over_R_flat']
MARGINAL_EYE=[.06060606060606061,.5151515151515151,.010473108393564188,.4958886780518659]
THRESHOLDS=dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25)
def save(n,z): (OUT/n).write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
def read(n): return json.loads((OUT/n).read_text())
def rows(p): return [json.loads(s) for s in Path(p).open() if s.strip()]
def pin(p):
    p=Path(p).resolve(); s=str(p)
    assert '/scratch/' not in s and '/data/derived/messages.json' not in s and not p.name.startswith('EYE_'),s
    b=p.read_bytes();return dict(path=s,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc); used=(now-START).total_seconds()
    z=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=CAP-used,basis='UTC elapsed conservatively charged as awake on owner-described never-sleep Mac')
    with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True); assert used<CAP,'3.5h cap';return used
def load(name,path):
    sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def card():
    c=load('card199',ROOT/'scripts/marathon8b_card_20261029.py');c.OUT=OUT;c.GEN=GEN;return c
def env():
    e=os.environ.copy();e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'));return e
def node(mode,jobs,name,seconds=1200):
    src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
    assert not dst.exists(),dst
    with (GEN/(name+'.log')).open('x') as f:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),mode,str(src),str(dst),str(time.time()+seconds)],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=seconds)
    return rows(dst)
def balanced(base,n):
    a=[[],[]]
    while min(map(len,a))<n//2:
        k=0 if base%9<3 else 1
        if len(a[k])<n//2:a[k].append(base)
        base+=1
    return [t for pair in zip(*a) for t in pair]
def clean(x):
    if isinstance(x,float) and not math.isfinite(x):return '+inf' if x>0 else '-inf'
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    return x
def dist(xs,eye=None):
    a=sorted(x for x in xs if x is not None and not math.isnan(x));n=len(a)
    if not n:return dict(n=0,missing=len(xs),inside=False)
    lo=max(1,math.ceil(.025*n));hi=math.ceil(.975*n)
    z=dict(n=n,missing=len(xs)-n,infinite=sum(math.isinf(x) for x in a),median=statistics.median(a),central95=[a[lo-1],a[hi-1]],ranks=[lo,hi])
    if eye is not None:z.update(eye=eye,inside=a[lo-1]<=eye<=a[hi-1],lower_add_one_rank=(1+sum(x<=eye for x in a))/(n+1),upper_add_one_rank=(1+sum(x>=eye for x in a))/(n+1))
    return z
