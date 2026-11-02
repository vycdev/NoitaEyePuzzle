"""Step914 runtime for byte-pinned scientific functions. No Eye input access."""
from __future__ import annotations
import os,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
import datetime,hashlib,json,time,math,statistics,collections
START=datetime.datetime.fromisoformat(json.loads((P/'START.json').read_text())['start_utc'])
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)];OPEN=[24,24,24,5,9,5,20,20,20]
TREE=json.loads((ROOT/'results/grammar_map_20261102/PROTOCOL.json').read_text())['framing']['tree'];FRONTIERS=((0,1,2),(4,6,7,8));BINS=((1,4),(5,8),(9,16),(17,32),(33,64))
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,x):(P/n).write_text(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def machine_seconds():return sum(json.loads(x)['seconds']for x in (G/'machine.jsonl').read_text().splitlines())if(G/'machine.jsonl').exists()else 0.
def charge(stage,t):
 dt=time.monotonic()-t
 with(G/'machine.jsonl').open('a')as f:f.write(canonical(dict(stage=stage,seconds=dt))+'\n')
 return dt
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(utc=now.isoformat(),stage=stage,awake_seconds=(now-START).total_seconds(),machine_seconds=machine_seconds(),**kw)
 with(P/'CLOCK.jsonl').open('a')as f:f.write(canonical(r)+'\n')
 print(canonical(r),flush=True);assert r['awake_seconds']<12600,'3.5h cap';assert r['machine_seconds']<3600,'60m numerical cap';return r
def seed(tag):return int.from_bytes(hashlib.sha256(('914|'+tag).encode()).digest(),'big')
def floor(k,n,m):return max(.02,.5*k/n*({'I_ARC':168,'K_N1':135}[m]/512))
def interval(k,n):
 from scipy.stats import beta
 return [float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.]
def paired(a,b):
 from scipy.stats import binom
 w=sum(x and not y for x,y in zip(a,b));l=sum(y and not x for x,y in zip(a,b));return dict(wins=w,losses=l,p=float(binom.sf(w-1,w+l,.5))if w+l else 1.)
