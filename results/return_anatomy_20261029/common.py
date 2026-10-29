"""Step108: exact-path I/O, single numerical thread, and conservative clock."""
import os
for _k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_k]='1'
import sys
sys.dont_write_bytecode=True
import datetime as dt, hashlib, json, math, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent; GEN=OUT/'generated'
L2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); L3=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
START=dt.datetime.fromisoformat('2026-10-29T13:18:31+00:00')
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
OPEN=[24,24,24,5,9,5,20,20,20]
def save(name,x): (OUT/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(path,eye=False):
    p=Path(path); p=p if p.is_absolute() else ROOT/p
    assert not any(s in str(p) for s in ['/scratch/','/static_label_bias_20261029/','/differential_rejoin_20261029/'])
    if str(p).endswith('/data/derived/messages.json'): assert eye
    b=p.read_bytes()
    with (GEN/'reads.jsonl').open('a') as f: f.write(json.dumps(dict(path=str(p.resolve()),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))+'\n')
    return b
def obj(p): return json.loads(read(p))
def pin(p):
    b=read(p); return dict(path=str(Path(p).resolve()),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    first=json.loads((OUT/'CLOCK.jsonl').read_text().splitlines()[0])
    elapsed=max((dt.datetime.now(dt.timezone.utc)-START).total_seconds(),time.monotonic()-first['monotonic'])
    q=dict(stage=stage,utc=dt.datetime.now(dt.timezone.utc).isoformat(),charged_seconds=elapsed,remaining_seconds=10800-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True); assert elapsed<10800,'three-hour cap'; return elapsed
def dist(values,eye=None):
    a=sorted(x for x in values if x is not None); n=len(a)
    if not n:return dict(n=0,missing=len(values),median=None,central95=None)
    lo,hi=math.ceil(.025*n),math.ceil(.975*n)
    q=dict(n=n,missing=len(values)-n,median=(a[(n-1)//2]+a[n//2])/2,central95=[a[lo-1],a[hi-1]],ranks=[lo,hi])
    if eye is not None:
        le=sum(x<=eye for x in a);ge=sum(x>=eye for x in a)
        q['Eye']=dict(value=eye,le=le,ge=ge,lower_add_one=(1+le)/(1+n),two_sided=min(1,2*(1+min(le,ge))/(n+1)),inside=a[lo-1]<=eye<=a[hi-1],below_2p5=eye<a[lo-1],above_97p5=eye>a[hi-1])
    return q
def authenticated(folder,name):
    m=obj(folder/'GENERATED_MANIFEST.json'); rows=m.get('files',[]) if isinstance(m,dict) else m
    row=next((q for q in rows if q['path'].endswith('/'+name) or q['path']==name),None)
    if row is None:raise FileNotFoundError('No manifest entry: '+str(folder/name))
    b=read(folder/'generated'/name)
    assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],str(folder/name)
    return [json.loads(x) for x in b.splitlines()]
def verify_freeze():
    p=obj(OUT/'PROTOCOL.json')
    assert hashlib.sha256(read(OUT/'PROTOCOL.json')).hexdigest()==(OUT/'PROTOCOL.sha256').read_text().strip()
    for row in p['implementation']:
        b=read(row['path']); assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
    return p
