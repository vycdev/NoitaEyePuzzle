"""Wire conventions and resource meter; no encoder or scientific summary."""
import json, hashlib, itertools, time, os
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MAX_STATES=100000
states=0
def tick(n=1):
    global states
    states+=n
    if states>MAX_STATES: raise RuntimeError('STATE_CAP_UNKNOWN')
def words(a,n):
    for k in range(n+1):
        yield from itertools.product(range(a),repeat=k)
def dump(x): return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
def save(p,x):
    s=dump(x)
    if len(s.encode())>4000000: raise RuntimeError('OUTPUT_GUARD_UNKNOWN')
    Path(p).write_text(s)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seal(d):
    return {p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(Path(d).iterdir()) if p.is_file() and p.name!='SEAL.json'}
def utc():
    from datetime import datetime,timezone
    return datetime.now(timezone.utc).isoformat()
def frac(x): return str(x)
def interval(x,y): return [str(x),str(y)]
def perm(c,name): return (c+7)%83 if name=='rotate7' else c
def tail(a,n):
    r=F(a,a+1)**(n+1)
    return r,r*(n+2+a)
