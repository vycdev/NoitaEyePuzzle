"""Owned storage and clocks for the synthetic TCSYNC card puzzle pilot."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, datetime as dt, hashlib, json, math, random, shutil, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/sy1303'
R = ROOT/'results/tcsync_1303_20261111'
START = dt.datetime.fromisoformat('2026-11-11T06:15:46+00:00')
LIMIT = 12600
PY = '/Users/vycdev/eyeloop/venv/bin/python'
for d in ('tmp','cache','inputs','answers','outputs'):
    (G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','event','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
def pin(p):
    p=Path(p);b=p.read_bytes()
    try: name=str(p.relative_to(ROOT))
    except ValueError: name=str(p)
    return dict(path=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,solver=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    free=shutil.disk_usage(ROOT).free
    restoration_only=os.environ.get('SY1303_RESTORATION_ONLY')=='1'
    event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,restoration_only=restoration_only,**kw))
    assert elapsed < LIMIT or (restoration_only and not solver), 'THREE_AND_HALF_HOUR_LIMIT'
    if solver: assert free >= 6*1024**3, 'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage,**kw):
    elapsed=clock('checkpoint_'+stage)
    dump('CHECKPOINT_'+stage,dict(utc=utc(),charged_awake_seconds=elapsed,**kw))
def background():
    import ctypes
    try: os.nice(10)
    except PermissionError: pass
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos: qos(9,0)
def child(args,tag,cap):
    clock('launch_'+tag,solver=True)
    tick=time.monotonic();log=G/'outputs'/(tag+'.log')
    with log.open('w') as fd:
        c=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT)
        event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,cap=cap))
        capped=False
        try: c.wait(timeout=cap)
        except subprocess.TimeoutExpired: capped=True;c.kill();c.wait()
        finally:
            if c.poll() is None: c.kill();c.wait()
    row=dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,capped=capped,reaped=True,seconds=time.monotonic()-tick,log=pin(log))
    event('CHILDREN',row)
    return row
