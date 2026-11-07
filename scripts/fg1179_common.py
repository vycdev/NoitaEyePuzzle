"""NAMEPROP puzzle research utilities. Import never reads the Eye packet."""
import os,sys
sys.dont_write_bytecode=True
sys.set_int_max_str_digits(500000)
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/fg1179';R=ROOT/'results/formgate_1179_20261107'
for p in (G,R,*[G/s for s in ('tmp','cache','books','inputs','answers','outputs','logs','pinned')]):p.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,random,re,subprocess,time
PY='/Users/vycdev/eyeloop/venv/bin/python';START=dt.datetime.fromisoformat('2026-11-07T16:58:55+00:00');DEADLINE=START+dt.timedelta(seconds=12600)
L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz ';ALIGN=[54,57,60,50,52,54,56,58,60];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
OPEN=[24,24,24,5,9,5,20,20,20]
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5
TREE=[(i,j,fork(i,j)) for i,j in itertools.combinations(range(9),2)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals())
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);x=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),**kw)
 with (R/'CLOCK1179.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True);assert now<DEADLINE;return x


def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
