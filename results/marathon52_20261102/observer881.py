"""Task-local observer. Definitions from published prose. One-author rebuild.
Disclosure: counter878's shape/card functions were read for Part B before this
file was written; no old detector/native codec was read before FIRST_OUTPUT.
"""
from common881 import *
class Hit(C.Structure):_fields_=[(x,C.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
LIB=None
def detect(S):
 global LIB
 if LIB is None:LIB=C.CDLL(str(G/'detect881.dylib'));LIB.discover881.argtypes=[C.POINTER(C.c_int),C.POINTER(Hit),C.c_int]
 xs=(C.c_int*1027)(*sum(S,[]));cap=128
 while True:
  hs=(Hit*cap)();n=LIB.discover881(xs,hs,cap)
  if n>=0:break
  cap=max(2*cap,-n)
 return [dict(i=h.i,j=h.j,s=h.s,t=h.t,u=h.u,v=h.v,d=h.d,n=h.n,f=list(h.f))for h in hs[:n]]
def cycles(windows):
 adj=collections.defaultdict(list)
 for k,(a,b,d,s,t)in enumerate(windows):adj[a].append((b,d,s,t,2*k));adj[b].append((a,-d,s+d,t+d,2*k+1))
 found=set()
 for root in range(9):
  stack=[(root,0,-10000,10000,(root,),())]
  while stack:
   at,d,lo,hi,vs,es=stack.pop()
   for b,dd,s,t,e in adj[at]:
    if es and e==(es[-1]^1):continue
    l,h=max(lo,s-d),min(hi,t-d)
    if l>=h:continue
    ee=es+(e,)
    if b==root and len(ee)<=8 and d+dd==0:found.add(min(ee,tuple(x^1 for x in ee[::-1])))
    elif b>root and b not in vs and len(ee)<8:stack.append((b,d+dd,l,h,vs+(b,),ee))
 return len(found)
cycles_python=cycles
CYCLE_LIB=None
def cycles(windows):
 global CYCLE_LIB
 if CYCLE_LIB is None:
  CYCLE_LIB=C.CDLL(str(G/'cycles881.dylib'));CYCLE_LIB.cycles881.argtypes=[C.c_void_p,C.c_int];CYCLE_LIB.cycles881.restype=C.c_uint64
 xs=sum((list(w)for w in windows),[])
 return int(CYCLE_LIB.cycles881((C.c_int*len(xs))(*xs),len(windows)))
def merged(H):
 out=[];by=collections.defaultdict(list)
 for h in H:by[h['i'],h['j'],h['d']].append((h['s'],h['t']))
 for key,xs in sorted(by.items()):
  cur=None
  for s,t in sorted(xs):
   if cur is not None and s<cur[1]:cur[1]=max(t,cur[1])
   else:
    if cur is not None:out.append((*key,*cur))
    cur=[s,t]
  if cur is not None:out.append((*key,*cur))
 return out

def algebra(S,H):
 exceptions={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 known=lambda h:(h['i'],h['j'],h['s'],h['u'],h['n'])in exceptions
 nc=0
 for a,b in itertools.combinations(H,2):
  if known(a)and known(b):continue
  f,g=a['f'],b['f']
  for x in range(83):
   if f[x]>=0 and g[x]>=0 and f[g[x]]>=0 and g[f[x]]>=0:nc+=f[g[x]]!=g[f[x]]
 adj=collections.defaultdict(list)
 for h in H:
  f=h['f'];v=[-1]*83
  for x,y in enumerate(f):
   if y>=0:v[y]=x
  adj[h['i']].append((h['j'],h['d'],h['s'],h['t'],f));adj[h['j']].append((h['i'],-h['d'],h['u'],h['v'],v))
 best=bad=0
 for a in range(9):
  for b,d,s,t,f in adj[a]:
   for c,e,u,v,g in adj[b]:
    if c==a:continue
    for z,h,w,y,k in adj[c]:
     if z!=a or d+e+h:continue
     lo=max(s,u-d,w-d-e);hi=min(t,v-d,y-d-e)
     if lo>=hi:continue
     n=m=0
     for face in set(S[a][lo:hi]):
      if k[g[f[face]]]==face:n+=1
      else:m+=1
     bad+=m
     if not m:best=max(best,n)
 return nc,best,bad

def first_fail(r):
 b=r['bins'];s=r['S2']
 return next((name for name,yes in [('S2<45',s<45),('S2>95',s>95),('bin0>6',b[0]>6),('bin1<8',b[1]<8),('bin2>24',b[2]>24),('bin3<28',b[3]<28),('bin4>24',b[4]>24)]if yes),'PASS')
def measure(S):
 H=detect(S);uf=UF()
 for h in H:
  for k in range(h['n']):uf.union(OFF[h['i']]+h['s']+k,OFF[h['j']]+h['u']+k)
 sizes=sorted(len(c)for c in uf.components()if len(c)>1);gaps=[sum(s[t]==s[t+g]for s in S for t in range(len(s)-g))for g in range(2,13)];lag=[0]*64
 for i,j in itertools.combinations(range(9),2):
  f=next((k for k in range(min(L[i],L[j]))if S[i][k]!=S[j][k]),min(L[i],L[j]))
  for d in range(1,65):
   if f+d<min(L[i],L[j]):lag[d-1]+=S[i][f+d]==S[j][f+d]
 bins=[sum(lag[a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]];mw=merged(H);nc,ta,tb=algebra(S,H)
 r=dict(S2=sum(lag[:32]),bins=bins,lag=lag,gap_counts=gaps,R=sum(sizes),J=len(sizes),M=len(mw),largest=max(sizes,default=0),component_sizes=sizes,passages=len(H),closures=cycles([(h['i'],h['j'],h['d'],h['s'],h['t'])for h in H]),closures_m=cycles(mw),noncommuting=nc,triangle_agreements=ta,triangle_failures=tb,doubles=sum(a==b for s in S for a,b in zip(s,s[1:])))
 r['LATE5']=first_fail(r)=='PASS';r['first_fail']=first_fail(r);r['S2_band']=45<=r['S2']<=95
 r['CMm5']=bool(r['M']>=12 and r['closures_m']>=7 and nc>=119 and ta>=25 and tb==0 and r['doubles']==0 and r['S2_band'] and bins[0]<=6 and bins[1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122 and r['largest']<=5)
 r['JOINT51']=bool(r['LATE5']and 2<=gaps[0]<=8 and 3<=gaps[1]<=15 and 18<=gaps[2]<=34)
 return r,H
