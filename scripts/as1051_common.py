"""Serial synthetic A4 puzzle study; all writes belong to step 1051."""
import os, sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/a4_short_naming_1051_20261105';G=R/'generated'
for d in ['', 'tmp','cache','inputs','outputs','answers','books','tables']:(G/d).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import json,hashlib,datetime as dt,time,subprocess,random,re,math,collections,itertools,ast,functools,ctypes as C,shutil,select
START=dt.datetime.fromisoformat('2026-11-05T04:51:13+00:00')
L=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20];SHAPE=[24,24,0,0,0,0,0,0,0]
ABC={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
PY='/Users/vycdev/eyeloop/venv/bin/python'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):return dict(path=str(p),sha256=sha(p),bytes=Path(p).stat().st_size)
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);m=(now-START).total_seconds()/60
 z=dict(stage=stage,utc=now.isoformat(),awake_minutes=m,charged_machine_minutes=m,**kw)
 with (R/'CLOCK1051.jsonl').open('a')as f:f.write(canon(z)+'\n')
 print(canon(z),flush=True);assert m<190,'190-minute total cap';return m
def locate(rel):
 p=Path(rel)
 if p.is_file():return p
 if '/results/'in str(p):p=Path(str(p).split('/results/',1)[1]);p=Path('results')/p
 for b in [ROOT,*[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]]:
  q=b/p
  if q.is_file():return q
 raise FileNotFoundError(rel)
def definitions(path,names,ns):
 t=ast.parse(Path(path).read_text());nodes=[n for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
 assert {n.name for n in nodes}==set(names),(path,names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
NS=dict(itertools=itertools,functools=functools)
definitions(ROOT/'scripts/rt1023_common.py',{'readers','action','physical','grade'},NS)
physical=NS['physical'];action=NS['action'];grade=NS['grade']
definitions(ROOT/'scripts/rt1023_sources.py',{'lcp','target_lcp'},NS)
lcp=NS['lcp'];target_lcp=NS['target_lcp']
def default(ct,cr,A=27,N=83,cap=300):return dict(n=N,a=A,ct=ct,cr=cr,cap=cap,limit=1,en=0,variant=0,seed=1051500000,profile=0,domains=[list(range(A)),list(range(A)),[0],[0]],q=[-1]*N)
definitions(ROOT/'scripts/hy1019_common.py',{'packet995','encode995'},globals())
def signature(rows):return {(tuple(h['keyword']),tuple(h['q']))for h in rows if h['type']=='witness'}
