"""Owned step1065 bookkeeping. All numerical libraries use one thread."""
import os
for _k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[_k]='1'
import sys
sys.dont_write_bytecode=True
import pathlib,json,hashlib,datetime as dt,time,subprocess,itertools,collections,random,re
ROOT=pathlib.Path(__file__).resolve().parents[1]
R=ROOT/'results/redteam_invariant_1065_20261105';G=R/'generated'
START=dt.datetime.fromisoformat('2026-11-05T10:40:05+00:00')
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
L=[98,102,117,101,136,123,118,119,113]
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
def write(p,x):
    p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def read(p):return json.loads(pathlib.Path(p).read_text())
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def pin(p):
    p=pathlib.Path(p);p=p if p.is_absolute() else ROOT/p
    return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),charged_seconds=elapsed,**kw)
    with (R/'CLOCK1065.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
    assert elapsed<200*60,'200 machine minute cap'
    return elapsed
