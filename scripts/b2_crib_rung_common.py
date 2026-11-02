"""Step919 paths, one-thread environment, clocks and conservative machine ledger."""
import os,sys,json,time,hashlib,datetime,random,math,collections,types,re,ctypes as C
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/b2_crib_rung_20261102';G=R/'generated'
START=datetime.datetime.fromisoformat('2026-11-02T16:12:23+00:00')
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[n]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
import numpy as np
LENS=[98,102,117,101,136,123,118,119,113];OFF=[sum(LENS[:i]) for i in range(9)]
LS=[6,8,12,16,24,32,48];OTHER=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
S=ROOT/'results/small_key_solver_20261102';D=ROOT/'results/small_key_gate2_20261102';B=ROOT/'results/small_key_gate_20261102'
BOOKS=json.loads((B/'BOOKS.json').read_text());SETS={int(a):v for a,v in BOOKS['sets'].items()}
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
def read(p):return json.loads(Path(p).read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(name,p):
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(Path(p).read_bytes(),str(p),'exec'),m.__dict__);return m
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<12600,'3.5h awake cap'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True)
def used():return sum(json.loads(x)['seconds'] for x in (R/'MACHINE.jsonl').read_text().splitlines()) if (R/'MACHINE.jsonl').exists() else 0.
def charge(stage,s,**kw):
 total=used()+s;assert total<=2700,'45min machine cap'
 with (R/'MACHINE.jsonl').open('a') as f:f.write(canon(dict(stage=stage,seconds=s,total_seconds=total,**kw))+'\n')
def alphabet(A):return 'abcdefghijklmnopqrstuvwxyz'+('äöå' if A==30 else '')+' '
def sequence(text,A):return np.asarray([alphabet(A).index(c) for c in text],np.int32)
def split(xs):return [list(xs[o:o+n]) for o,n in zip(OFF,LENS)]
def arr(x,typ=np.int32):return np.ascontiguousarray(x,dtype=typ)
def ptr(a):return a.ctypes.data if a is not None else None
ENC=load('encoder919',S/'independent898.py')
CHECK=load('physical919',S/'checker898.py')
def filler():
 # Execute unchanged904 filler with an injected task-owned common module.
 m=types.ModuleType('common904');m.__dict__.update(globals());m.L=LENS;m.O=OTHER/'results/small_key_gate_20261102/generated';sys.modules['common904']=m
 return load('filler919',D/'filler904.py')
