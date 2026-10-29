"""Step106 local I/O audit and charged clock. No research imports."""
import datetime as dt
import hashlib
import json
import math
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
GEN = OUT / 'generated'
LANE2 = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
START = dt.datetime.fromisoformat('2026-10-29T12:33:58+00:00')

def read(path):
    p = Path(path)
    if not p.is_absolute(): p = ROOT / p
    assert '/scratch/' not in str(p)
    assert '/static_label_bias_20261029/' not in str(p)
    assert '/differential_rejoin_20261029/' not in str(p)
    b = p.read_bytes()
    with (GEN / 'reads.jsonl').open('a') as f:
        f.write(json.dumps(dict(path=str(p.resolve()), bytes=len(b), sha256=hashlib.sha256(b).hexdigest()))+'\n')
    return b

def obj(path): return json.loads(read(path))
def save(name, x): (OUT/name).write_text(json.dumps(x, indent=2, allow_nan=False)+'\n')
def pin(path):
    b = read(path)
    return dict(path=str(Path(path).resolve()), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    first = json.loads((OUT/'CLOCK.jsonl').read_text().splitlines()[0])
    charged = max((dt.datetime.now(dt.timezone.utc)-START).total_seconds(), time.monotonic()-first['monotonic'])
    z = dict(stage=stage, utc=dt.datetime.now(dt.timezone.utc).isoformat(), charged_seconds=charged, remaining_seconds=10800-charged)
    with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(z)+'\n')
    print(json.dumps(z), flush=True)
    assert charged < 10800, 'three-hour hard cap'
    return charged

def dist(xs, eye=None):
    x=sorted(v for v in xs if v is not None); n=len(x)
    if not n: return dict(n=0, median=None, central95=None)
    lo, hi=math.ceil(.025*n),math.ceil(.975*n)
    med=(x[(n-1)//2]+x[n//2])/2
    z=dict(n=n, missing=len(xs)-n, median=med, central95=[x[lo-1],x[hi-1]], ranks=[lo,hi])
    if eye is not None:
        le=sum(v<=eye for v in x);ge=sum(v>=eye for v in x)
        z['Eye']=dict(value=eye, le=le, ge=ge, lower_add_one=(le+1)/(n+1), two_sided=min(1,2*(1+min(le,ge))/(n+1)), inside=x[lo-1]<=eye<=x[hi-1], below_2p5=eye<x[lo-1])
    return z
