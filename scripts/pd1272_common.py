"""POSTDIV1272: literal public puzzle counts and supplied-key synthetic checks."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/pd1272'
R = ROOT/'results/postdiv_1272_20261110'
START = dt.datetime.fromisoformat('2026-11-10T19:50:02+00:00')
for p in (G/'tmp', G/'cache', G/'frozen', G/'books', R): p.mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1', PYTHONPYCACHEPREFIX=str(G/'cache'))
L = [98,102,117,101,136,123,118,119,113]
N, A = 83, 27
READERS = [3*a for a in range(A)]
NAMES = ['E1','W1','E2','W2','E3','W3','E4','W4','E5']
OFF = [sum(L[:i]) for i in range(9)]
CELLS = [(b,t) for b,n in enumerate(L) for t in range(n)]
LAWS = ['C0nd','L1249','W4','W8','W16']
def read(p): return json.loads(Path(p).read_text())
def write(p,x): Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p); b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage, **kw):
    now=dt.datetime.now(dt.timezone.utc)
    x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),free_bytes=shutil.disk_usage(ROOT).free,**kw)
    with (R/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(x)+'\n')
    print(stage,round(x['charged_awake_seconds'],3),kw,flush=True)
    assert x['charged_awake_seconds']<9000,'2.5_HOUR_CAP'
    assert x['free_bytes']>=6*2**30,'DISK_BELOW_6_GIB'
    return x
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def inverse(p):
    q=[0]*len(p)
    for i,j in enumerate(p): q[j]=i
    return q
def compose(p,q): return [p[q[i]] for i in range(len(p))]
def key_factory():
    ns=dict(globals())
    for name,ff in [('kc1152_models.py',{'readers','banks'}),('tc2_1165_models.py',{'defect','endpoint','legal','pulls','uniform_key'}),('wd1259_model.py',{'wide_local','wide_legal','wide_key'}),('ws1262_common.py',{'key'})]:
        defs(G/'frozen'/name,ff,ns)
    return ns['key']
def encode(pt,deck,moves,trace=False):
    ct=[]; states=[]
    for row in pt:
        d=deck[:]; out=[]; ss=[d]
        for a in row:
            out.append(d[3*a]); d=[d[x] for x in moves[a]]
            if trace: ss.append(d)
        ct.append(out); states.append(ss)
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    return (ct,states) if trace else ct
def physical(pt,deck,moves):
    pushes=[inverse(u) for u in moves]; out=[]
    for row in pt:
        locations=inverse(deck); obs=[]
        for a in row:
            obs.append(locations.index(3*a)); locations=[pushes[a][s] for s in locations]
        out.append(obs)
    return out
def opening(i,j):
    if i<3: return 24 if j<3 else 2
    if i>=6: return 20
    if i in (4,6,7,8) and j in (4,6,7,8): return 9
    return 5
PAIRS=[(i,j,opening(i,j)) for i in range(9) for j in range(i+1,9)]
# One representative at each internal opening-tree node; choose lexicographically
# first pair in the declared message order, independently of its agreement count.
DEDUP=[min((i,j,l) for i,j,l in PAIRS if l==depth) for depth in (2,5,9,20,24)]
def lcp(a,b):
    return next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def statistic(ct):
    curve=[sum(t+l<min(len(ct[i]),len(ct[j])) and ct[i][t+l]==ct[j][t+l] for i,j,l in DEDUP) for t in range(max(L))]
    return dict(primary=sum(curve[:16]),curve=curve,raw16=sum(ct[i][t]==ct[j][t] for i,j,l in PAIRS for t in range(l,min(l+16,L[i],L[j]))))
