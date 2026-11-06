"""Owned bookkeeping for the Marathon97 puzzle experiment; no Eye imports."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/m97_1149'
R = ROOT/'results/marathon97_1149_20261106'
for p in (G,R,G/'tmp',G/'cache',G/'development',G/'books'):
    p.mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE','RAYON_NUM_THREADS'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, copy, datetime as dt, hashlib, itertools, json, math, random, re, subprocess, time
START = dt.datetime.fromisoformat('2026-11-06T22:11:52+00:00')
L = [98,102,117,101,136,123,118,119,113]
ABC = 'abcdefghijklmnopqrstuvwxyz '
MASK = [True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):
    return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE = [(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
COPIES = [(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),awake_upper_bound_seconds=elapsed,method='Elapsed on owner-declared nonsleeping Mac; no power or event logs.',numerical_workers=1,threads=1,**kw)
    with (R/'CLOCK1149.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True);assert elapsed<12600,'HARD_TIME_LIMIT'
    return elapsed
def checkpoint(label,ledger=False):
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('m97_1149_*')]+[str(R.relative_to(ROOT)),'notes/MARATHON97_20261106.md']
    if ledger:
        subprocess.run([sys.executable,'scripts/build_research_map.py'],cwd=ROOT,check=True)
        subprocess.run(['node','tests/test_research_map.cjs'],cwd=ROOT,check=True)
        paths+=['notes/IDEAS.md','README.md','data/research-map.json','research-map.html']
        paths += [p for p in ('notes/pending/step1143_IDEAS_ROWS.md','notes/pending/step1145_IDEAS_ROWS.md') if (ROOT/p).exists() or subprocess.check_output(['git','ls-files','--',p],cwd=ROOT).strip()]
    subprocess.run(['git','add','-A','--',*paths],cwd=ROOT,check=True)
    subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','Marathon97 step1149: '+label],cwd=ROOT,check=True)
    for attempt in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
    raise RuntimeError('PUSH_BLOCKED_AFTER_12_RETRIES')
