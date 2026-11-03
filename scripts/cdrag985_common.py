"""Step 985: serial, local puzzle experiments; no Eye reader at setup/pilot."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/crib_drag_985_20261103'
G = R / 'generated'
for p in (R, G, *(G / x for x in ['tmp', 'cache', 'vocab', 'calls', 'controls'])):
    p.mkdir(parents=True, exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode = True
import collections, ctypes as C, datetime, hashlib, itertools, json, math, random, re, resource, subprocess, time
START = datetime.datetime.fromisoformat('2026-11-03T20:25:58+00:00')
OLD = ROOT / 'results/free_naming_crib_972_20261103'
OG = OLD / 'generated'
RULES = ['T1','H2','H3','B3','L1','B2']
ALPH = {27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
L = [98,102,117,101,136,123,118,119,113]
OPEN = [24,24,24,5,9,5,20,20,20]
def read(p): return json.loads(Path(p).read_text())
def canon(x): return json.dumps(x, sort_keys=True, separators=(',',':'), ensure_ascii=False, allow_nan=False)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def write(p,x):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def log(p,x):
    with Path(p).open('a') as f: f.write(canon(x)+'\n')
def machine():
    return sum(json.loads(s)['seconds'] for s in (R/'MACHINE.jsonl').read_text().splitlines()) if (R/'MACHINE.jsonl').exists() else 0
def charge(name,seconds,cpu=None):
    log(R/'MACHINE.jsonl',dict(name=name,seconds=seconds,cpu_seconds=cpu))
    assert machine() <= 12000, '200 machine minute limit'
def clock(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc)
    x=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),machine_seconds=machine(),**kw)
    log(R/'CLOCK.jsonl',x); print(canon(x),flush=True)
    assert x['awake_seconds'] < 14400, 'four hour awake limit'
    return x
def fold(stage):
    rows=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        t=p.read_text(); h=sha(p)
        with (ROOT/'notes/IDEAS.md').open('a') as f:
            f.write(f'\n\n<!-- step985 fold {p.name} sha256:{h} -->\n'+t.rstrip()+'\n')
        rows.append(dict(path=str(p.relative_to(ROOT)),sha256=h,bytes=p.stat().st_size)); p.unlink()
    write(R/f'FOLD_{stage}.json',rows)
    return rows
def ints(x): return (C.c_int*len(x))(*x)
def plant(name): return read(OG/f'inputs/{name}.json'), read(OG/f'answers/{name}.json')
def signature(h): return (tuple(h['word']),tuple(h['q']),tuple(tuple(x) for x in h['plaintext']))
