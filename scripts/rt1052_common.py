"""Task-owned IO for a synthetic Noita puzzle audit. No historical imports."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/redteam_p1_anneal_1052_20261105'
G = R/'generated'
for d in ['tmp','cache','books','inputs','outputs','answers','models']:
    (G/d).mkdir(parents=True, exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PYTHONDONTWRITEBYTECODE='1')
import json, hashlib, datetime, time, subprocess, random, re, math, itertools
START = datetime.datetime.fromisoformat('2026-11-05T04:57:55+00:00')
L = [98,102,117,101,136,123,118,119,113]
OPEN = [24,24,24,5,9,5,20,20,20]
ABC = {27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
L3 = ROOT.with_name('NoitaEyePuzzle-lane3')
P1 = L3/'results/hybrid_naming_1019_20261104/generated/batch_engine'
MODELS = L3/'results/language_naming_1013_20261104/generated/models'
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p): return dict(path=str(p),sha256=sha(p),bytes=Path(p).stat().st_size)
def clock(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc); seconds=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=seconds,**kw)
    with (R/'CLOCK1052.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    assert seconds < 210*60, '3.5 hour deadline'
    return row
def packet(p):
    t=iter(Path(p).read_text().split());n,a,b=map(int,[next(t),next(t),next(t)]);cap=float(next(t));limit,en,arm,seed,profile=[int(next(t))for _ in range(5)]
    dom=[[int(next(t))for _ in range(int(next(t)))]for _ in range(4)];q=[int(next(t))for _ in range(n)];ct=[];cr=[]
    for _ in range(b):
        length,known=int(next(t)),int(next(t));ct.append([int(next(t))for _ in range(length)]);cr.append([int(next(t))for _ in range(known)])
    assert not list(t)
    return dict(n=n,a=a,ct=ct,cr=cr,cap=cap,limit=limit,en=en,arm=arm,seed=seed,profile=profile,dom=dom,q=q)
def encode(p,arm=None):
    v=[p['n'],p['a'],len(p['ct']),p['cap'],p.get('limit',1),0,p.get('arm',2)if arm is None else arm,p['seed'],0]
    for d in p['dom']:v += [len(d),*d]
    v+=p['q']
    for c,r in zip(p['ct'],p['cr']):v += [len(c),len(r),*c,*r]
    return ' '.join(map(str,v))+'\n'
def base(ct,cr,a,seed,cap=300):
    return dict(n=83,a=a,ct=ct,cr=cr,dom=[list(range(a)),list(range(a)),[0],[0]],q=[-1]*83,seed=seed,cap=cap,limit=1,arm=2)
