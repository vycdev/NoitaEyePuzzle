"""Separately written push-card decoder and scalar/window recount."""
from core873 import L,OFF,CUT,UF
import itertools,collections
def decode(cipher,k):
 ans=[];n=k['n'];A=k['A']
 for row in cipher:
  locations={label:site for site,label in enumerate(k['D'])};pending=[];plain=[]
  for face in row:
   rotation=(k['start']+sum(v+1 for v in pending))%A
   site=locations[face];reader=k['B'].index(site);a=(reader-rotation)%A;plain.append(a)
   delayed=pending.pop(0) if len(pending)==k['depth'] else None
   # Pull action U=C P; the independent card route pushes by P^-1 C^-1.
   inv=list(range(n)) if delayed is None else [k['P'][delayed].index(x) for x in range(n)]
   locations={label:inv[(pos-1)%n] for label,pos in locations.items()};pending.append(a)
  ans.append(plain)
 return ans
def recount_gaps(ct):
 counts=[0]*11
 for s in ct:
  for t in range(len(s)):
   for d in range(2,13):
    if t+d<len(s) and s[t]==s[t+d]:counts[d-2]+=1
 return counts
def windows(ct):
 out=[]
 # Independent previous-occurrence characterization of a bijective window.
 for i,j in itertools.combinations(range(9),2):
  for d in range(-L[i]+1,L[j]):
   lo=max(CUT[i],CUT[j]-d,0,-d);hi=min(L[i],L[j]-d)
   if hi-lo<24:continue
   left=lo;lastA={};lastB={};prevA={};prevB={};candidates=[]
   for t in range(lo,hi):
    a,b=ct[i][t],ct[j][t+d];newleft=left
    if a in lastA and prevA[a]!=b:newleft=max(newleft,lastA[a]+1)
    if b in lastB and prevB[b]!=a:newleft=max(newleft,lastB[b]+1)
    if newleft>left:candidates.append((left,t));left=newleft
    lastA[a]=t;lastB[b]=t;prevA[a]=b;prevB[b]=a
   candidates.append((left,hi))
   for s,t in candidates:
    a=ct[i][s:t];b=ct[j][s+d:t+d]
    if t-s>=24 and len(a)-len(set(a))>=3 and 4*sum(x==y for x,y in zip(a,b))<=t-s:out.append([i,j,d,s,t])
 return sorted(out)
def recount_all(ct):
 w=windows(ct);adj=collections.defaultdict(set)
 for i,j,d,s,t in w:
  for p in range(s,t):a=OFF[i]+p;b=OFF[j]+p+d;adj[a].add(b);adj[b].add(a)
 unseen=set(adj);sizes=[]
 while unseen:
  todo=[unseen.pop()];size=0
  while todo:
   x=todo.pop();size+=1
   for y in adj[x]:
    if y in unseen:unseen.remove(y);todo.append(y)
  sizes.append(size)
 merged=[]
 for i,j,d in sorted(set(tuple(h[:3]) for h in w)):
  spans=sorted((s,t) for a,b,c,s,t in w if (a,b,c)==(i,j,d));stack=[]
  for s,t in spans:
   if stack and s<stack[-1][1]:stack[-1]=(stack[-1][0],max(t,stack[-1][1]))
   else:stack.append((s,t))
  merged.extend([i,j,d,s,t] for s,t in stack)
 def cycles(es):
  arcs=collections.defaultdict(list)
  for k,(i,j,d,s,t) in enumerate(es):arcs[i].append((j,d,s,t,2*k));arcs[j].append((i,-d,s+d,t+d,2*k+1))
  found=set()
  for root in range(9):
   pending=[(root,0,0,L[root],(root,),())]
   while pending:
    cur,delta,lo,hi,seen,path=pending.pop()
    for j,d,s,t,edge in arcs[cur]:
     if path and edge==(path[-1]^1):continue
     a=max(lo,s-delta);b=min(hi,t-delta)
     if a>=b:continue
     q=path+(edge,)
     if j==root and delta+d==0 and len(q)<=8:found.add(min(q,tuple(e^1 for e in q[::-1])))
     elif j>root and j not in seen and len(q)<8:pending.append((j,delta+d,a,b,seen+(j,),q))
  return len(found)
 lag=[0]*64
 for a in range(9):
  for b in range(a+1,9):
   f=0
   while f<min(len(ct[a]),len(ct[b])) and ct[a][f]==ct[b][f]:f+=1
   for t in range(f+1,min(f+65,len(ct[a]),len(ct[b]))):lag[t-f-1]+=int(ct[a][t]==ct[b][t])
 bins=[sum(lag[:4]),sum(lag[4:8]),sum(lag[8:16]),sum(lag[16:32]),sum(lag[32:64])];S2=sum(lag[:32])
 maps=[{ct[i][x]:ct[j][x+d] for x in range(s,t)} for i,j,d,s,t in w]
 named={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)};nc=0
 for a in range(len(w)):
  for b in range(a+1,len(w)):
   known=lambda e:(e[0],e[1],e[3],e[3]+e[2],e[4]-e[3]) in named
   if known(w[a]) and known(w[b]):continue
   f,g=maps[a],maps[b]
   for x in range(83):
    if x in f and x in g and f[x] in g and g[x] in f:nc+=g[f[x]]!=f[g[x]]
 arcs=collections.defaultdict(list)
 for e,m in zip(w,maps):
  i,j,d,s,t=e;arcs[i].append((j,d,s,t,m));arcs[j].append((i,-d,s+d,t+d,{b:a for a,b in m.items()}))
 triangle=0;bad=0
 for root in range(9):
  for e1 in arcs[root]:
   for e2 in arcs[e1[0]]:
    if e2[0]==root:continue
    for e3 in arcs[e2[0]]:
     if e3[0]!=root or e1[1]+e2[1]+e3[1]!=0:continue
     lo=max(e1[2],e2[2]-e1[1],e3[2]-e1[1]-e2[1]);hi=min(e1[3],e2[3]-e1[1],e3[3]-e1[1]-e2[1])
     if hi<=lo:continue
     failures=0;values=set(ct[root][lo:hi])
     for x in values:
      y=x
      for e in [e1,e2,e3]:y=e[4][y]
      failures+=y!=x
     bad+=failures
     if failures==0:triangle=max(triangle,len(values))
 cm=cycles(merged);largest=max(sizes,default=0);R=sum(sizes);J=len(sizes)
 mf=len(merged)>=12 and cm>=7 and nc>=119 and triangle>=25 and bad==0
 nf=all(ct[i][t]!=ct[i][t+1] for i in range(9) for t in range(L[i]-1)) and 45<=S2<=95 and bins[0]<=6 and bins[1]>=8 and 327<=R<=399 and 100<=J<=122
 return dict(gaps=recount_gaps(ct),S2=S2,bins=bins,R=R,J=J,M=len(merged),largest=largest,hist=dict(collections.Counter(sizes)),passages=len(w),closures=cycles(w),closures_m=cm,noncommuting=nc,triangle=triangle,triangle_fail=bad,CMm5=mf and nf and largest<=5,LATE5=45<=S2<=95 and bins[0]<=6 and bins[1]>=8 and bins[2]<=24 and bins[3]>=28 and bins[4]<=24,windows=w)
