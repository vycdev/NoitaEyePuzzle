"""Serial, task-owned Noita puzzle research; no Eye payload imported."""
from pathlib import Path
import os,sys,json,hashlib,datetime as dt,time,subprocess,re,random,itertools,ast,collections,functools
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'results/marathon77_1032_20261104'; G=R/'generated'
START=dt.datetime.fromisoformat('2026-11-04T22:14:39+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
for d in ['tmp','cache','inputs','outputs','answers','books','models']:(G/d).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
L=[98,102,117,101,136,123,118,119,113]; SHAPE=[24,24,24,5,9,5,20,20,20]
ALPH={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
H3=ROOT.with_name('NoitaEyePuzzle-lane3'); H19=H3/'results/hybrid_naming_1019_20261104'; H13=H3/'results/language_naming_1013_20261104'
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def pin(p):
 p=Path(p);return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))if p.exists()else dict(path=str(p),missing=True)
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);m=(now-START).total_seconds()/60
 row=dict(stage=stage,utc=now.isoformat(),charged_minutes=m,**kw)
 with (R/'CLOCK1032.jsonl').open('a')as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True);assert m<210,'210 machine-minute ceiling';return row

def definitions(path,names,ctx):
 tree=ast.parse(Path(path).read_text());nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ctx)
