"""IDPRIOR: one-worker local puzzle experiments and bounded receipts."""
import os, sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/ip1319'; R=ROOT/'results/idprior_1319_20261111'
START=dt.datetime.fromisoformat('2026-11-11T13:37:57+00:00'); LIMIT=10800
PY='/Users/vycdev/eyeloop/venv/bin/python'
for d in ('tmp','cache','inputs','answers','outputs'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())
defs(ROOT/'scripts/tq1283_replay.py',{'physical'},globals())
def clock(stage,solver=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<LIMIT,'THREE_HOUR_LIMIT'
    if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage,**kw):
    elapsed=clock('checkpoint_'+stage)
    event('STAGES',dict(stage=stage,charged_awake_seconds=elapsed,**kw))
    print(json.dumps(dict(checkpoint=stage,utc=utc(),charged_seconds=elapsed,**kw)),flush=True)
def run_child(args,cap,tag,env=None,stdout=None):
    clock('child_launch',solver=True,tag=tag)
    child=subprocess.Popen(args,env=env,stdout=stdout,stderr=subprocess.STDOUT if stdout else None)
    beg=time.monotonic();event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap))
    try:
        child.wait(timeout=cap)
        assert child.returncode==0,('CHILD_FAILED',tag,child.returncode)
    finally:
        if child.poll() is None:
            child.terminate()
            try:child.wait(timeout=3)
            except subprocess.TimeoutExpired:child.kill();child.wait()
        event('CHILDREN',dict(event='reap',tag=tag,pid=child.pid,returncode=child.returncode,seconds=time.monotonic()-beg))
def warmkey(path,n,a=27):
    v=list(map(int,Path(path).read_text().split()));assert len(v)==n*(a+1)
    return dict(q=v[:n],T=[v[n+j*n:n+(j+1)*n] for j in range(a)])
def identities(key):return sum(row==list(range(len(row))) for row in key['T'])
def keycounts(key,answer):
    return dict(identities=identities(key),exact_rows=sum(x==y for x,y in zip(key['T'],answer['key']['T'])),names=sum(x==y for x,y in zip(key['q'],answer['key']['q'])))
