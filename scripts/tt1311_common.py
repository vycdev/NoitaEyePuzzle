"""TIETRIM1311 task-local runtime; historical generated inputs are read-only."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, ctypes, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/tt1311'
R = ROOT/'results/tietrim_1311_20261111'
START = dt.datetime.fromisoformat('2026-11-11T08:29:28+00:00')
for p in (G/'tmp',G/'cache',G/'books',G/'answers',G/'plants',R): p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
L = [98,102,117,101,136,123,118,119,113]
N, A = 83, 27
READERS = [3*a for a in range(A)]
OFF = [sum(L[:b]) for b in range(9)]
CELLS = [(b,t) for b,n in enumerate(L) for t in range(n)]
NAMES = ['E1','W1','E2','W2','E3','W3','E4','W4','E5']
NODES = [(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
LAWS = ['L1249','W4','W8','C0nd']
def read(p): return json.loads(Path(p).read_text())
def write(p,x): Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x): write(R/(n+'.json'),x)
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc); elapsed=(now-START).total_seconds()
    x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,free_bytes=shutil.disk_usage(ROOT).free,**kw)
    with (R/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(x)+'\n')
    print(stage,round(elapsed,3),kw,flush=True)
    assert elapsed<9000,'2.5_HOUR_CAP'
    assert x['free_bytes']>=6*2**30,'DISK_BELOW_6_GIB'
    return x
def pin(p):
    p=Path(p); b=p.read_bytes(); rel=str(p.relative_to(ROOT))
    return dict(path=rel,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def defs(path,names,ns):
    s=Path(path).read_text(); nodes=[x for x in ast.parse(s).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def inverse(p):
    out=[0]*len(p)
    for a,b in enumerate(p):out[b]=a
    return out
def compose(p,q):return [p[q[i]] for i in range(len(p))]
# Execute only the frozen pure definitions in this task-owned module.
exec(compile((ROOT/'scripts/eg1279_priors.py').read_text(),'eg1279_priors.py','exec'))
PAIRS=[(i,j,opening(i,j)) for i in range(9) for j in range(i+1,9)]
DEDUP=[min(v for v in PAIRS if v[2]==d) for d in (2,5,9,20,24)]
def eye():
    x=read(ROOT/'data/derived/messages.json')['messages']
    return [x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
def primary(ct):return sum(ct[i][t]==ct[j][t] for i,j,l in DEDUP for t in range(l,l+16))
def adjacent(ct):
    # Exact1277 full columns: distinct (clock,glyph), with branch multiplicity collapsed.
    return [dict(position=t,glyph=g,left_bodies=[i for i,row in enumerate(ct) if t<len(row) and row[t]==g],right_bodies=[i for i,row in enumerate(ct) if t+1<len(row) and row[t+1]==g]) for t in range(max(map(len,ct))-1) for g in sorted({row[t] for row in ct if t<len(row)} & {row[t+1] for row in ct if t+1<len(row)})]
class Hit(ctypes.Structure):
    _fields_=[(k,ctypes.c_int) for k in ('i','j','s','t','u','v','d','n','rich','literal')]+[('f',ctypes.c_int*83)]
def discover(ct):
    lib=ctypes.CDLL(str(G/'detect.dylib'));fn=lib.discover
    fn.argtypes=[ctypes.POINTER(ctypes.c_int),ctypes.POINTER(Hit),ctypes.c_int];fn.restype=ctypes.c_int
    out=(Hit*10000)(); flat=(ctypes.c_int*sum(L))(*sum(ct,[]));nn=fn(flat,out,10000);assert nn>=0
    return [dict(i=h.i,s=h.s,j=h.j,t=h.u,n=h.n,offset=h.d,rich=h.rich,literal=h.literal) for h in out[:nn]]
class Union:
    def __init__(self,n):self.p=list(range(n))
    def find(self,x):
        while self.p[x]!=x:self.p[x]=self.p[self.p[x]];x=self.p[x]
        return x
    def join(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.p[max(a,b)]=min(a,b)
def partition(lens,edges):
    off=[sum(lens[:b]) for b in range(len(lens))];u=Union(sum(lens))
    for a,b in edges:u.join(off[a[0]]+a[1],off[b[0]]+b[1])
    groups=collections.defaultdict(list)
    for b,n in enumerate(lens):
        for t in range(n):groups[u.find(off[b]+t)].append([b,t])
    return list(groups.values())
def geometry():return read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')
