"""Bounded exact studies of four open synthetic Noita practice puzzles."""
import os, sys
sys.dont_write_bytecode = True
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
import ast, datetime as dt, hashlib, itertools, json, math, shutil, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LANE = Path('/Users/vycdev/code/NoitaEyePuzzle')
G = ROOT/'generated/wc1364'
R = ROOT/'results/wrongcert_1364_20261117'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
BASE = 'a2b702ed6'
TAGS = ('en0','en1','fi0','fi1')
for name in ('tmp','cache','inputs','answers','outputs'):
    (G/name).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def awake(): return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    Path(p).parent.mkdir(parents=True,exist_ok=True)
    Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def event(name,**x):
    with (R/(name+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def pin(p):
    p=Path(p);raw=p.read_bytes()
    return dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def clock(stage,**kw):
    seconds=awake()-read(R/'START.json')['start_awake']
    event('CLOCK',stage=stage,awake_seconds=seconds,**kw)
    assert seconds<9000,'2.5_HOUR_LIMIT'
    return seconds
def defs(path,names,ns):
    src=Path(path).read_text();nodes=[n for n in ast.parse(src).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def historical():
    ns={}
    defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'},ns)
    defs(ROOT/'scripts/tq1283_replay.py',{'physical'},ns)
    return ns
def timed(mode,tag,cap,*args):
    clock('before_'+tag,cap=cap)
    assert shutil.disk_usage(ROOT).free>6*1024**3
    start=awake();proc=None
    with (G/'tmp'/(tag+'.log')).open('w') as fd:
        try:
            proc=subprocess.Popen([PY,'-B',str(ROOT/'scripts/wc1364_run.py'),mode,*map(str,args)],stdout=fd,stderr=subprocess.STDOUT)
            event('CHILDREN',event='launch',tag=tag,pid=proc.pid,cap=cap)
            proc.wait(timeout=cap)
        except subprocess.TimeoutExpired:pass
        finally:
            if proc is not None:
                if proc.poll() is None:proc.kill()
                proc.wait()
                event('CHILDREN',event='reap',tag=tag,pid=proc.pid,returncode=proc.returncode,seconds=awake()-start)
    clock('after_'+tag)
    return proc.returncode
def checkpoint(stage,**x):
    write(R/(stage+'.json'),dict(utc=utc(),awake_seconds=clock('checkpoint_'+stage),**x))
