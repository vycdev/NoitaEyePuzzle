"""Task-owned serial Noita puzzle experiments; no Eye payload read on import."""
from pathlib import Path
import os, sys, json, hashlib, datetime as dt, time, subprocess, re, random, itertools, ast, collections, functools, math, shutil
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/marathon78_1038_20261105'
G = R/'generated'
START = dt.datetime.fromisoformat('2026-11-05T00:01:14+00:00')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
for d in ['tmp','cache','inputs','outputs','answers','books','tables']:
    (G/d).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
L=[98,102,117,101,136,123,118,119,113]
SHAPE=[24,24,24,5,9,5,20,20,20]
ALPH='abcdefghijklmnopqrstuvwxyz '
OLD=ROOT/'results/marathon77_1032_20261104'
OG=OLD/'generated'
LANE2=ROOT.with_name('NoitaEyePuzzle-lane2')
LANE3=ROOT.with_name('NoitaEyePuzzle-lane3')
H19=LANE3/'results/hybrid_naming_1019_20261104'
H13=LANE3/'results/language_naming_1013_20261104'
KEPT=['PAIREJECT','GUSSET','PAIRDIFF','RUNSUM']
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def pin(p):
    p=Path(p);return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);m=(now-START).total_seconds()/60
    row=dict(stage=stage,utc=now.isoformat(),charged_minutes=m,**kw)
    with (R/'CLOCK1038.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    assert m<200,'200 charged-machine-minute budget (all UTC time conservatively charged)'
    return row
def definitions(path,names,ctx):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ctx)
def packet(ct,cr,a=27,n=83,cap=30,q=None,word=None,seed=1038010000,arm=0,en=0,limit=1000000):
    return dict(ct=ct,cr=cr,a=a,n=n,cap=cap,limit=limit,en=en,q=q if q is not None else [-1]*n,domains=[[v]for v in word]if word is not None else[list(range(a)),list(range(a)),[0],[0]],seed=seed,arm=arm)
def encode(p):
    z=[p['n'],p['a'],len(p['ct']),p['cap'],p['limit'],p['en'],p['arm'],p['seed'],0]
    for d in p['domains']:z.extend([len(d),*d])
    z+=p['q']
    for c,r in zip(p['ct'],p['cr']):z.extend([len(c),len(r),*c,*r])
    return ' '.join(map(str,z))+'\n'
def tablepath(model,n=83,a=27,mutant=None):return G/f'tables/{model}_N{n}_A{a}_{mutant or "normal"}.actions'
def batch(name,model,packets,independent=False,brute=False,mutant=None,timeout_seconds=None):
    ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl'
    assert not ip.exists() and not op.exists(),name
    ip.write_text(''.join(encode(p)for p in packets))
    n,a=packets[0]['n'],packets[0]['a'];tab=tablepath(model,n,a,mutant)
    physicaltab=tab if mutant else G/f'tables/PHYSICAL_{model}_N{n}_A{a}.actions'
    cmd=[str(G/'physical_checker'),model,'brute'if brute else'root',str(physicaltab)]if independent else[str(G/'root_engine'),str(tab),'-']
    t=time.monotonic();timed_out=False
    with ip.open()as fi,op.open('w')as fo:
        try:subprocess.run(cmd,stdin=fi,stdout=fo,check=True,timeout=timeout_seconds if timeout_seconds is not None else sum(p['cap']for p in packets)+30)
        except subprocess.TimeoutExpired:
            if timeout_seconds is None:raise
            timed_out=True
    out=[]
    for s in op.read_text().splitlines():
        try:out.append(json.loads(s))
        except ValueError:assert timed_out
    assert len(out)==len(packets)or timed_out
    rec=dict(name=name,model=model,packets=len(packets),returned_packets=len(out),timed_out=timed_out,independent=independent,brute=brute,mutant=mutant,input=pin(ip),output=pin(op),table=pin(physicaltab if independent else tab),wall_seconds=time.monotonic()-t)
    with (G/'CALLS1038.jsonl').open('a')as f:f.write(json.dumps(rec)+'\n')
    return out,rec
