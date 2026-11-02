"""Task-local 787 observer, copied from 873; exact uncapped closures."""
from common876 import *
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
  LIB=C.CDLL(str(G/'native876.dylib'));LIB.detect.argtypes=[C.c_void_p,C.c_void_p];LIB.detect.restype=C.c_int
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
 return dict(gaps=gaps(ct),lag=lag,S2=S2,bins=bins,**st,M=M,passages=len(w),closures=cl,closures_m=clm,noncommuting=nc,triangle=tri,triangle_fail=fail,CMm5=cm and st['largest']<=5,LATE5=late,windows=w)
