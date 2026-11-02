from __future__ import annotations
import os
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[1]; G=P/'generated'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import datetime,hashlib,json,time,math,statistics,collections
START=datetime.datetime(2026,11,2,12,8,49,tzinfo=datetime.timezone.utc)
L=[98,102,117,101,136,123,118,119,113]; OPEN=[24,24,24,5,9,5,20,20,20]
TREE=json.loads((ROOT/'results/grammar_map_20261102/PROTOCOL.json').read_text())['framing']['tree']
FRONTIERS=((0,1,2),(4,6,7,8)); BINS=((1,4),(5,8),(9,16),(17,32),(33,64))
MACHINE_LEDGER=G/'machine.jsonl'
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,x):
 p=P/n;p.write_text(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def machine_seconds():return sum(json.loads(x)['seconds'] for x in MACHINE_LEDGER.read_text().splitlines()) if MACHINE_LEDGER.exists() else 60.
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc); awake=(now-START).total_seconds()
 r=dict(utc=now.isoformat(),stage=stage,awake_seconds=awake,machine_seconds=machine_seconds(),**kw)
 with (P/'CLOCK.jsonl').open('a')as f:f.write(canonical(r)+'\n')
 print(canonical(r),flush=True)
 if awake>10800:raise RuntimeError('3h awake cap')
 if machine_seconds()>3600:raise RuntimeError('60m machine cap')
 return r
def charge(stage,t):
 dt=time.monotonic()-t
 with MACHINE_LEDGER.open('a')as f:f.write(canonical(dict(stage=stage,seconds=dt))+'\n')
 return dt
def seed(tag):
 assert tag.startswith('901|')
 return int.from_bytes(hashlib.sha256(tag.encode()).digest(),'big')
def floor(k,n,m):return max(.02,.5*k/n*({'I_ARC':168,'K_N1':135}[m]/512))
def interval(k,n):
 from scipy.stats import beta
 return [float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.]
def prop(k,n,j,m):
 from scipy.stats import norm
 p=(k+j)/(n+m);den=math.sqrt(p*(1-p)*(1/n+1/m))
 return float(2*norm.sf(abs(k/n-j/m)/den))if den else 1.
def paired(a,b):
 from scipy.stats import binom
 assert len(a)==len(b)
 w=sum(x and not y for x,y in zip(a,b));l=sum(y and not x for x,y in zip(a,b))
 return dict(wins=w,losses=l,p=float(binom.sf(w-1,w+l,.5))if w+l else 1.)
