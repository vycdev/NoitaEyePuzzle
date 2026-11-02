"""Second observer: occurrence-distance detector, BFS and oriented cycle count.

Same published definitions, separately written traversal/counting implementations.
"""
from common872 import *
from metrics872 import detect

def cycle_count(edges,limit=None):
 adjacency=[[]for _ in L]
 for e,(a,b,shift,left,right)in enumerate(edges):
  adjacency[a].append((b,shift,left,right,2*e));adjacency[b].append((a,-shift,left+shift,right+shift,2*e+1))
 count=0;stopped=False
 def visit(root,at,shift,left,right,used,path):
  nonlocal count,stopped
  for b,delta,s,t,e in adjacency[at]:
   if stopped:return
   if path and e==(path[-1]^1):continue
   lower,upper=max(left,s-shift),min(right,t-shift)
   if lower>=upper:continue
   if b==root:
    if len(path)+1<=8 and shift+delta==0 and path and path[0]<(e^1):
     count+=1
     if limit is not None and count==limit:stopped=True
   elif b>root and b not in used and len(path)+1<8:visit(root,b,shift+delta,lower,upper,used|{b},path+[e])
 for root in range(9):
  visit(root,root,0,-10000,10000,{root},[])
  if stopped:break
 return count,not stopped

def recount(S):
 H=detect(S,True);adj=[set()for _ in range(1027)]
 for h in H:
  a,b=OFF[h['i']]+h['s'],OFF[h['j']]+h['u']
  for t in range(h['n']):adj[a+t].add(b+t);adj[b+t].add(a+t)
 seen=set();ss=[]
 for a in range(1027):
  if a in seen:continue
  q=[a];seen.add(a);size=0
  while q:
   p=q.pop();size+=1
   for b in adj[p]-seen:seen.add(b);q.append(b)
  if size>1:ss.append(size)
 short=[0]*11;lags=[0]*64;doubles=0
 for row in S:
  for i,x in enumerate(row):
   for j in range(i+1,min(len(row),i+13)):
    if x==row[j]:
     if j-i==1:doubles+=1
     else:short[j-i-2]+=1
 for a in range(8):
  for b in range(a+1,9):
   opening=0
   while opening<min(len(S[a]),len(S[b]))and S[a][opening]==S[b][opening]:opening+=1
   for t in range(opening+1,min(opening+65,len(S[a]),len(S[b]))):
    if S[a][t]==S[b][t]:lags[t-opening-1]+=1
 bins=[sum(lags[:4]),sum(lags[4:8]),sum(lags[8:16]),sum(lags[16:32]),sum(lags[32:64])]
 raw=[(h['i'],h['j'],h['d'],h['s'],h['t'])for h in H]
 merged=[]
 for group in sorted({e[:3]for e in raw}):
  ranges=sorted((e[3],e[4])for e in raw if e[:3]==group)
  while ranges:
   s,t=ranges.pop(0)
   while ranges and ranges[0][0]<t:
    _,r=ranges.pop(0);t=max(t,r)
   merged.append((*group,s,t))
 closures,exact=cycle_count(raw);cm,exm=cycle_count(merged)
 known={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 maps=[{x:y for x,y in enumerate(h['f'])if y>=0}for h in H];nc=0
 for i in range(len(H)):
  for j in range(i):
   if all((h['i'],h['j'],h['s'],h['u'],h['n'])in known for h in [H[i],H[j]]):continue
   f,g=maps[i],maps[j]
   domain=set(f)&set(g)
   for x in domain:
    if f[x]in g and g[x]in f:nc+=g[f[x]]!=f[g[x]]
 arcs=[]
 for h,f in zip(H,maps):arcs.extend([(h['i'],h['j'],h['d'],h['s'],h['t'],f),(h['j'],h['i'],-h['d'],h['u'],h['v'],{v:k for k,v in f.items()})])
 ta=tb=0
 by=[[]for _ in L]
 for a in arcs:by[a[0]].append(a)
 for a in range(9):
  for _,b,d,s,t,f in by[a]:
   for _,c,e,u,v,g in by[b]:
    if c==a:continue
    for _,end,z,p,q,k in by[c]:
     if end!=a or d+e+z:continue
     left,right=max(s,u-d,p-d-e),min(t,v-d,q-d-e)
     if left>=right:continue
     outcomes=[k[g[f[x]]]==x for x in set(S[a][left:right])];wrong=outcomes.count(False);tb+=wrong
     if not wrong:ta=max(ta,len(outcomes))
 s2=sum(lags[:32]);r=sum(ss);j=len(ss);largest=max(ss,default=0)
 mf=len(merged)>=12 and cm>=7 and nc>=119 and ta>=25 and tb==0
 corner=mf and not doubles and 45<=s2<=95 and bins[0]<=6 and bins[1]>=8 and 327<=r<=399 and 100<=j<=122 and largest<=5
 late=45<=s2<=95 and bins[0]<=6 and bins[1]>=8 and bins[2]<=24 and bins[3]>=28 and bins[4]<=24
 joint=not doubles and 2<=short[0]<=8 and 18<=short[2]<=34 and 55<=closures<=83 and exact
 return dict(gap_counts=short,closures=closures,closures_exact=exact,closures_m=cm,closures_m_exact=exm,R=r,J=j,M=len(merged),largest=largest,component_sizes=sorted(ss),passages=len(H),S2=s2,lag=lags,bins=bins,Omega=sum(short[1::2])/sum(short)if sum(short)else None,doubles=doubles,noncommuting=nc,triangle_agreements=ta,triangle_failures=tb,CMm5=bool(corner),LATE5=bool(late),primary_joint=bool(joint)),H

def check(S,r,H):
 v,hh=recount(S)
 assert v==r,[(k,r[k],v[k])for k in r if r[k]!=v[k]]
 assert hh==H,'independent maximal windows differ'
 return len(r)
