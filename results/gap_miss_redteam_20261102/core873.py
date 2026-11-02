"""Step873 clean-room implementation, written before legacy machine consultation.

No Eye bodies. Only the four expressly allowed committed receipts are inputs.
The SB3L public text sampler is reused; no inherited encoder or observer is used.
"""
import os, sys, json, time, datetime, hashlib, random, itertools, collections, ctypes as C
from pathlib import Path
D=Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
START='2026-11-02T02:22:49+00:00'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
L=[98,102,117,101,136,123,118,119,113]; OFF=[sum(L[:i]) for i in range(9)]
CUT=[0,24,24,2,5,5,9,20,20]
def read(p): return json.loads(Path(p).read_text())
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def write(p,x): Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seed(*x): return int.from_bytes(hashlib.sha256(canon([873,*x]).encode()).digest()[:8],'little')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-datetime.datetime.fromisoformat(START)).total_seconds()
 r=dict(stage=stage,utc=now.isoformat(),awake_s=elapsed,**kw)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(r)+'\n')
 print(canon(r),flush=True)
 assert elapsed<10800,'three-hour hard cap'
 return r
class UF:
 def __init__(self,n): self.p=list(range(n))
 def find(self,x):
  while x!=self.p[x]: self.p[x]=self.p[self.p[x]]; x=self.p[x]
  return x
 def join(self,a,b):
  a,b=self.find(a),self.find(b)
  if a!=b:self.p[b]=a
 def groups(self):
  d=collections.defaultdict(list)
  for x in range(len(self.p)):d[self.find(x)].append(x)
  return list(d.values())
def independent_bank(n,A,rng):
 # Uniform independent subsets of a labelled cycle: positive circular slack
 # composition and uniform origin, with each subset represented A times.
 spare=n-2*A
 bars=sorted(rng.sample(range(spare+A-1),A-1)) if A>1 else []
 counts=[b-a-1 for a,b in zip([-1]+bars,bars+[spare+A-1])]
 x=rng.randrange(n); B=[]
 for q in counts:B.append(x);x=(x+2+q)%n
 return B
