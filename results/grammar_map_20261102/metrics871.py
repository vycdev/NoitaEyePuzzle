"""787 definitions, task-local direct implementation; no actual Eye loader."""
from common871 import *
class Hit(C.Structure):_fields_=[(x,C.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
LIB=None
def detect(S,independent=False):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'observe871.dylib'))
  for name in ['discover784','recount868']:getattr(LIB,name).argtypes=[C.POINTER(C.c_int),C.POINTER(Hit),C.c_int]
 xs=(C.c_int*1027)(*sum(S,[]));capacity=256
 while True:
  hs=(Hit*capacity)();n=getattr(LIB,'recount868'if independent else'discover784')(xs,hs,capacity)
  if n>=0:break
  capacity*=2
 return [dict(i=h.i,j=h.j,s=h.s,t=h.t,u=h.u,v=h.v,d=h.d,n=h.n,f=list(h.f))for h in hs[:n]]
def merged(H):
 by=collections.defaultdict(list)
 for h in H:by[h['i'],h['j'],h['d']].append((h['s'],h['t']))
 result=[]
 for(i,j,d),wins in sorted(by.items()):
  cur=None
  for s,t in sorted(wins):
   if cur is not None and s<cur[1]:cur[1]=max(cur[1],t)
   else:
    if cur is not None:result.append((i,j,d,*cur))
    cur=[s,t]
  if cur is not None:result.append((i,j,d,*cur))
 return result
def cycles(windows,cap=None):
 adj=collections.defaultdict(list)
 for e,(i,j,d,s,t)in enumerate(windows):adj[i].append((j,d,s,t,2*e));adj[j].append((i,-d,s+d,t+d,2*e+1))
 found=set()
 for root in range(9):
  stack=[(root,0,-10000,10000,(root,),())]
  while stack:
   at,d,lo,hi,bodies,edges=stack.pop()
   for b,dd,s,t,e in adj[at]:
    if edges and e==(edges[-1]^1):continue
    l,h=max(lo,s-d),min(hi,t-d)
    if l>=h:continue
    seq=edges+(e,)
    if b==root and len(seq)<=8 and d+dd==0:
     rev=tuple(x^1 for x in reversed(seq));found.add(min(seq,rev))
     if cap is not None and len(found)>=cap:return cap,False
    elif b>root and b not in bodies and len(seq)<8:stack.append((b,d+dd,l,h,bodies+(b,),seq))
 return len(found),True
def algebra(S,H):
 special={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 known=lambda h:(h['i'],h['j'],h['s'],h['u'],h['n'])in special
 nc=0
 for a,b in itertools.combinations(H,2):
  if known(a)and known(b):continue
  f,g=a['f'],b['f']
  for x in range(83):
   y,z=f[x],g[x]
   if y>=0 and z>=0 and f[z]>=0 and g[y]>=0:nc+=f[z]!=g[y]
 adj=collections.defaultdict(list)
 for h in H:
  f=h['f'];iv=[-1]*83
  for a,b in enumerate(f):
   if b>=0:iv[b]=a
  adj[h['i']].append((h['j'],h['d'],h['s'],h['t'],f));adj[h['j']].append((h['i'],-h['d'],h['u'],h['v'],iv))
 best=bad=0
 for a in range(9):
  for b,d1,s1,t1,f1 in adj[a]:
   for c,d2,s2,t2,f2 in adj[b]:
    if c==a:continue
    for end,d3,s3,t3,f3 in adj[c]:
     if end!=a or d1+d2+d3:continue
     lo=max(s1,s2-d1,s3-d1-d2);hi=min(t1,t2-d1,t3-d1-d2)
     if lo>=hi:continue
     yes=no=0
     for x in set(S[a][lo:hi]):
      if f3[f2[f1[x]]]==x:yes+=1
      else:no+=1
     bad+=no
     if not no:best=max(best,yes)
 return nc,best,bad

def measure(S):
 H=detect(S);u=UF()
 for h in H:
  for k in range(h['n']):u.union(OFF[h['i']]+h['s']+k,OFF[h['j']]+h['u']+k)
 sizes=sorted(len(g)for g in u.components()if len(g)>1)
 gaps=[sum(b[t]==b[t+g]for b in S for t in range(len(b)-g))for g in range(2,13)]
 lag=[0]*64
 for i,j in itertools.combinations(range(9),2):
  f=next((t for t,(a,b)in enumerate(zip(S[i],S[j]))if a!=b),min(L[i],L[j]))
  for g in range(1,65):
   t=f+g
   if t<min(L[i],L[j]):lag[g-1]+=S[i][t]==S[j][t]
 bins=[sum(lag[a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 wins=[(h['i'],h['j'],h['d'],h['s'],h['t'])for h in H];mw=merged(H)
 cl,ex=cycles(wins);cm,em=cycles(mw);nc,ta,tb=algebra(S,H)
 r=dict(gap_counts=gaps,closures=cl,closures_exact=ex,closures_m=cm,closures_m_exact=em,R=sum(sizes),J=len(sizes),M=len(mw),largest=max(sizes,default=0),component_sizes=sizes,passages=len(H),S2=sum(lag[:32]),lag=lag,bins=bins,Omega=sum(gaps[1::2])/sum(gaps)if sum(gaps)else None,doubles=sum(a==b for s in S for a,b in zip(s,s[1:])),noncommuting=nc,triangle_agreements=ta,triangle_failures=tb)
 b=bins;mf=r['M']>=12 and cm>=7 and nc>=119 and ta>=25 and tb==0
 nf=r['doubles']==0 and 45<=r['S2']<=95 and b[0]<=6 and b[1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
 r['CMm5']=mf and nf and r['largest']<=5
 r['LATE5']=45<=r['S2']<=95 and b[0]<=6 and b[1]>=8 and b[2]<=24 and b[3]>=28 and b[4]<=24
 r['primary_joint']=r['doubles']==0 and 2<=gaps[0]<=8 and 18<=gaps[2]<=34 and 55<=cl<=83 and ex
 return r,H
