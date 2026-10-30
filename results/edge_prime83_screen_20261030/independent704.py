"""Separate graph/BFS, event-vector, rational-flatness and cycle oracle."""
from common704 import *
from fractions import Fraction

def independent_returns(S):
 evidence=[];firsts=[];runs=[]
 for j in range(len(S)):
  for i in range(j):
   different=[t for t,(x,y) in enumerate(zip(S[i],S[j])) if x!=y]
   v=[]
   if different and different[0]>0:
    d=different[0];v=[S[i][t]==S[j][t] for t in range(d+1,min(d+65,len(S[i]),len(S[j])))]
   evidence.append(v);firsts.append(next((k for k,x in enumerate(v) if x),None))
   runs.extend(len(list(g)) for value,g in itertools.groupby(v) if value)
 lc=[sum(k<len(v) and v[k] for v in evidence) for k in range(64)];opp=[sum(k<len(v) for v in evidence) for k in range(64)]
 fc=[sum(x==k for x in firsts) for k in range(64)];risk=[sum(k<len(v) and (f is None or k<=f) for v,f in zip(evidence,firsts)) for k in range(64)]
 return dict(lag_counts=lc,opportunities=opp,first_counts=fc,risk_counts=risk,run13=max(runs,default=0)>=13,Lmax=max(runs,default=0))

def independent_graph(S,H):
 adj=collections.defaultdict(set)
 for h in H:
  for a,b in zip(range(h['start'],h['end']),range(h['other_start'],h['other_end'])):
   u=(h['i'],a);v=(h['j'],b);adj[u].add(v);adj[v].add(u)
 unseen=set(adj);sizes=[]
 while unseen:
  todo=[unseen.pop()];n=0
  while todo:
   x=todo.pop();n+=1
   for y in adj[x]:
    if y in unseen:unseen.remove(y);todo.append(y)
  sizes.append(n)
 hist=collections.Counter(sizes);hist[1]=sum(map(len,S))-sum(sizes)
 if not hist[1]:del hist[1]
 return dict(R=sum(sizes),J=len(sizes),M=sum(sizes)-len(sizes),component_histogram={str(k):v for k,v in sorted(hist.items())})

def independent_flats(S,H):
 masks=[set(range(n)) for n in OPEN[:len(S)]];both=[v.copy() for v in masks]
 for h in H:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):both[i]|=set(range(start,start+h['length']))
 z={}
 for name,mask in [('flatness',[set() for _ in S]),('b',masks),('bc',both)]:
  histogram=[sum(x==label and t not in mask[i] for i,s in enumerate(S) for t,x in enumerate(s)) for label in range(83)];n=sum(histogram)
  z[name]=float(sum((Fraction(c)-Fraction(n,83))**2/Fraction(n,83) for c in histogram)) if n else None
 return z

def independent_structure(S,H):
 # Directed edges with intervals in their own source coordinate.
 maps=[dict(h['arrows']) for h in H];nc=0
 excluded={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 flags=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) in excluded for h in H]
 for i in range(len(H)):
  for j in range(i):
   if flags[i] and flags[j]:continue
   for a in range(83):
    f,g=maps[i],maps[j]
    if a in f and a in g and g[a] in f and f[a] in g:nc+=f[g[a]]!=g[f[a]]
 edges=[];by=collections.defaultdict(list)
 for index,h in enumerate(H):
  edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],maps[index],2*index),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{b:a for a,b in maps[index].items()},2*index+1)])
 for e in edges:by[e[0]].append(e)
 best=bad=0
 for e in edges:
  for f in by[e[1]]:
   if f[1]==e[0]:continue
   for g in by[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]:continue
    sites=[t for t in range(e[2],e[3]) if f[2]<=t+e[4]<f[3] and g[2]<=t+e[4]+f[4]<g[3]]
    labels={S[e[0]][t] for t in sites};fail=sum(g[5][f[5][e[5][a]]]!=a for a in labels);bad+=fail
    if not fail:best=max(best,len(labels))
 count=0;nodes=0;capped=False
 # Explicit stack of whole paths; independent interval intersection from scratch.
 for root in range(len(S)):
  stack=[([e],{root,e[1]}) for e in reversed(by[root]) if e[1]>root]
  while stack:
   path,used=stack.pop();nodes+=1
   if nodes>20000000:capped=True;break
   at=path[-1][1]
   for e in by[at]:
    if e[6]==(path[-1][6]^1):continue
    p=path+[e];offset=0;lower=-10**9;upper=10**9
    for z in p:lower=max(lower,z[2]-offset);upper=min(upper,z[3]-offset);offset+=z[4]
    if lower>=upper:continue
    if e[1]==root:
     if len(p)<=8 and offset==0 and p[0][6]<(e[6]^1):count+=1
    elif len(p)<8 and e[1]>root and e[1] not in used:stack.append((p,used|{e[1]}))
    if count>=69:break
   if count>=69:break
  if count>=69 or capped:break
 return dict(passages=len(H),extras=sum(not x for x in flags),closures=count,closure_status='UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_conflicts=bad)

def verify_row(p,r):
 for oracle in (independent_returns,):
  for k,v in oracle(p['S']).items():assert r[k]==v,(p['trial'],p['id'],k,r[k],v)
 for oracle in (independent_graph,independent_flats,independent_structure):
  for k,v in oracle(p['S'],p['H']).items():assert r[k]==v,(p['trial'],p['id'],k,r[k],v)
 assert r['M']==r['R']-r['J'];hits={f:r[f]>=n and (f!='closures' or r['closure_status']!='UNKNOWN') and (f!='triangle_agreements' or not r['triangle_conflicts']) for f,n in FLOORS.items()};assert hits==r['hits']
 joint=all(hits.values()) and not r['triangle_conflicts'];corner=joint and not r['doubles'] and r['S2'] in range(45,96) and sum(r['lag_counts'][:4])*144<=6*sum(r['opportunities'][:4]) and sum(r['lag_counts'][4:8])*144>=8*sum(r['opportunities'][4:8]);Q=r['R']>=363 and r['J']>=111 and r['M']>=252
 assert (joint,corner,Q,Q and corner)==(r['joint'],r['corner'],r['Q'],r['E'])
