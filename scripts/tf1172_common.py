"""Owned TOFFCRIB1172 storage, clock, and delivery utilities."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/tf1172'; R=ROOT/'results/toffcrib_1172_20261107'
for p in (G,R,G/'tmp',G/'cache',G/'logs',G/'inputs',G/'outputs',G/'answers',G/'books',G/'tail'):p.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import collections,datetime as dt,hashlib,itertools,json,math,random,re,subprocess,time
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime.fromisoformat('2026-11-07T11:39:12+00:00'); DEADLINE=START+dt.timedelta(hours=3.5)
ABC='abcdefghijklmnopqrstuvwxyz '; L=[98,102,117,101,136,123,118,119,113]; ALIGN=[54,57,60,50,52,54,56,58,60]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);row=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),method='All elapsed seconds on owner-declared nonsleeping Mac',workers=1,**kw)
 with (R/'CLOCK1172.jsonl').open('a') as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True);assert now<DEADLINE;return row
