"""CORESKEL3 puzzle experiment bookkeeping, bounded to this clone."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/coreskel3_1225_20261109'
G = ROOT/'generated/ck1225'
for n in ('cache','tmp','books','inputs','answers','outputs','logs'):
    (G/n).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1',
                  CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PIP_CACHE_DIR=str(G/'cache/pip'))
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time
from functools import lru_cache
START = dt.datetime.fromisoformat('2026-11-09T10:00:02+00:00')
DEADLINE = START+dt.timedelta(hours=4)
CUTOFF = DEADLINE-dt.timedelta(minutes=20)
PY = '/Users/vycdev/eyeloop/venv/bin/python'
L = [98,102,117,101,136,123,118,119,113]
ABC = 'abcdefghijklmnopqrstuvwxyz '
LAST = 0
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    q=p.with_suffix(p.suffix+'.tmp'); q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n'); os.replace(q,p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p)
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f: f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def disk(stage,launch=False):
    global LAST
    free=shutil.disk_usage(ROOT).free; LAST=time.monotonic(); event('DISK1225',dict(stage=stage,free_bytes=free))
    assert free >= (6 if launch else 3)*1024**3, 'DISK_FLOOR'
    return free
def clock(stage):
    if time.monotonic()-LAST>=30: disk(stage)
    sec=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    event('CLOCK1225',dict(stage=stage,awake_seconds=sec,method='Conservative UTC elapsed on owner-declared nonsleeping Mac'))
    assert sec<14400, 'FOUR_HOUR_CAP'
    return sec
def gitread(path,rev='0691f6d27'):
    return subprocess.check_output(['git','show',rev+':'+path])
def cache(path,rev='0691f6d27'):
    b=gitread(path,rev); p=G/'cache'/Path(path).name; p.write_bytes(b)
    return pin(p)|dict(git_source=path,revision=rev)
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def pushed(n):
    assert subprocess.check_output(['git','show','origin/main:'+str((R/(n+'.json')).relative_to(ROOT))])==(R/(n+'.json')).read_bytes()
def checkpoint(label,ledger=False):
    clock('checkpoint:'+label); disk('git',True)
    paths=['results/coreskel3_1225_20261109','notes/CORESKEL3_20261109.md','.gitignore']+[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('ck1225_*')]
    if ledger: paths+=['notes/IDEAS.md','README.md','data/research-map.json','research-map.html','notes/pending']
    subprocess.run(['git','add','-A','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','CORESKEL3 step1225: '+label],check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
if __name__=='__main__': checkpoint(sys.argv[1],True)
