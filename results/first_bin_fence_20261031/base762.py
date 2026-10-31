"""Step 762 paths, clock and unchanged pinned step 759 imports."""
import sys,pathlib,datetime,time,json,hashlib,collections,itertools,statistics,math,os
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';OLD=ROOT/'results/map_corner_redteam_20261031'
sys.path.insert(0,str(OLD))
import run759 as R
import source759 as S
import stages759 as W
import decision759 as V759
import validate759 as Q759
import numpy as np
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1',EDIT_NAMESPACE='762000000')
from scipy.stats import beta,binom
from functools import lru_cache
canon=R.canon;digest=R.digest;read=R.read;rows=R.rows;L=R.L;OFF=R.OFF;FLOORS=R.FLOORS
START=datetime.datetime(2026,10,31,5,17,45,tzinfo=datetime.timezone.utc)
def save(name,obj):
 p=D/name;p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),**kw)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(v)+'\n')
 print(canon(v),flush=True);assert v['awake_seconds']<12600;return v
@lru_cache(None)
def interval(k,n):return tuple(V759.interval(k,n))
def event(v):return dict(count=int(sum(v)),n=len(v),exact95=list(interval(int(sum(v)),len(v))))
describe=V759.describe
@lru_cache(None)
def tail(w,l):return float(binom.sf(w-1,w+l,.5)) if w+l else 1.
def paired(x,y):
 c=[0]*4
 for a,b in zip(x,y):c[2*bool(a)+bool(b)]+=1
 return dict(n=len(x),cells_00_01_10_11=c,n10=c[2],n01=c[1],p_R=tail(c[2],c[1]),p_K=tail(c[1],c[2]),discordant_share_exact95=list(interval(c[2],c[2]+c[1])) if c[2]+c[1] else [0.,1.])
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def seal(s):
 save('CONTROL_LEDGER.json',s);(D/'CONTROL_LEDGER.sha256').write_text(sha(D/'CONTROL_LEDGER.json')+'\n')
def state():
 assert sha(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip();return read(D/'CONTROL_LEDGER.json')
