"""Step747: owned definitions. Synthetic input only; all clocks charge UTC elapsed."""
import sys
sys.dont_write_bytecode=True
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import pathlib,json,datetime,time,hashlib,collections,statistics,math,itertools
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated'
START=datetime.datetime.fromisoformat('2026-10-30T21:02:02+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
L=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];OFF=[sum(L[:i]) for i in range(9)]
MAIN=['K0','R_6_3','IRREG_R6_3'];MACHINES=MAIN+['R_8_0','UP_SUM3','FRAME_PRODUCT_c32']
DIALS=[0,16,32,64,128,200];FLOORS=dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25)
LABELS=['FAILED_CONTROL','INCOMPLETE','CONSTRUCTION_LIMITED','INSTRUMENT_WEAK','UNPOWERED','NEITHER_REACHES','K0_FAVOURED','CONTEXT_FAVOURED','NULL_REACHES','BOTH_REACH','MIXED']
EYE_BINS=[4/144,11/144,17/288,34/576,17/1152]
def load(p):return json.loads(pathlib.Path(p).read_text())
def save(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def stream(p):
 with pathlib.Path(p).open() as f:
  for l in f:
   if l.strip():yield json.loads(l)
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def objsha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()
def pin(p):return dict(path=str(pathlib.Path(p).relative_to(ROOT)),bytes=pathlib.Path(p).stat().st_size,sha256=sha(p))
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);e=(now-START).total_seconds();x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=e,remaining_seconds=14400-e)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True)
 if e>14400-(0 if delivery else 1500):raise TimeoutError('delivery reserve')
 return 14400-e-(0 if delivery else 1500)
def env():
 e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='747000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));return e
def balanced(base,n):
 en=[t for t in range(base,base+4*n+30) if t%9<3];fi=[t for t in range(base,base+4*n+30) if t%9>=3]
 return [t for ab in zip(en[:n//2],fi[:n//2]) for t in ab]
def fork(i,j):
 groups=[(range(9),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)]
 return max(n for a,n in groups if i in a and j in a)
class UF:
 def __init__(self,n=1027):self.p=list(range(n))
 def root(self,x):
  while self.p[x]!=x:self.p[x]=self.p[self.p[x]];x=self.p[x]
  return x
 def join(self,a,b):
  a,b=self.root(a),self.root(b)
  if a!=b:self.p[max(a,b)]=min(a,b)
 def groups(self):
  d=collections.defaultdict(list)
  for x in range(len(self.p)):d[self.root(x)].append(x)
  return list(d.values())
def edges(passages):return [(OFF[h['i']]+h['start']+k,OFF[h['j']]+h['other_start']+k) for h in passages for k in range(h['length'])]
def graph(es,opening=False):
 u=UF()
 if opening:
  for i,j in itertools.combinations(range(9),2):
   for t in range(fork(i,j)):u.join(OFF[i]+t,OFF[j]+t)
 for a,b in es:u.join(a,b)
 return u
def shape(es):
 g=[x for x in graph(es).groups() if len(x)>1];sizes=sorted(map(len,g));R=sum(sizes);J=len(sizes)
 return dict(R=R,J=J,M=R-J,sizes=sizes,histogram=dict(sorted(collections.Counter(sizes).items())))
def qs(v):
 v=sorted(x for x in v if x is not None)
 if not v:return dict(n=0,median=None,q025=None,q975=None)
 q=lambda p:v[max(0,min(len(v)-1,math.ceil(p*len(v))-1))]
 return dict(n=len(v),median=statistics.median(v),q025=q(.025),q975=q(.975),min=v[0],max=v[-1])
def cp(k,n):
 from scipy.stats import beta
 return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def exact(plus,minus):
 from scipy.stats import binom
 return float(binom.sf(plus-1,plus+minus,.5)) if plus+minus else 1.
def paired(a,b,f='CM'):
 aa={r['trial']:r for r in a};bb={r['trial']:r for r in b};ts=sorted(aa.keys()&bb.keys());c=[0]*4
 for t in ts:c[2*bool(aa[t][f])+bool(bb[t][f])]+=1
 return dict(n=len(ts),counts_00_01_10_11=c,p=exact(c[2],c[1]))
def delta(a,b,f):
 aa={r['trial']:r for r in a};bb={r['trial']:r for r in b};d=[aa[t][f]-bb[t][f] for t in sorted(aa.keys()&bb.keys())]
 return dict(**qs(d),positive=sum(x>0 for x in d),negative=sum(x<0 for x in d),p=exact(sum(x>0 for x in d),sum(x<0 for x in d)))
