"""Owned RELABELJOIN bookkeeping. Import never reads a puzzle packet."""
import os
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/rj1224'
R = ROOT / 'results/relabeljoin_1224_20261109'
for p in (G, R, G/'tmp', G/'cache', G/'books', G/'inputs', G/'answers', G/'outputs'):
    p.mkdir(parents=True, exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PYTHONDONTWRITEBYTECODE='1')
import ast
import collections
import datetime as dt
import hashlib
import itertools
import json
import math
import random
import re
import shutil
import subprocess
import time
START = dt.datetime.fromisoformat('2026-11-09T09:46:21+00:00')
DEADLINE = START + dt.timedelta(seconds=12600)
PY = '/Users/vycdev/eyeloop/venv/bin/python'
L = [98,102,117,101,136,123,118,119,113]
ABC = 'abcdefghijklmnopqrstuvwxyz '
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(q,p)
def dump(n,x): write(R/(n+'.json'),x)
def sha(b): return hashlib.sha256(b).hexdigest()
def pin(p):
    p=Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=sha(p.read_bytes()))
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x),sort_keys=True)+'\n')
def clock(stage):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    event('CLOCK1224',dict(stage=stage,charged_awake_seconds=elapsed,deadline=DEADLINE.isoformat(),method='All UTC elapsed charged; owner-declared nonsleeping Mac'))
    assert elapsed<12600,'HARD_TIME_LIMIT'
    return elapsed
def disk(stage,launch=True):
    free=shutil.disk_usage(ROOT).free;event('DISK1224',dict(stage=stage,free_bytes=free))
    assert not launch or free>=6*1024**3,'BELOW_6_GiB_NO_CHILD'
    return free
def defs(p,names,ns):
    nodes=[x for x in ast.parse((ROOT/p).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),p,'exec'),ns)
def owned_paths():
    return [str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('rj1224_*')]+[str(R.relative_to(ROOT))]+[str(p.relative_to(ROOT)) for p in (ROOT/'notes/RELABELJOIN_20261109.md',ROOT/'notes/pending/step1224_IDEAS_ROWS.md') if p.exists()]
def checkpoint(label):
    clock('checkpoint:'+label);disk('checkpoint')
    subprocess.run(['git','add','--',*owned_paths()],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    staged=subprocess.check_output(['git','diff','--cached','--name-only'],text=True).splitlines()
    assert all(p in owned_paths() or p.startswith(str(R.relative_to(ROOT))+'/') for p in staged),staged
    if not staged:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','RELABELJOIN step1224: '+label],check=True)
    for _ in range(12):
        assert shutil.disk_usage(ROOT).free>=6*1024**3,'BELOW_6_GiB_NO_CHILD'
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
def pushed(name):
    p=R/(name+'.json');assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes()
def run(cmd,label,cap):
    clock('launch:'+label);disk('launch:'+label);start=time.monotonic();last=start
    log=G/'outputs'/f'{label}.log';reason='EXIT'
    with log.open('w') as f:
        p=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy());event('CHILDREN1224',dict(action='launch',pid=p.pid,label=label))
        try:
            while p.poll() is None:
                time.sleep(.5);now=time.monotonic()
                if now-last>=30:
                    free=disk('running:'+label,False);last=now
                    if free<3*1024**3:reason='BELOW_3_GiB';p.terminate();break
                if now-start>=cap or dt.datetime.now(dt.timezone.utc)>=DEADLINE-dt.timedelta(minutes=20):
                    reason='TIME_LIMIT';p.terminate();break
            try:code=p.wait(timeout=5)
            except subprocess.TimeoutExpired:p.kill();code=p.wait();reason+=':OWN_KILL'
        finally:
            if p.poll() is None:p.kill();p.wait()
    result=dict(code=code,seconds=time.monotonic()-start,reason=reason,log=pin(log))
    event('CHILDREN1224',dict(action='reaped',pid=p.pid,label=label,**result));return result
if __name__=='__main__':checkpoint(sys.argv[1])
