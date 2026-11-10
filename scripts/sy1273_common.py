"""Owned bookkeeping and pure pinned rules for synthetic TCSYNC puzzles."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/sy1273'
R = ROOT / 'results/tcsync_1273_20261110'
for d in ('tmp', 'cache', 'books', 'frozen', 'inputs', 'answers', 'outputs'):
    (G / d).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                 XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1')
import ast, collections, datetime as dt, hashlib, itertools, json, math, random
import re, shutil, subprocess, time, types
START = dt.datetime.fromisoformat('2026-11-10T19:54:39+00:00')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p, x):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = G/'tmp'/('atomic_'+sha(str(p).encode()))
    tmp.write_text(json.dumps(x, indent=2, sort_keys=True, ensure_ascii=False)+'\n')
    os.replace(tmp, p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p); b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)), bytes=len(b), sha256=sha(b))
def clock(stage, launch=False):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    free=shutil.disk_usage(ROOT).free
    with (R/'CLOCK1273.jsonl').open('a') as f:
        f.write(json.dumps(dict(utc=utc(),stage=stage,elapsed=elapsed,free_bytes=free))+'\n')
    assert elapsed<10800, 'THREE_HOUR_LIMIT'
    if launch: assert free>=6*1024**3, 'DISK_BELOW_6_GIB'
    return elapsed
def defs(path,names,ns):
    nodes=[n for n in ast.parse((ROOT/path).read_text()).body
           if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),ns)
def rules():
    ns=dict(random=random,math=math,collections=collections,itertools=itertools)
    defs('scripts/kc1152_models.py',{'readers','banks','encode','decode'},ns)
    defs('scripts/tc2_1165_models.py',{'defect','endpoint','canonical_tape','legal','pulls','physical','uniform_key'},ns)
    return types.SimpleNamespace(**ns)
def child(tag, script, args, cap):
    """One timed foreground child, one numerical thread, always collected."""
    clock('before_'+tag,True)
    assert 10800-clock('reserve_'+tag)>cap+600, 'CLOSEOUT_RESERVE'
    log=G/'outputs'/(tag+'.log'); start=time.monotonic(); reason=None
    with log.open('w') as fd:
        p=subprocess.Popen([PY,'-B',script,*map(str,args)],stdout=fd,stderr=subprocess.STDOUT,env=os.environ.copy())
        try:
            rc=p.wait(timeout=cap)
        except subprocess.TimeoutExpired:
            reason='INCLUSIVE_TIMEOUT'; p.terminate()
            try: p.wait(timeout=2)
            except subprocess.TimeoutExpired: p.kill(); p.wait()
            rc=p.returncode
        finally:
            if p.poll() is None: p.kill(); p.wait()
    row=dict(tag=tag,pid=p.pid,returncode=rc,seconds=time.monotonic()-start,
             cap=cap,reason=reason,reaped=p.poll() is not None,log=pin(log))
    with (R/'CHILDREN1273.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    return row
