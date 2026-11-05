"""Language-ranked parity-deck puzzle study; task-local storage, one worker."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/langdeck_1090_20261106'
G = ROOT/'generated/lr1090'
for p in [R,G,*[G/s for s in ['tmp','cache','inputs','outputs','controls','books','answers']]]:
    p.mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, copy, datetime as dt, hashlib, heapq, itertools, json, math, random, re, subprocess, time
START = dt.datetime.fromisoformat('2026-11-05T23:39:59+00:00')
PY = sys.executable
ABC = ALPH = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
OLD = ROOT/'results/paritydeck_1086_20261105'
OLDG = ROOT/'generated/pd1086'
PACKET_SHA = '92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
MASK = [True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);s=(now-START).total_seconds()
    x=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,workers=1,threads=1,**kw)
    with (R/'CLOCK1090.jsonl').open('a') as f:f.write(canon(x)+'\n')
    print(canon(x),flush=True)
    assert s<12600,'210 minute hard cap'
    return s
def checkpoint(message,extra=()):
    paths=[str(p.relative_to(ROOT))for p in (ROOT/'scripts').glob('lr1090_*')]+[str(R.relative_to(ROOT))]+list(extra)
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','Step1090 language deck: '+message],check=True)
    for _ in range(8):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
    raise RuntimeError('Concurrent push retry cap')
# Import only pure public recipe declarations, with all storage rebound above.
tree=ast.parse((ROOT/'scripts/pd1086_models.py').read_text())
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) or isinstance(n,ast.Assign)]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned_pd1086_models','exec'),globals())
