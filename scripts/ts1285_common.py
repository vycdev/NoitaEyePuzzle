"""Step1285 synthetic card-puzzle bookkeeping; all writes are task-owned."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/ts1285'
R = ROOT/'results/tcstall_1285_20261110'
OTHER = Path('/Users/vycdev/code/NoitaEyePuzzle')
START = '2026-11-10T22:10:16+00:00'
REFIT=os.environ.get('TS1285_REFIT','')
if REFIT:
    assert REFIT.replace('_','').isalnum(),'REFIT_TAG_MUST_BE_ALPHANUMERIC'
    G=G/'refits'/REFIT;R=G/'receipts'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
for d in ('tmp','cache','frozen','inputs','outputs','books','evaluation'):
    (G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, datetime as dt, functools, hashlib, itertools, json, math, random, re, shutil, subprocess, time, types, unicodedata
if REFIT:
    _startfile=G/'RUN_START.json'
    if not _startfile.exists():_startfile.write_text(json.dumps(dict(start=dt.datetime.now(dt.timezone.utc).isoformat()))+'\n')
    START=json.loads(_startfile.read_text())['start']
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_name(p.name+'.tmp')
    tmp.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n');os.replace(tmp,p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=len(b),sha256=sha(b))
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,disk=False):
    elapsed=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(START)).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,elapsed=elapsed,free_bytes=free));assert elapsed<12600,'3.5_HOUR_LIMIT'
    if disk:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage,**kw): dump('CHECKPOINT_'+stage,dict(utc=utc(),elapsed=clock('checkpoint_'+stage),**kw))
def blob(path,rev='7d913182f'): return subprocess.check_output(['git','show',rev+':'+path],cwd=ROOT)
def defs(path,names,ns):
    source=G/'frozen'/Path(path).name
    assert source.exists(),('UNPINNED_DEPENDENCY',path)
    nodes=[n for n in ast.parse(source.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),ns)
def modules():
    """Import immutable equations with only task storage/AST-source routing."""
    for row in read(R/'PINS.json')['files']:
        assert pin(ROOT/row['snapshot']['path'])==row['snapshot']
    sys.path.insert(0,str(G/'frozen'))
    common=types.ModuleType('nh1266_common');common.__dict__.update(globals());common.__name__='nh1266_common'
    sys.modules['nh1266_common']=common
    import nh1266_layered as h
    return h
def early(p):
    return sorted(range(p.get('n',83)),key=lambda y:(min((t for row in p['ciphertext'] for t,v in enumerate(row) if v==y),default=10**9),y))
def launch(tag,p,mode,cap=None):
    elapsed=clock('launch_'+tag,True);cap=cap or p['cap']
    assert 12600-elapsed>cap+300,'CLOSEOUT_RESERVE'
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');log=op.with_suffix('.log')
    assert not op.exists(),tag
    write(ip,p);tick=time.monotonic();env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(tick)
    with log.open('w') as f:
        script='scripts/ts1285_diagnostic.py' if mode in ('diagnostic','enumerate20') else 'scripts/ts1285_solver.py'
        child=subprocess.Popen([PY,'-B',script,mode,str(ip),str(op)],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
    event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap,free_bytes=shutil.disk_usage(ROOT).free,workers=2))
    why=None
    try:
        try:rc=child.wait(timeout=cap)
        except subprocess.TimeoutExpired:why='STRICT_INCLUSIVE_CAP';child.kill();rc=child.wait()
    finally:
        if child.poll() is None:child.kill();child.wait()
    seconds=time.monotonic()-tick
    event('CHILDREN',dict(event='reap',tag=tag,pid=child.pid,returncode=rc,seconds=seconds,reason=why))
    if why:
        if op.exists():op.rename(Path(str(op)+'.late_uncredited'))
        write(op,dict(status='CAPPED',reason=why,keys=[],seconds=seconds))
    assert rc==0 or why,(tag,rc,log.read_text()[-4000:])
    out=read(op);row=dict(tag=tag,status=out['status'],seconds=seconds,input=pin(ip),output=pin(op),log=pin(log),returncode=rc,outer_reason=why)
    event('CALLS',row);print('DONE',tag,out['status'],round(seconds,3),flush=True)
    return out,row
