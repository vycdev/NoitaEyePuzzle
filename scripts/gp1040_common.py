"""Serial, synthetic Noita opening-growth experiment, task 1040."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/grow_prior_1040_20261105'
G = R/'generated'
L1 = ROOT.with_name('NoitaEyePuzzle')
OLD = L1/'results/grow2_1029_20261104'
P25 = L1/'results/marathon76_1025_20261104'
H13 = ROOT/'results/language_naming_1013_20261104'
for d in ['', 'tmp', 'cache', 'books', 'models', 'inputs', 'answers', 'outputs']:
    (G/d).mkdir(parents=True, exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PYTHONDONTWRITEBYTECODE='1')
import json, hashlib, datetime as dt, time, subprocess, random, re, math, collections, itertools, ast, ctypes as C
START = dt.datetime.fromisoformat('2026-11-05T00:32:09+00:00')
ABC = {27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
L = [98,102,117,101,136,123,118,119,113]
SHAPE = [24,24,24,5,9,5,20,20,20]
def read(p): return json.loads(Path(p).read_text())
def write(p,z):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(z,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p)
    return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) if p.exists() else dict(path=str(p),missing=True)
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc); elapsed=(now-START).total_seconds();seconds=elapsed+60
    row=dict(stage=stage,utc=now.isoformat(),awake_minutes=elapsed/60,charged_minutes=seconds/60,conservative_overlap_surcharge_seconds=60,**kw)
    with (R/'CLOCK1040.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    assert seconds < 200*60, '200-minute conservative total budget'
    return row
def definitions(path,names,context):
    tree=ast.parse(Path(path).read_text());nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),context)
ctx=dict(ROOT=ROOT,GEN=G,OUT=R,read=read,write=write,pin=pin,sha=sha,os=os,subprocess=subprocess,random=random,itertools=itertools,collections=collections,C=C,LENGTHS=L,SHAPE=SHAPE)
definitions(ROOT/'scripts/rt1023_common.py',['readers','action','physical','grade'],ctx)
definitions(ROOT/'scripts/rt1023_sources.py',['target_lcp','lcp'],ctx)
physical=ctx['physical']; action=ctx['action']; readers=ctx['readers']; lcp=ctx['lcp']; target_lcp=ctx['target_lcp']
def events(ct,depth=32):
    out=[]
    for p in range(depth):
        groups={}
        for j,row in enumerate(ct):groups.setdefault(tuple(row[:p+1]),[]).append(j)
        out.extend(dict(position=p,bodies=v)for v in groups.values())
    return out
def encode(d,cap=240,kind=0,depth=32):
    z=[83,d['a'],9,cap,8192,depth,kind]
    for ct,cr in zip(d['ct'],d.get('cr',[[]for _ in d['ct']])):z += [len(ct),len(cr),*ct,*cr]
    return ' '.join(map(str,z))+'\n'
