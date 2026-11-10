"""TCPARTIAL owned storage, clocks and bounded one-worker practice calls."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/pt1270'
R = ROOT/'results/tcpartial_1270_20261110'
G.mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n')
for d in ('tmp','cache','books','inputs','answers','outputs','checks'):
    (G/d).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1', PYTHONPYCACHEPREFIX=str(G/'cache'))
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time
START = dt.datetime.fromisoformat('2026-11-10T19:04:08+00:00')
DEADLINE = START + dt.timedelta(hours=3.5)
PY = '/Users/vycdev/eyeloop/venv/bin/python'
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p, x):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = G/'tmp'/('atomic_'+sha(str(p).encode())+'.json')
    tmp.write_text(json.dumps(x, indent=2, sort_keys=True, ensure_ascii=False)+'\n')
    os.replace(tmp,p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p); b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)), bytes=len(b), sha256=sha(b))
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f:
        f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage, metadata=False):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,elapsed=elapsed,free_bytes=free))
    assert elapsed<12600, '3.5_HOUR_LIMIT'
    if not metadata: assert free>=6*1024**3, 'DISK_BELOW_6_GIB'
    return elapsed
def defs(path,names,ns):
    nodes=[n for n in ast.parse((ROOT/path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),ns)
def checkpoint(stage, data):
    dump('CHECKPOINT_'+stage,dict(utc=utc(),elapsed=clock('checkpoint_'+stage,True),**data))
def launch(tag,p,mode='solve',cap=None):
    clock('child_'+tag)
    cap=float(cap or p.get('cap',600))
    assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+600, 'CLOSEOUT_RESERVE'
    ip=G/'inputs'/(tag+'.json'); op=G/'outputs'/(tag+'.json'); log=op.with_suffix('.log')
    assert not op.exists(), tag
    write(ip,p); tick=time.monotonic(); env=os.environ.copy(); env['TC1245_CASE_STARTED_MONO']=str(tick)
    with log.open('w') as f:
        child=subprocess.Popen([PY,'-B','scripts/pt1270_solver.py',mode,str(ip),str(op)],stdout=f,stderr=subprocess.STDOUT,env=env)
        event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap))
        reason=None
        try:
            try: rc=child.wait(timeout=cap)
            except subprocess.TimeoutExpired:
                reason='STRICT_INCLUSIVE_TIME_CAP'; child.kill(); rc=child.wait()
        finally:
            if child.poll() is None: child.kill(); child.wait()
    seconds=time.monotonic()-tick
    event('CHILDREN',dict(event='reap',tag=tag,pid=child.pid,returncode=rc,seconds=seconds,reason=reason))
    if reason:
        if op.exists(): op.rename(op.with_suffix('.late_uncredited.json'))
        write(op,dict(status='CAPPED',reason=reason,keys=[],seconds=seconds))
    assert (rc==0 or reason) and op.exists(), (tag,rc,log.read_text()[-5000:])
    out=read(op); row=dict(tag=tag,status=out['status'],certificates=len(out.get('keys',[])),seconds=seconds,input=pin(ip),output=pin(op),log=pin(log))
    print('DONE',tag,out['status'],round(seconds,3),flush=True)
    return out,row

def batch(jobs):
    """At most two one-thread solver children; parent only waits/reaps."""
    pending=list(jobs); active=[]; completed=[]
    try:
        while pending or active:
            while pending and len(active)<2:
                tag,p=pending.pop(0);clock('child_'+tag);cap=p['cap']
                assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+600,'CLOSEOUT_RESERVE'
                ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');log=op.with_suffix('.log')
                assert not op.exists(),tag
                write(ip,p);tick=time.monotonic();env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(tick)
                fd=log.open('w');child=subprocess.Popen([PY,'-B','scripts/pt1270_solver.py','solve',str(ip),str(op)],stdout=fd,stderr=subprocess.STDOUT,env=env)
                active.append(dict(tag=tag,p=p,ip=ip,op=op,log=log,fd=fd,child=child,tick=tick))
                event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap))
            for z in active[:]:
                child=z['child'];reason=None;rc=child.poll()
                if rc is None and time.monotonic()-z['tick']>=z['p']['cap']:
                    reason='STRICT_INCLUSIVE_TIME_CAP';child.kill();rc=child.wait()
                if rc is None:continue
                child.wait();z['fd'].close();seconds=time.monotonic()-z['tick']
                event('CHILDREN',dict(event='reap',tag=z['tag'],pid=child.pid,returncode=rc,seconds=seconds,reason=reason))
                if reason:
                    if z['op'].exists():z['op'].rename(z['op'].with_suffix('.late_uncredited.json'))
                    write(z['op'],dict(status='CAPPED',reason=reason,keys=[],seconds=seconds))
                assert (rc==0 or reason) and z['op'].exists(),(z['tag'],rc,z['log'].read_text()[-5000:])
                out=read(z['op']);row=dict(tag=z['tag'],status=out['status'],certificates=len(out.get('keys',[])),seconds=seconds,input=pin(z['ip']),output=pin(z['op']),log=pin(z['log']))
                completed.append(row);active.remove(z);print('DONE',z['tag'],out['status'],round(seconds,3),flush=True)
            if active:time.sleep(1)
    finally:
        for z in active:
            if z['child'].poll() is None:z['child'].kill()
            z['child'].wait();z['fd'].close()
            event('CHILDREN',dict(event='emergency_reap',tag=z['tag'],pid=z['child'].pid))
    return completed
