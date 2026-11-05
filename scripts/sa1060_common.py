"""Task-owned Noita short-rule experiment administration."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/short_anneal2_1060_20261105';G=R/'generated'
for d in ['tmp','cache','books','inputs','answers','outputs','models']:(G/d).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import json,hashlib,datetime,time,subprocess,random,re,math,itertools,collections,ast
START=datetime.datetime.fromisoformat('2026-11-05T07:53:50+00:00')
RULES=['T1','H2','H3','B3','L1','B2'];L=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20];ABC={27:'abcdefghijklmnopqrstuvwxyz '}
L3=ROOT.with_name('NoitaEyePuzzle-lane3')
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):return dict(path=str(p),sha256=sha(p),bytes=Path(p).stat().st_size)
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with(R/'CLOCK1060.jsonl').open('a')as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True);assert elapsed<12600,'210 awake minutes';return row
def charge(stage,seconds):
 p=R/'MACHINE1060.jsonl';prior=sum(json.loads(s)['seconds']for s in p.read_text().splitlines())if p.exists()else 0
 with p.open('a')as f:f.write(json.dumps(dict(stage=stage,seconds=seconds,total_seconds=prior+seconds))+'\n')
 assert prior+seconds<12000,'200 conservatively charged machine minutes'
def lcp(a,b):
 for i,(x,y)in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def target_lcp(i,j):return 24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8]and j in [4,6,7,8]else 5
