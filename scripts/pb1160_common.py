"""PBANK2 task-owned bookkeeping. Imports never open Eye packets."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/pb1160';R=ROOT/'results/pbank2_1160_20261107'
for p in [G,R,G/'tmp',G/'cache',G/'books',G/'inputs',G/'answers',G/'outputs']:p.mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','POLARS_MAX_THREADS','RAYON_NUM_THREADS']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,copy,datetime as dt,hashlib,itertools,json,math,random,re,subprocess,time,resource,signal
from functools import lru_cache
START=dt.datetime.fromisoformat('2026-11-07T02:20:23+00:00')
L=[98,102,117,101,136,123,118,119,113];ABC=ALPH='abcdefghijklmnopqrstuvwxyz '
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE=[(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(x):
    seen={};return [seen.setdefault(a,len(seen)) for a in x]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
    p=Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def prefix(ct,H):
    out=[]
    for row in ct:
        if H<=0:break
        out.append(row[:H]);H-=len(out[-1])
    return out
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,awake_measure='Conservative elapsed on owner nonsleeping Mac',maximum_numerical_workers=1,threads_per_worker=1,**kw)
    with (R/'CLOCK1160.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True);assert elapsed<12600,'HARD_3.5_HOUR_CAP';return elapsed
_ACTIVE=[]
def processes(stage):
    cmd=['ps','-p',','.join(map(str,[os.getpid(),os.getppid(),*_ACTIVE])),'-o','pid,ppid,command']
    try:p=subprocess.run(cmd,capture_output=True,text=True,timeout=5)
    except OSError as e:p=subprocess.CompletedProcess(cmd,126,'',str(e))
    row=dict(stage=stage,utc=dt.datetime.now(dt.timezone.utc).isoformat(),owned_numerical_children=list(_ACTIVE),tracked_worker_count=len(_ACTIVE),ps_returncode=p.returncode,ps_output=p.stdout,ps_error=p.stderr,qualification='ps denied by sandbox if nonzero; no global process visibility claimed. Foreground serial parent tracks, times, kills only its own child and reaps it.')
    with (R/'PROCESSES1160.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    assert not _ACTIVE

def limits():
    # macOS sandbox rejects setrlimit. Solver has a measured self-RSS guard.
    pass

def child(cmd,cap,log,input_path=None):
    assert not _ACTIVE
    tick=time.monotonic();log=Path(log)
    with log.open('w') as f:
        inp=open(input_path,'rb') if input_path else None
        p=subprocess.Popen(cmd,cwd=ROOT,stdin=inp,stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,PB1160_CHILD='1' if any(str(a).endswith(('pb1160_cp.py','pb1160_sources.py','pb1160_readability.py')) for a in cmd) else '0'),start_new_session=True)
        _ACTIVE.append(p.pid);capped=False
        try:rc=p.wait(timeout=cap)
        except subprocess.TimeoutExpired:
            capped=True;os.killpg(p.pid,signal.SIGKILL);rc=p.wait()
        finally:
            _ACTIVE.clear()
            if inp:inp.close()
    return dict(returncode=rc,outer_capped=capped,seconds=time.monotonic()-tick,command=cmd,log=pin(log),memory_cap_bytes=6*1024**3)

def checkpoint(label):
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('pb1160_*')]+[str(R.relative_to(ROOT)),'notes/PBANK2_20261107.md','notes/pending/step1160_IDEAS_ROWS.md'];paths=[p for p in paths if (ROOT/p).exists()]
    subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
    subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','PBANK2 step1160: '+label],cwd=ROOT,check=True)
    for attempt in range(20):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
        time.sleep(2)
    raise RuntimeError('Concurrent Git delivery failed')
def frozen(p):
    rel=str(p.relative_to(ROOT));assert subprocess.check_output(['git','show','HEAD:'+rel],cwd=ROOT)==p.read_bytes()

if os.environ.get('PB1160_CHILD')=='1':
    import threading
    def _memory_guard():
        while True:
            if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>6*1024**3:os._exit(71)
            time.sleep(1)
    threading.Thread(target=_memory_guard,daemon=True).start()
