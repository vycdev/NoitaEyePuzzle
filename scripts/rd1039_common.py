"""Step 1039 task-local puzzle I/O. Importing reads no puzzle input."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/root_domain_1039_20261105'
G = R/'generated'
for d in ['tmp','cache','inputs','outputs','answers','books','tables']:
    (G/d).mkdir(parents=True, exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),
                  PYTHONDONTWRITEBYTECODE='1')
import json, hashlib, datetime as dt, time, subprocess, random, itertools, functools, collections, ast, re, resource, math
START = dt.datetime.fromisoformat('2026-11-05T00:24:27+00:00')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
LANE1 = ROOT.with_name('NoitaEyePuzzle')
LANE3 = ROOT.with_name('NoitaEyePuzzle-lane3')
L = [98,102,117,101,136,123,118,119,113]
SHAPE = [24,24,24,5,9,5,20,20,20]
ALPH = 'abcdefghijklmnopqrstuvwxyz '
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p); return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))
def append(p,x):
    with Path(p).open('a') as f: f.write(canon(x)+'\n')
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,
             conservative_charged_machine_seconds=elapsed,worker_limit=2,**kw)
    append(R/'CLOCK1039.jsonl',row);print(canon(row),flush=True)
    assert elapsed<14400,'four-hour awake cap'
    return row
def definitions(path,names,ctx):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ctx)
def packet(ct,cr,a=27,n=83,wide=False,q=None,domains=None,cap=30):
    return dict(ct=ct,cr=cr,a=a,n=n,cap=cap,limit=1000000,en=0,arm=0,seed=1039010000,
                q=q if q is not None else [-1]*n,
                domains=domains if domains is not None else [list(range(a)),list(range(a)),list(range(a)) if wide else [0],list(range(n-a)) if wide else [0]])
def encode(p):
    z=[p['n'],p['a'],len(p['ct']),p['cap'],p['limit'],p['en'],p['arm'],p['seed'],0]
    for d in p['domains']: z.extend([len(d),*d])
    z+=p['q']
    for c,r in zip(p['ct'],p['cr']):z.extend([len(c),len(r),*c,*r])
    return ' '.join(map(str,z))+'\n'
def batch(name,packets,engine='roots',brute=False,mutant=None):
    ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl'
    assert not ip.exists() and not op.exists(),name
    ip.write_text(''.join(encode(p) for p in packets))
    cmd=[str(G/engine)]
    if engine=='roots':cmd+=[str(G/f'tables/A4_N{packets[0]["n"]}_A{packets[0]["a"]}.actions')]
    elif engine=='pinned_roots':cmd+=[str(G/f'tables/A4_N{packets[0]["n"]}_A{packets[0]["a"]}.actions'),'-']
    elif engine=='physical':cmd+=['brute' if brute else 'root']
    if mutant:cmd.append(mutant)
    before=resource.getrusage(resource.RUSAGE_CHILDREN);t=time.monotonic()
    with ip.open() as fi,op.open('w') as fo:
        subprocess.run(cmd,stdin=fi,stdout=fo,check=True,timeout=sum(p['cap'] for p in packets)+30)
    out=[json.loads(s) for s in op.read_text().splitlines()];assert len(out)==len(packets)
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    rec=dict(name=name,engine=engine,brute=brute,mutant=mutant,packets=len(packets),input=pin(ip),output=pin(op),
             wall_seconds=time.monotonic()-t,cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime)
    append(G/'CALLS1039.jsonl',rec)
    return out,rec
