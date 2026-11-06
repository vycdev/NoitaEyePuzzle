"""PHASEDRIVE owned bookkeeping. Imports never access Eye inputs."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/pd1143'
R = ROOT / 'results/phasedrive_1143_20261106'
for p in [G, R, G/'tmp', G/'cache', G/'books', G/'inputs', G/'answers', G/'outputs']:
    p.mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE','POLARS_MAX_THREADS','RAYON_NUM_THREADS']:
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PYTHONDONTWRITEBYTECODE='1')
import ast, collections, copy, datetime as dt, hashlib, itertools, json, math, random, re, subprocess, time
from functools import lru_cache
START = dt.datetime.fromisoformat('2026-11-06T19:46:37+00:00')
L = [98,102,117,101,136,123,118,119,113]
ABC = ALPH = 'abcdefghijklmnopqrstuvwxyz '
MASK = [True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):
    return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE = [(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
COPIES = [(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def lcp(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(x):
    seen={}
    return [seen.setdefault(a,len(seen)) for a in x]
def read(p):
    return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
    p=Path(p)
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,awake_measure='All elapsed seconds on nonsleeping Mac, conservative',numerical_workers=1,threads_per_worker=1,**kw)
    with (R/'CLOCK1143.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
    assert elapsed<12600,'HARD_3.5_HOUR_LIMIT'
    return elapsed
def boundary_guard():
    # Task-local write barrier requests a safe exit of the obsolete owned
    # fixed-search adapter at its next save. Git rebases can restore mode644.
    if (G/'fixed_adapter_boundary_stop.pending').exists():
        os.chmod(R/'COUNTGATE_DRIVE1143.json',0o444)
def checkpoint(label):
    boundary_guard()
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('pd1143_*')]
    paths += [str(R.relative_to(ROOT)),'notes/PHASEDRIVE_20261106.md','notes/pending/step1143_IDEAS_ROWS.md']
    paths=[p for p in paths if (ROOT/p).exists()]
    subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
    subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode==0:
        boundary_guard();return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','PHASEDRIVE step1143: '+label],cwd=ROOT,check=True)
    for attempt in range(20):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:
            boundary_guard();return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
        time.sleep(2)
    raise RuntimeError('DELIVERY_BLOCKED_AFTER_20_CONCURRENT_PUSH_RETRIES')
