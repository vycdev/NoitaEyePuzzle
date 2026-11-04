"""Marathon 73 puzzle research: owned IO, serial workers, conservative clock."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/marathon73_1007_20261104'
G = R / 'generated'
for p in [R, G, *[G/n for n in ['tmp','cache','books','inputs','answers','outputs']]]:
    p.mkdir(parents=True, exist_ok=True)
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[n] = '1'
for n in ['TMPDIR','TMP','TEMP']:
    os.environ[n] = str(G/'tmp')
os.environ.update(XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode = True
import collections, datetime, hashlib, json, math, random, re, time, subprocess, itertools, functools, ctypes as C
START = datetime.datetime.fromisoformat('2026-11-04T08:04:51+00:00')
ALPH = {'A27':'abcdefghijklmnopqrstuvwxyz ', 'A30':'abcdefghijklmnopqrstuvwxyzäöå '}
L = [98,102,117,101,136,123,118,119,113]
OFF = [sum(L[:i]) for i in range(9)]
OPEN = [24,24,24,5,9,5,20,20,20]
TREE = [(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
TOPO = ([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
GROUPS = [([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
PACKET_SHA = '92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
FLAT_MAX = 159644/1027
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def append(p,x):
    with Path(p).open('a') as f: f.write(canon(x)+'\n')
def flatten(x): return sum(x,[])
def split(x): return [list(x[o:o+n]) for o,n in zip(OFF,L)]
def pattern(x):
    d={}; return [d.setdefault(a,len(d)) for a in x]
def validate_framing(x):
    assert list(map(len,x)) == L
    for i,j,n in TREE: assert x[i][:n]==x[j][:n] and x[i][n]!=x[j][n], (i,j,n)
def elapsed(): return (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def clock(stage,**kw):
    # All elapsed time, including planning, is charged as one machine worker.
    # Numerical work is serial; there are no background task helpers.
    e=elapsed(); assert e<14400 and e<18000
    row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=e,conservative_machine_seconds=e,workers=1,**kw)
    append(R/'CLOCK1007.jsonl',row); print(canon(row),flush=True); return row
def stage(name,fn):
    clock(name+'_before')
    try: return fn()
    finally: clock(name+'_checkpoint')