def key(trial,A,n=83,depth=3):
 r=random.Random(seed('key',trial,A,n,depth)); B=independent_bank(n,A,r)
 Y=[x for x in range(n) if x not in B]; Xs=sorted(B)[:min(14,len(B))]; Ys=Y[:min(13,len(Y))]
 P=[]
 for a in range(A):
  p=list(range(n))
  for pool in (Xs,Ys):
   z=r.sample(pool,min(6,len(pool)//2*2))
   for x,y in zip(z[::2],z[1::2]):p[x],p[y]=p[y],p[x]
  P.append(p)
 deck=list(range(n));r.shuffle(deck)
 return dict(A=A,n=n,depth=depth,B=B,P=P,D=deck,start=0)
def lawful(k):
 n=k['n'];B=set(k['B']);A=k['A']
 return len(B)==A and not any((x+1)%n in B for x in B) and k['depth']>=3 and all(sorted(p)==list(range(n)) and all((p[x] in B)==(x in B) for x in range(n)) for p in k['P'])
def encode(pt,k,trace=False):
 n=k['n'];A=k['A'];depth=k['depth'];out=[];traces=[]
 for text in pt:
  d=k['D'][:];q=[];ct=[];history=[]
  for a in text:
   shift=(k['start']+sum(x+1 for x in q))%A
   ct.append(d[k['B'][(a+shift)%A]])
   old=q.pop(0) if len(q)==depth else None
   p=k['P'][old] if old is not None else list(range(n))
   U=[(p[x]+1)%n for x in range(n)]
   if trace:history.append(U)
   d=[d[x] for x in U];q.append(a)
  out.append(ct);traces.append(history)
 return (out,traces) if trace else out
def source(trial,index):
 # The permitted source868 helper imports its housekeeping helper transitively.
 # Rebind all output/temp/cache locations to this task; it reads public books.
 sys.path.insert(0,str(ROOT/'results/marathon50_20261102'))
 import source868
 source868.G=G
 if source868.LIB is None:
  source868.LIB=C.CDLL(str(ROOT/'results/marathon50_20261102/generated/source868.dylib'))
  source868.LIB.sample759.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_uint64,C.c_void_p]
 os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 s=source868.generate(trial,index)
 assert not s['reject_no24']
 return s
def gaps(ct):return [sum(sum(a==b for a,b in zip(s,s[g:])) for s in ct) for g in range(2,13)]
def returns(ct):
 lag=[0]*64; forks=[]
 for i,j in itertools.combinations(range(9),2):
  f=next((t for t,(a,b) in enumerate(zip(ct[i],ct[j])) if a!=b),min(len(ct[i]),len(ct[j])))
  forks.append((i,j,f))
  for g in range(1,65):
   if f+g<min(len(ct[i]),len(ct[j])):lag[g-1]+=ct[i][f+g]==ct[j][f+g]
 bins=[sum(lag[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 return lag,bins,sum(lag[:32])
LIB=None
def detect(ct):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'native873.dylib'));LIB.detect.argtypes=[C.c_void_p,C.c_void_p];LIB.detect.restype=C.c_int
 flat=(C.c_int*1027)(*(x for s in ct for x in s));z=LIB.detect(flat,None);buf=(C.c_int*(z*5))()
 assert LIB.detect(flat,buf)==z
 return [list(buf[5*i:5*i+5]) for i in range(z)]
def merge(windows):
 by=collections.defaultdict(list)
 for i,j,delta,s,t in windows:by[i,j,delta].append((s,t))
 ans=[]
 for (i,j,delta),spans in sorted(by.items()):
  cur=None
  for s,t in sorted(spans):
   if cur is not None and s<cur[1]:cur[1]=max(cur[1],t)
   else:
    if cur is not None:ans.append([i,j,delta,*cur])
    cur=[s,t]
  if cur is not None:ans.append([i,j,delta,*cur])
 return ans
def closures(windows):
 # Exact uncapped simple body cycles, canonical least body and orientation.
 adj=collections.defaultdict(list)
 for idx,(i,j,d,s,t) in enumerate(windows):
  adj[i].append((j,d,s,t,idx));adj[j].append((i,-d,s+d,t+d,idx))
 total=0
 def walk(start,cur,offset,lo,hi,seen,edges,first):
  nonlocal total
  for v,d,s,t,idx in adj[cur]:
   if idx in edges:continue
   a=max(lo,s-offset);b=min(hi,t-offset)
   if a>=b:continue
   newoff=offset+d
   if v==start:
    if len(edges)>=1 and newoff==0 and (len(edges)==1 and first<idx or len(edges)>1 and first<idx):total+=1
   elif v>start and v not in seen and len(edges)<7:
    walk(start,v,newoff,a,b,seen|{v},edges|{idx},first if first>=0 else idx)
 for start in range(9):walk(start,start,0,0,L[start],{start},set(),-1)
 return total
def structure(ct,w):
 u=UF(1027)
 for i,j,d,s,t in w:
  for x in range(s,t):u.join(OFF[i]+x,OFF[j]+x+d)
 groups=[g for g in u.groups() if len(g)>1];sizes=[len(g) for g in groups]
 return dict(R=sum(sizes),J=len(sizes),largest=max(sizes,default=0),hist=dict(collections.Counter(sizes)))
def algebra(ct,w):
 maps=[dict(zip(ct[i][s:t],ct[j][s+d:t+d])) for i,j,d,s,t in w]
 nc=0
 special={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 for p,q in itertools.combinations(range(len(w)),2):
  known=lambda z:(z[0],z[1],z[3],z[3]+z[2],z[4]-z[3]) in special
  if known(w[p]) and known(w[q]):continue
  a,b=maps[p],maps[q]
  nc+=sum(b.get(a[x])!=a.get(b[x]) for x in a.keys()&b.keys() if a[x] in b and b[x] in a)
 tri=0;fail=0;adj=collections.defaultdict(list)
 for z,m in zip(w,maps):
  i,j,d,s,t=z;adj[i].append((j,d,s,t,m));adj[j].append((i,-d,s+d,t+d,{v:k for k,v in m.items()}))
 for i in range(9):
  for j,d,s,t,a in adj[i]:
   for k,e,u,v,b in adj[j]:
    if k==i:continue
    for end,f,x,y,c in adj[k]:
     if end!=i or d+e+f:continue
     lo=max(s,u-d,x-d-e);hi=min(t,v-d,y-d-e)
     if lo>=hi:continue
     vals=set(ct[i][lo:hi]);bad=sum(c[b[a[z]]]!=z for z in vals);fail+=bad
     if not bad:tri=max(tri,len(vals))
 return nc,tri,fail
def metrics(ct):
 w=detect(ct);mw=merge(w);lag,bins,S2=returns(ct);st=structure(ct,w);nc,tri,fail=algebra(ct,w)
 cl=closures(w);clm=closures(mw);M=len(mw)
 base=not any(a==b for s in ct for a,b in zip(s,s[1:])) and 45<=S2<=95 and bins[0]<=6 and bins[1]>=8 and 327<=st['R']<=399 and 100<=st['J']<=122
 MF=M>=12 and clm>=7 and nc>=119 and tri>=25 and fail==0
 cm=base and MF
 late=45<=S2<=95 and bins[0]<=6 and bins[1]>=8 and bins[2]<=24 and bins[3]>=28 and bins[4]<=24
 return dict(gaps=gaps(ct),S2=S2,bins=bins,**st,M=M,passages=len(w),closures=cl,closures_m=clm,noncommuting=nc,triangle=tri,triangle_fail=fail,CMm5=cm and st['largest']<=5,LATE5=late,windows=w)
