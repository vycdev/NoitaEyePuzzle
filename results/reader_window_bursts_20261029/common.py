import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[v]='1'
import datetime as dt,hashlib,json,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
GEN=OUT/'generated'
def save(n,x): (OUT/n).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(n): return json.loads((OUT/n).read_text())
def pin(p):
 p=Path(p); b=p.read_bytes(); return {'path':str(p.relative_to(ROOT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc); start=dt.datetime(2026,10,29,21,46,39,tzinfo=dt.timezone.utc)
 anchor=read('START.json'); elapsed=max((now-start).total_seconds(),time.monotonic()-anchor['monotonic']+anchor['elapsed_at_anchor'])
 r={'stage':stage,'utc':now.isoformat(),'charged_seconds':elapsed,'remaining_seconds':12600-elapsed}
 with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(r)+'\n')
 print(json.dumps(r),flush=True)
 if elapsed>=12600: raise RuntimeError('12600-second task limit')
 return r
def ci(k,n):
 from scipy.stats import beta
 return {'hits':k,'n':n,'rate':k/n,'exact95':[0 if not k else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]}
