"""Shared declarations, accounting, serialization; no classifier or physical oracle."""
import os,sys,json,hashlib,time,signal,faulthandler,itertools
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[key]='1'
os.environ['TMPDIR']=str(D/'generated/tmp');os.environ['XDG_CACHE_HOME']=str(D/'generated/cache')
faulthandler.enable()
if hasattr(signal,'setitimer'):
 for t in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):signal.setitimer(t,0)
M=Counter()
LIMITS=dict(constructions=150000,labels=12000000,transitions=2000000,pairs=200000,graphs=200000,certificates=2000000,parser=10000000,bytes=128000000)
def pay(k,n=1):
 M[k]+=n
 if M[k]>LIMITS[k]:raise RuntimeError('BINDING_CAP:'+k)
def js(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def put(path,x):
 data=js(x)+'\n';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(data);pay('bytes',len(data.encode()))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mark(s):print('ENTRY851 '+s,flush=True)
def words(a,k):
 for length in range(k+1):
  for w in itertools.product(range(a),repeat=length):pay('constructions');pay('labels',len(w));yield list(w)
def specs():
 # A's Cartesian expansion, independent of literal input list order/copy.
 out=[];ws={2:list(words(2,2)),3:list(words(3,2))}
 perms=list(itertools.permutations(range(2)))
 for i,(p,d,r) in enumerate(itertools.product(itertools.product(perms,repeat=2),itertools.product(range(2),repeat=4),range(2))):
  out.append(dict(id=f'B{i:03d}',family='ALL_Q2_A2',A=2,Q=2,N=7,native=False,reset=r,pi=[list(z) for z in p],delta=[list(d[:2]),list(d[2:])],words=ws[2]))
 for a in (2,3):
  for i,p in enumerate(itertools.permutations(range(a))):out.append(dict(id=f'U{a}_{i}',family=f'ALL_Q1_A{a}',A=a,Q=1,N=7,native=False,reset=0,pi=[list(p)],delta=[[0]*a],words=ws[a]))
 for a in (3,27,30):
  for fam in ('GOOD','BAD','REDUNDANT','FORK'):
   q=3 if fam=='FORK' else 2;p=[list(range(a)) for _ in range(q)]
   if fam in ('GOOD','BAD'):p[1][:2]=[1,0]
   if fam=='FORK':p[0][:3]=[1,0,2];p[1][:3]=[1,2,0];p[2][:3]=[2,0,1]
   if fam=='GOOD':d=[[s^(x>=2) for x in range(a)] for s in range(2)]
   elif fam=='BAD':d=[[int(x==1) for x in range(a)] for s in range(2)]
   elif fam=='REDUNDANT':d=[[x%2 for x in range(a)] for s in range(2)]
   else:d=[[1,2]+[0]*(a-2),[1]*a,[2]*a]
   ww=list(words(3,3)) if a==3 else [[],[0],[1],[2],[1,0,0],[0,1,2,2,1,0]]
   out.append(dict(id=f'{fam}_A{a}',family=fam,A=a,Q=q,N=7 if a==3 else 83,native=a!=3,reset=0,pi=p,delta=d,words=ww))
 return out

_literal=None
def literal_specs():
 # C/B read declarations only. Preflight verifies equality with independent A expansion.
 global _literal
 if _literal is None:
  raw=(D/'INPUT_TABLES.json').read_text();pay('bytes',len(raw.encode()));pay('labels',len(raw));pay('parser',len(raw));_literal=json.loads(raw)
 return _literal

def reach_only(m):
 # Administrative domain-size count: NO composed outputs or decisions computed.
 root=(m['reset'],)*2;todo=[root];seen={root}
 for q,s in todo:
  pay('pairs')
  for a in range(m['A']):
   pay('graphs');b=m['pi'][q][a];v=(m['delta'][q][a],m['delta'][s][b])
   if v not in seen:seen.add(v);todo.append(v)
 return len(seen)
