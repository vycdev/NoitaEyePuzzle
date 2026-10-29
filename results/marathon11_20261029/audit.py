"""Exact-path input audit and clock; no research imports."""
import datetime as dt,hashlib,json,math,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent; GEN=OUT/'generated'
L2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2');L3=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
START=dt.datetime.fromisoformat('2026-10-29T12:50:57+00:00')
def read(path):
 p=Path(path);p=p if p.is_absolute() else ROOT/p
 assert not any(s in str(p) for s in ['/scratch/','/static_label_bias_20261029/','/differential_rejoin_20261029/','/data/derived/messages.json'])
 b=p.read_bytes()
 with (GEN/'reads.jsonl').open('a') as f:f.write(json.dumps(dict(path=str(p.resolve()),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))+'\n')
 return b

def obj(p):return json.loads(read(p))
def save(n,x): (OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def clock(stage):
 first=json.loads((OUT/'CLOCK.jsonl').read_text().splitlines()[0]); elapsed=max((dt.datetime.now(dt.timezone.utc)-START).total_seconds(),time.monotonic()-first['monotonic'])
 z=dict(stage=stage,utc=dt.datetime.now(dt.timezone.utc).isoformat(),charged_seconds=elapsed,remaining_seconds=12600-elapsed)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert elapsed<12600,'hard time cap';return elapsed

def dist(xs,eye=None):
 x=sorted(t for t in xs if t is not None);n=len(x)
 if not n:return dict(n=0,missing=len(xs),median=None,central95=None)
 lo,hi=math.ceil(.025*n),math.ceil(.975*n)
 z=dict(n=n,missing=len(xs)-n,median=(x[(n-1)//2]+x[n//2])/2,central95=[x[lo-1],x[hi-1]],ranks=[lo,hi])
 if eye is not None:z['Eye']=dict(value=eye,inside=x[lo-1]<=eye<=x[hi-1],lower_add_one=(1+sum(t<=eye for t in x))/(n+1))
 return z
if __name__=='__main__':
 import sys
 for p in sys.argv[1:]:print('\nFILE '+p+'\n'+read(p).decode())
