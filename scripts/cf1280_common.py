"""Task-local paths and frozen EYEGEOM adapter for Noita puzzle controls."""
import os
import sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, ctypes, datetime as dt, hashlib, html, itertools, json, math, random, re, shutil, subprocess, time, types, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/cf1280'
R = ROOT/'results/cyclefit_1280_20261110'
START = dt.datetime.fromisoformat('2026-11-10T21:18:53+00:00')
for p in (G/'tmp',G/'cache',G/'books',G/'plants',G/'answers',R):
    p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def read(p): return json.loads(Path(p).read_text())
def write(p,x): Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p); b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,free_bytes=shutil.disk_usage(ROOT).free,**kw)
    with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
    print(stage,round(elapsed,3),kw,flush=True)
    assert elapsed<9000,'2.5_HOUR_CAP'
    return x
def defs(path,names,ns):
    tree=ast.parse(Path(path).read_text());nodes=[x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def frozen_generator():
    """Original scientific definitions; only bulk/cache paths and start change.

    No historical run/setup/source runner is executed. The original R is kept
    read-only for geometry; no dump/clock calls from that module are used.
    """
    protocol=read(ROOT/'results/eyegeom_1279_20261110/PROTOCOL.json')
    for item in protocol['code_pins']+[protocol['geometry']]:assert pin(ROOT/item['path'])==item,item
    path=ROOT/'scripts/eg1279_common.py';s=path.read_text()
    s=s.replace("G = ROOT/'generated/eg1279'","G = ROOT/'generated/cf1280'")
    s=s.replace("for p in (G/'tmp',G/'cache',G/'books',G/'answers',G/'plants',R): p.mkdir(parents=True,exist_ok=True)","# Adapter: own directories already created; original results read-only.")
    s=s.replace("START = dt.datetime.fromisoformat('2026-11-10T20:58:07+00:00')",f"START = dt.datetime.fromisoformat('{START.isoformat()}')")
    m=types.ModuleType('eg1279_common');m.__file__=str(path);sys.modules[m.__name__]=m
    exec(compile(s,str(path),'exec'),m.__dict__)
    g=types.ModuleType('cf1280_frozen_generator');g.__file__=str(ROOT/'scripts/eg1279_generator.py')
    exec(compile(Path(g.__file__).read_text(),g.__file__,'exec'),g.__dict__)
    return g
