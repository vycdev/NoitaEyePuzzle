"""Task-local MARATHON110 puzzle utilities. Import reads no Eye data."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/m110_1228'
R = ROOT/'results/marathon110_1228_20261109'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TEMP=str(G/'tmp'), TMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),
                  PIP_CACHE_DIR=str(G/'cache/pip'), PYTHONDONTWRITEBYTECODE='1')
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time
from functools import lru_cache
START = dt.datetime.fromisoformat('2026-11-09T13:13:04+00:00')
DEADLINE = START + dt.timedelta(seconds=12600)
TAIL_END = DEADLINE - dt.timedelta(minutes=20)
PY = '/Users/vycdev/eyeloop/venv/bin/python'
L = [98,102,117,101,136,123,118,119,113]
ABC = 'abcdefghijklmnopqrstuvwxyz '
EYE_SHA = '92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text())
def write(p, x):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    q=p.with_suffix(p.suffix+'.tmp'); q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n'); os.replace(q,p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p); return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p), bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def event(n,x):
    R.mkdir(parents=True,exist_ok=True)
    with (R/(n+'.jsonl')).open('a') as f: f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage):
    e=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    event('CLOCK1228',dict(stage=stage,charged_awake_seconds=e,method='All UTC elapsed charged; owner-declared nonsleeping Mac'))
    assert e<12600, 'HARD_AWAKE_LIMIT'
    return e
def disk(stage,launch=True):
    f=shutil.disk_usage(ROOT).free;event('DISK1228',dict(stage=stage,free_bytes=f))
    assert not launch or f>=6*1024**3,'BELOW_6_GiB'
    return f
def defs(p,names,ns):
    nodes=[x for x in ast.parse(Path(p).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
def pattern(row):
    seen={}; return [seen.setdefault(x,len(seen)) for x in row]
def setup():
    for p in ('tmp','cache','books','inputs','answers','outputs','logs'): (G/p).mkdir(parents=True,exist_ok=True)
    R.mkdir(parents=True,exist_ok=True)
def checkpoint(label):
    clock('checkpoint:'+label);disk('checkpoint')
    paths=[str(x.relative_to(ROOT)) for x in (ROOT/'scripts').glob('m110_1228_*')]+[str(R.relative_to(ROOT))]
    paths += [str(p.relative_to(ROOT)) for p in [ROOT/'notes/MARATHON110_20261109.md',ROOT/'notes/pending/step1228_IDEAS_ROWS.md'] if p.exists()]
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0: return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','MARATHON110 step1228: '+label],check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0: return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
def pushed(name):
    p=R/(name+'.json')
    assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes()
def run(cmd,label,cap=None,not_after=TAIL_END):
    clock(label);disk('before:'+label);tick=time.monotonic();last=tick;reason='EXIT'
    log=G/'logs'/f'{label}.log'
    with log.open('w') as f:
        p=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy())
        event('CHILDREN1228',dict(action='launch',pid=p.pid,label=label,cmd=cmd))
        try:
            while p.poll() is None:
                time.sleep(1);now=time.monotonic()
                if now-last>=30:
                    free=disk('running:'+label,False);last=now
                    if free<3*1024**3: reason='BELOW_3_GiB';p.terminate();break
                if (cap is not None and now-tick>cap) or dt.datetime.now(dt.timezone.utc)>=not_after:
                    reason='TIME_LIMIT';p.terminate();break
            try: code=p.wait(timeout=5)
            except subprocess.TimeoutExpired: p.kill();code=p.wait();reason+=':OWN_KILL'
        finally:
            if p.poll() is None: p.kill();p.wait()
    rec=dict(code=code,seconds=time.monotonic()-tick,reason=reason,log=pin(log))
    event('CHILDREN1228',dict(action='reaped',pid=p.pid,label=label,**rec));return rec
if __name__=='__main__': setup();checkpoint(sys.argv[1])
