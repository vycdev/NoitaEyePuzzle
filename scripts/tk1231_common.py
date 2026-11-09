"""Owned, bounded Noita repeated-passage puzzle experiment."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/tk1231'
R = ROOT/'results/tknear2_1231_20261109'
for p in (G, R, G/'tmp', G/'cache', G/'books', G/'inputs', G/'answers', G/'outputs'):
    p.mkdir(parents=True, exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PYTHONDONTWRITEBYTECODE='1')
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time
START = dt.datetime.fromisoformat('2026-11-09T16:10:22+00:00')
DEADLINE = START + dt.timedelta(hours=4)
PY = '/Users/vycdev/eyeloop/venv/bin/python'
L = [98,102,117,101,136,123,118,119,113]
ABC = 'abcdefghijklmnopqrstuvwxyz '
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text())
def sha(b): return hashlib.sha256(b).hexdigest()
def write(p,x):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    q=G/'tmp'/('atomic_'+sha(str(p).encode())+'.json.tmp')
    q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n'); os.replace(q,p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p); return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=sha(p.read_bytes()))
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f: f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,launch=False):
    sec=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(); free=shutil.disk_usage(ROOT).free
    event('CLOCK1231',dict(stage=stage,charged_awake_seconds=sec,free_bytes=free))
    assert sec<14400,'FOUR_HOUR_CAP'
    assert free >= (6 if launch else 3)*1024**3,'DISK_FLOOR'
    return sec
def defs(p,names,ns):
    nodes=[x for x in ast.parse((ROOT/p).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes}==set(names),(p,names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),p,'exec'),ns)
def pushed(n):
    p=R/(n+'.json'); assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes()
def checkpoint(label,ledger=False):
    clock('checkpoint:'+label,True)
    paths=['.gitignore','results/tknear2_1231_20261109','notes/TKNEAR2_20261109.md']+[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('tk1231_*')]
    if ledger: paths += ['notes/IDEAS.md','README.md','data/research-map.json','research-map.html','notes/pending']
    paths=[p for p in paths if (ROOT/p).exists() or subprocess.run(['git','ls-files','--error-unmatch',p],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0]
    subprocess.run(['git','add','-A','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','TKNEAR2 step1231: '+label],check=True)
    for _ in range(15):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
