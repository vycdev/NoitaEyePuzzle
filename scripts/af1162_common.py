"""Owned Marathon98 puzzle bookkeeping. Import never accesses Eye bytes."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/af1162'
R = ROOT/'results/affname2_1162_20261107'
for p in (G,R,G/'tmp',G/'cache',G/'books',G/'inputs',G/'answers',G/'outputs',G/'pinned'):
    p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, copy, datetime as dt, functools, hashlib, itertools, json, math, random, re, subprocess, time
sys.set_int_max_str_digits(500000)
START=dt.datetime.fromisoformat('2026-11-07T02:48:22+00:00')
DEADLINE=START+dt.timedelta(seconds=12600)
PY='/Users/vycdev/eyeloop/venv/bin/python'
L=[98,102,117,101,136,123,118,119,113]
ABC='abcdefghijklmnopqrstuvwxyz '
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
OPEN=[24,24,24,5,9,5,20,20,20]
ALIGN=[54,57,60,50,52,54,56,58,60]
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5
TREE=[(i,j,fork(i,j)) for i,j in itertools.combinations(range(9),2)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
    p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals())
def clock(stage,**extra):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,awake_measure='Every elapsed second charged on owner-declared nonsleeping Mac',hard_cap=12600,numerical_workers_max=2,threads_per_worker=1,**extra)
    with (R/'CLOCK1162.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in row.items() if k!='own_processes'}),flush=True)
    assert now<DEADLINE,'HARD_AWAKE_LIMIT'
    return elapsed
def checkpoint(label):
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('af1162_*')]
    paths += [str(R.relative_to(ROOT)),'notes/AFFNAME2_20261107.md','notes/pending/step1162_IDEAS_ROWS.md']
    paths=[p for p in paths if (ROOT/p).exists()]
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','AFFNAME2 step1162: '+label],check=True)
    for attempt in range(20):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
    raise RuntimeError('Concurrent delivery failed after20retries')

def child(script,args,cap,tag,memory=6*1024**3,monitor=None):
    """Foreground supervisor; own child is reaped before retry or fallback."""
    attempts=[]
    default=read(R/'MONITOR1162.json').get('selected','libproc') if (R/'MONITOR1162.json').exists() else 'libproc'
    modes=[monitor] if monitor else [default,default,'self_report']
    for attempt,mode in enumerate(modes):
        tick=time.monotonic();receipt=G/'outputs'/f'{tag}_{attempt}_monitor.json'
        cmd=[PY,str(ROOT/'scripts/af1162_limit.py'),str(cap),str(receipt),str(ROOT/script),*map(str,args)]
        log=G/'outputs'/f'{tag}_{attempt}.log'
        env=dict(os.environ,AF1162_MEMORY=str(memory),AF1162_MONITOR=mode)
        with log.open('w') as f:
            run=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
        r=read(receipt) if receipt.exists() else dict(monitor=mode,reason='SUPERVISOR_ERROR',returncode=run.returncode,reaped=True)
        row=dict(tag=tag,attempt=attempt,command=cmd,wall_seconds=time.monotonic()-tick,cap_seconds=cap,returncode=run.returncode,monitor_receipt=r,log=pin(log))
        with (R/'CHILDREN1162.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
        attempts.append(row)
        if r.get('reason')!='MONITOR_FAULT':break
    return dict(row,attempts=len(attempts))
