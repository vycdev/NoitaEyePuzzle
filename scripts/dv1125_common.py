"""Owned step1125 puzzle-research paths, clocks, and persisted child watchdogs."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/dv1125'
R = ROOT/'results/derive_1125_20261106'
for p in [G,R,G/'tmp',G/'cache',G/'inputs',G/'outputs',G/'answers',G/'books']:
    p.mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE','POLARS_MAX_THREADS','RAYON_NUM_THREADS']:
    os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, copy, datetime as dt, hashlib, itertools, json, math, random, re, subprocess, time
START=dt.datetime.fromisoformat('2026-11-06T13:45:36+00:00')
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
L=[98,102,117,101,136,123,118,119,113]
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,workers=1,threads=1,**kw)
    with (R/'CLOCK1125.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
    if elapsed>=12600:raise RuntimeError('HARD_TIME_LIMIT')
    return elapsed
def child(label,args,cap,input_text=None,result_json=True):
    """Build plus solve must fit cap+10. Persist exit and result BEFORE callers inspect."""
    start=time.monotonic();op=G/f'outputs/{label}.stdout';ep=G/f'outputs/{label}.stderr'
    timed=False;code=None
    with op.open('w') as out,ep.open('w') as err:
        try:
            cp=subprocess.run(args,input=input_text,text=True,stdout=out,stderr=err,cwd=ROOT,timeout=max(.01,cap+10))
            code=cp.returncode
        except subprocess.TimeoutExpired:timed=True
    obj=None;parse_error=None
    if not timed and code==0 and result_json:
        try:obj=json.loads(op.read_text())
        except Exception as e:parse_error=repr(e)
    rec=dict(label=label,status='WATCHDOG_CAP' if timed else 'CHILD_ERROR' if code else 'PARSE_ERROR' if parse_error else 'RETURNED',returncode=code,cap=cap,watchdog=cap+10,seconds=time.monotonic()-start,stdout=pin(op),stderr=pin(ep),result=obj,parse_error=parse_error)
    write(G/f'outputs/{label}.child.json',rec)
    return rec
def checkpoint(label):
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('dv1125_*')]
    paths += [str(R.relative_to(ROOT))]
    paths += [p for p in ['notes/DERIVE_20261106.md','notes/pending/step1125_IDEAS_ROWS.md'] if (ROOT/p).exists()]
    subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
    subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','DERIVE1125: '+label],cwd=ROOT,check=True)
    for attempt in range(20):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
        time.sleep(min(attempt+1,5))
    raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
def defs(path,names,ns):
    nodes=[x for x in ast.parse(Path(path).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
