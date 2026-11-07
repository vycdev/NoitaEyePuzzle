"""PCHRON1166 bookkeeping; no import opens an Eye packet."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/pc1166';R=ROOT/'results/pchron_1166_20261107'
for p in [G,R,*[G/s for s in ['tmp','cache','books','inputs','answers','outputs']]]:p.mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','POLARS_MAX_THREADS','RAYON_NUM_THREADS']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,copy,datetime as dt,hashlib,itertools,json,math,random,re,subprocess,time,resource,signal,ctypes
from functools import lru_cache
START=dt.datetime.fromisoformat('2026-11-07T05:16:39+00:00')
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
# H horizons mean total cells in the fixed nine-message concatenation, as1147.
def elapsed():return (dt.datetime.now(dt.timezone.utc)-START).total_seconds()
def clock(stage,**kw):
    row=dict(stage=stage,utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=elapsed(),measure='Conservative elapsed on owner nonsleeping Mac',numerical_workers=1,threads_per_worker=1,**kw)
    with (R/'CLOCK1166.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True);assert row['awake_seconds']<12600,'HARD_3.5_HOUR_CAP';return row['awake_seconds']
_ACTIVE=[]
def child(cmd,cap,log,input_path=None,memory_cap_bytes=6*1024**3):
    """Time and reap only our foreground child. Child self RSS guards apply too."""
    assert not _ACTIVE;tick=time.monotonic();log=Path(log);reason=None;peak=0;samples=0;short=0;usage=None
    lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True);lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int;buf=ctypes.create_string_buffer(96)
    with log.open('w') as f:
        inp=open(input_path,'rb') if input_path else None
        p=subprocess.Popen(cmd,cwd=ROOT,stdin=inp,stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,PC1166_CHILD='1'),start_new_session=True);_ACTIVE.append(p.pid)
        try:
            failures=0
            while True:
                pid,status,ru=os.wait4(p.pid,os.WNOHANG)
                if pid:usage=ru;p.returncode=os.waitstatus_to_exitcode(status);break
                got=lib.proc_pidinfo(p.pid,4,0,buf,96)
                if got==96:failures=0;samples+=1;peak=max(peak,(ctypes.c_uint64*2).from_buffer(buf)[1])
                else:failures+=1;short+=1
                # libproc may be sandbox-denied: pinned child self RSS plus wait4
                # is the authorized1160 fallback, never unrelated-process access.
                if peak>memory_cap_bytes:reason='MEMORY_LIMIT'
                if time.monotonic()-tick>=cap:reason=reason or 'TIME'
                if reason:
                    try:os.killpg(p.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                    _,status,usage=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(status);break
                time.sleep(.1)
        finally:
            if p.returncode is None:
                try:os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                _,status,usage=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(status)
            _ACTIVE.clear()
            if inp:inp.close()
    return dict(returncode=p.returncode,outer_capped=reason is not None,reason=reason,seconds=time.monotonic()-tick,command=cmd,log=pin(log),memory_cap_bytes=memory_cap_bytes,peak_rss_bytes=max(peak,int(usage.ru_maxrss) if usage else 0),libproc_samples=samples,libproc_short_reads=short,monitor='libproc own child with child self RSS guard and wait4 fallback',reaped=True)
def checkpoint(label):
    assert not _ACTIVE
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('pc1166_*')]+[str(R.relative_to(ROOT)),'notes/PCHRON_20261107.md','notes/pending/step1166_IDEAS_ROWS.md'];paths=[p for p in paths if (ROOT/p).exists()]
    subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True);subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True);subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','PCHRON1166: '+label],cwd=ROOT,check=True)
    for _ in range(20):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
    raise RuntimeError('Concurrent delivery failed')
def frozen(p):
    rel=str(p.relative_to(ROOT));assert subprocess.check_output(['git','show','HEAD:'+rel],cwd=ROOT)==p.read_bytes()

if os.environ.get('PC1166_CHILD')=='1':
    def _rss_guard(*_):
        if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>6*1024**3:os._exit(71)
    signal.signal(signal.SIGALRM,_rss_guard);signal.setitimer(signal.ITIMER_REAL,1,1)
