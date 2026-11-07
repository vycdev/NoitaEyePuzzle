"""Owned Marathon98 puzzle bookkeeping. Import never accesses Eye bytes."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/m98_1158'
R = ROOT/'results/marathon98_1158_20261107'
for p in (G,R,G/'tmp',G/'cache',G/'books',G/'inputs',G/'answers',G/'outputs',G/'pinned'):
    p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, copy, datetime as dt, functools, hashlib, itertools, json, math, random, re, subprocess, time
sys.set_int_max_str_digits(500000)
START=dt.datetime.fromisoformat('2026-11-07T01:16:50+00:00')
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
    if stage.endswith('_start'):row['vm_stat']=subprocess.check_output(['vm_stat'],text=True)
    with (R/'CLOCK1158.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in row.items() if k!='vm_stat'}),flush=True)
    assert now<DEADLINE,'HARD_AWAKE_LIMIT'
    return elapsed
def checkpoint(label):
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('m98_1158_*')]
    paths += [str(R.relative_to(ROOT)),'notes/MARATHON98_20261107.md','notes/pending/step1158_IDEAS_ROWS.md']
    paths=[p for p in paths if (ROOT/p).exists()]
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','MARATHON98 step1158: '+label],check=True)
    for attempt in range(20):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
    raise RuntimeError('Concurrent delivery failed after20retries')
def child(script,args,cap,tag):
    """One foreground owned child; no replacement starts before it is reaped."""
    tick=time.monotonic();cmd=[PY,str(ROOT/'scripts/m98_1158_limit.py'),str(cap),str(ROOT/script),*map(str,args)]
    log=G/'outputs'/f'{tag}.log';log.parent.mkdir(parents=True,exist_ok=True)
    with log.open('w') as f:
        try:
            p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=cap+8)
            rc=p.returncode
        except subprocess.TimeoutExpired:rc=124
    row=dict(tag=tag,command=cmd,wall_seconds=time.monotonic()-tick,cap_seconds=cap,memory_cap_bytes=6*1024**3,returncode=rc,reaped=True,log=pin(log))
    with (R/'CHILDREN1158.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    return row
