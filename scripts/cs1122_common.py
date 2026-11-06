"""Local single-threaded shared-map deck-puzzle research, step 1122."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_k]='1'
from pathlib import Path
import ast, collections, copy, csv, datetime, hashlib, itertools, json, math, random, re, subprocess, sys, time, urllib.request, unicodedata
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/cs1122';R=ROOT/'results/cribshare_1122_20261106'
START=datetime.datetime.fromisoformat('2026-11-06T12:12:00+00:00')
os.environ['CLANG_MODULE_CACHE_PATH']=str(G/'cache/clang')
os.environ['XDG_CACHE_HOME']=str(G/'cache')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),PYTHONDONTWRITEBYTECODE='1',PYTHONPYCACHEPREFIX=str(G/'cache'))
for p in (G/'tmp',G/'cache',R):p.mkdir(parents=True,exist_ok=True)
ABC='abcdefghijklmnopqrstuvwxyz '
L=[98,102,117,101,136,123,118,119,113]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))
def defs(p,names,ns):
    nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
    assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
def clock(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
    with (R/'CLOCK1122.jsonl').open('a')as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True);assert elapsed<12600,'3.5 hour awake cap';return elapsed
def checkpoint(label,extra=()):
    paths=[str(p.relative_to(ROOT))for pat in ['scripts/cs1122_*','results/cribshare_1122_20261106','notes/CRIBSHARE_20261106.md']for p in ROOT.glob(pat)]
    subprocess.run(['git','add','--',*paths,*extra],cwd=ROOT,check=True)
    subprocess.run([sys.executable,'-B','scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    subprocess.run(['git','-c','pack.threads=1','commit','-m','CRIBSHARE 1122: '+label],cwd=ROOT,check=True)
    for _ in range(10):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
    raise RuntimeError('Concurrent push retries exhausted')
def fork(i,j):
    return max(f for members,f in [(range(9),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)]if i in members and j in members)
TREE=[(i,j,fork(i,j))for i in range(9)for j in range(i+1,9)]
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def pattern(x):
    seen={};return [seen.setdefault(v,len(seen))for v in x]
defs(ROOT/'scripts/kt1110_independent.py',{'model','actions','encrypt','decode','exact'},globals())
def output_seal(name):
    """Load either a compact committed receipt or its owned ignored bulk seal."""
    x=read(R/name)
    if 'rows' not in x:
        p=x['output'];assert sha(ROOT/p['path'])==p['sha256'];x=read(ROOT/p['path'])
    return x
