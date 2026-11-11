"""READERBR synthetic puzzle utilities; historical storage is read only."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, datetime as dt, hashlib, json, math, random, shutil, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/tw1318'
R = ROOT/'results/readerbr_1318_20261111'
OLD = ROOT/'generated/tr1313'
OLD_R = ROOT/'results/tcreaders_1313_20261111'
START = dt.datetime.fromisoformat('2026-11-11T12:23:32+00:00')
LIMIT = 10800
PY = '/Users/vycdev/eyeloop/venv/bin/python'
L = [98,102,117,101,136,123,118,119,113]
for d in ('tmp','cache','inputs','answers','outputs'):
    (G/d).mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n')
R.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text())
def write(p, v): Path(p).write_text(json.dumps(v, indent=2, sort_keys=True)+'\n')
def dump(name,v): write(R/(name+'.json'),v)
def pin(p):
    p=Path(p)
    return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def extract(path,names,ns):
    nodes=[v for v in ast.parse(Path(path).read_text()).body if isinstance(v,(ast.FunctionDef,ast.ClassDef)) and v.name in names]
    assert {v.name for v in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
extract(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect'},globals())
extract(ROOT/'scripts/tr1313_common.py',{'legal','encrypt','decrypt','certificate','rotate_key'},globals())
def certificate(packet,key,text):
    # Reader-unknown exact packets deliberately omit a starting layout.
    n=packet['n'];a=packet.get('a',27);k=dict(key)
    if 'readers' not in k:k['readers']=packet.get('readers',readers(n,a))
    return legal(k,n,a) and decrypt(packet['ciphertext'],k,n,a)==text and encrypt(text,k,n,a)==packet['ciphertext'] and all(x is None or x==v for rr,tt in zip(packet['crib'],text) for x,v in zip(rr,tt))
def clock(stage,launch=False):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    free=shutil.disk_usage(ROOT).free
    row=dict(utc=utc(),stage=stage,charged_awake_seconds=elapsed,free_bytes=free)
    with (R/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    assert elapsed<LIMIT, 'THREE_HOUR_LIMIT'
    if launch: assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage,**kw):
    elapsed=clock('checkpoint_'+stage)
    dump('CHECKPOINT',dict(utc=utc(),stage=stage,charged_awake_seconds=elapsed,**kw))
    print('CHECKPOINT',stage,round(elapsed,3),flush=True)
def native(args,timeout,**kw):
    clock('native_before',launch=True)
    started=time.monotonic()
    if kw.pop('capture_output',False):kw.update(stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    child=subprocess.Popen(args,**kw)
    try:
        stdout,stderr=child.communicate(timeout=timeout)
        rc=child.returncode
    except BaseException as e:
        child.terminate()
        try:child.wait(timeout=4)
        except subprocess.TimeoutExpired:child.kill();child.wait()
        with (R/'CHILDREN.jsonl').open('a') as f:f.write(json.dumps(dict(utc=utc(),args=list(map(str,args)),seconds=time.monotonic()-started,status=type(e).__name__,reaped=True))+'\n')
        raise
    with (R/'CHILDREN.jsonl').open('a') as f:f.write(json.dumps(dict(utc=utc(),args=list(map(str,args)),seconds=time.monotonic()-started,returncode=rc,reaped=True))+'\n')
    if rc:raise subprocess.CalledProcessError(rc,args)
    return subprocess.CompletedProcess(args,rc,stdout,stderr)
