"""Step951 owned paths, serial numerical accounting, no implicit Eye reader."""
import os,sys,json,time,datetime,hashlib,itertools,math,random,ctypes as C,subprocess,functools,collections,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/deck_naming_961_20261103/T2/name';G=ROOT/'results/deck_naming_961_20261103/generated/t2/name'
START=datetime.datetime.fromisoformat('2026-11-03T04:25:06+00:00')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
for p in [R,G,G/'tmp',G/'cache',G/'books']:p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
L=[98,102,117,101,136,123,118,119,113];RULES=['T1','H2','H3','B3','L1','B2'];ROUTES=list(itertools.permutations(range(6)));ABC='abcdefghijklmnopqrstuvwxyz '
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def used():return sum(json.loads(x)['seconds']for x in(R/'MACHINE.jsonl').read_text().splitlines())if(R/'MACHINE.jsonl').exists()else 0
def clock(stage,**extra):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<12600,'AWAKE_CAP'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,machine_seconds=used(),**extra)
 with(R/'CLOCK.jsonl').open('a')as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True)
def charge(stage,seconds):
 with(R/'MACHINE.jsonl').open('a')as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=used()+seconds))+'\n')
 assert used()<=8400,'140_MACHINE_MINUTE_CAP'
def stage(name,fn):
 clock(name+'_before');t=time.monotonic()
 try:return fn()
 finally:charge(name,time.monotonic()-t);clock(name+'_checkpoint')
def arr(xs):return(C.c_int*len(xs))(*xs)
def split(xs):
 result=[];at=0
 for n in L:result.append(xs[at:at+n]);at+=n
 return result
def key(seed,domain=27):
 rng=random.Random(seed);return[rng.randrange(domain)for _ in range(6)]+[1,0]
def nonaffine(h):
 m=(h[1]-h[0])%83
 return not(m and all(h[x]==(m*x+h[0])%83 for x in range(83)))
FAMILIES=['KM','CT','G5']
def namings(family):
 """Raw parameter price includes aliases. Return distinct non-affine maps + first parameter."""
 seen=set();result=[]
 for a,b in itertools.product(range(27),repeat=2):
  for fill in (range(2)if family=='KM'else[0]):
   if family=='KM':
    prefix=[x for c in[a,b]for x in range(c,83,27)];tail=list(range(83))[::1 if fill==0 else-1];h=list(dict.fromkeys(prefix+tail))
   elif family=='CT':
    columns=list(dict.fromkeys([a,b]+list(range(27))));h=[x for c in columns for x in range(c,83,27)]
   else:
    rank=27*a+b;digit=list(itertools.permutations(range(5)))[rank%120];order=list(itertools.permutations(range(3)))[(rank//120)%6]
    def glyph(x):
     d=[x//25,(x//5)%5,x%5];return tuple(digit[d[j]]for j in order)
    h=sorted(range(83),key=glyph)
   assert sorted(h)==list(range(83))
   if not nonaffine(h)or tuple(h)in seen:continue
   seen.add(tuple(h));result.append(dict(parameter=[a,b,fill],map=h))
 return result
@functools.lru_cache(None)
def routecount(A,r,fixed):
 route=ROUTES[r]
 @functools.lru_cache(None)
 def count(d,low):
  if d==6:return 1
  j=route[d];lower=low+int(d>0 and route[d-1]>j)
  return sum(count(d+1,x)for x in([fixed[j]]if fixed[j]>=0 else range(lower,A))if lower<=x<A)
 return count(0,0)
def words(A,labels,fixed):return sum(routecount(A,r,tuple(fixed))for r,m,o in labels)

from dnam961_common import clock,charge,used
