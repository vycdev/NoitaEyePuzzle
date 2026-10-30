"""Owned scientific counters. No imports of historical reducers."""
from common704 import *
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def isae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
def lcp(a,b):
 d=0
 while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
 return d
def fraction_ratio(a,b):return a/b if b else ('INF' if a else None)
def inv(p):
 assert sorted(p)==list(range(len(p)));z=[0]*len(p)
 for i,x in enumerate(p):z[x]=i
 return z

def physical(k,w,decode=False,fault=None):
 """Independent moving inverse-label locations, not direct q lookup."""
 pos=inv(k['deck']);out=[];n=len(pos)
 if k['id'].startswith('EDGE_'):
  A=k['A'];previous=0
  for v in w:
   a=pos[v] if decode else v;assert 0<=a<A;out.append(a if decode else pos.index(a))
   memory=(2*previous)%(2*A-7) if k['id']=='EDGE_FOLD' and A>=4 else previous
   pos=[(p-a-memory-1)%n for p in pos];previous=a
 else:
  inverse=[inv(u) for u in k['actions']];last=None
  for v in w:
   sites=k['read'][:]
   if last is not None and pos[last] in sites:sites[sites.index(pos[last])]=k['spare']
   a=sites.index(pos[v]) if decode else v;assert 0<=a<len(sites)
   c=pos.index(sites[a]);out.append(a if decode else c);pos=[inverse[a][p] for p in pos];last=c
 return out

def physical_verify(p):
 chars=0
 for a,b in zip(p['pt'],p['S']):
  assert physical(p['key'],a)==b,(p['id'],p['trial'],'encode')
  assert physical(p['key'],b,True)==a,(p['id'],p['trial'],'decode');chars+=len(a)
 return chars

def null_verify(q,p):
 P=q['null_receipt']['P'];assert sorted(P)==list(range(83));assert q['null_receipt']['proposals']==2048
 for i,(s,t) in enumerate(zip(p['S'],q['S'])):
  d=max(lcp(s,u) for j,u in enumerate(p['S']) if j!=i)
  assert s[:d+1]==t[:d+1];assert collections.Counter(s)==collections.Counter(t)
  assert all(x!=y for x,y in zip(t,t[1:]))
 for h in p['H']:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert q['S'][i][start:start+h['length']]==[P[x] for x in p['S'][i][start:start+h['length']]]
 assert 1<=min(q['null_receipt']['attempts'])<=max(q['null_receipt']['attempts'])<=100000

def graph(S,H):
 offsets=[0]
 for s in S:offsets.append(offsets[-1]+len(s))
 parent=list(range(offsets[-1]));size=[1]*len(parent)
 def find(x):
  while x!=parent[x]:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for h in H:
  for k in range(h['length']):
   a=find(offsets[h['i']]+h['start']+k);b=find(offsets[h['j']]+h['other_start']+k)
   if a!=b:
    if size[a]<size[b]:a,b=b,a
    parent[b]=a;size[a]+=size[b]
 hist=collections.Counter(size[i] for i in range(len(parent)) if parent[i]==i);R=sum(s*v for s,v in hist.items() if s>1);J=sum(v for s,v in hist.items() if s>1)
 return dict(R=R,J=J,M=R-J,component_histogram={str(k):v for k,v in sorted(hist.items())})

def returns(S,fault=None):
 lc=[0]*64;opp=[0]*64;fc=[0]*64;risk=[0]*64;runs=[];onsets=[]
 pairs=list(itertools.combinations(range(len(S)),2))
 if fault=='wrong_pair':pairs[0]=pairs[1]
 for i,j in pairs:
  a,b=S[i],S[j];d=lcp(a,b);alive=True;run=0;onset=None
  for k in range(64):
   t=d+k+(0 if fault=='lag_order' else 1);valid=0<d<min(len(a),len(b)) and t<min(len(a),len(b))
   hit=valid and a[t]==b[t]
   if valid:opp[k]+=1;lc[k]+=bool(hit);risk[k]+=alive
   if hit:
    if alive:fc[k]+=1;alive=False
    if onset is None and k<32:onset=k+1
    run+=1
   else:
    if run:runs.append(run);run=0
  if run:runs.append(run)
  if onset is not None:onsets.append(onset)
 if fault=='denominator':opp=[36]*64
 counts=[sum(lc[a:b]) for a,b in BINS];op=[sum(opp[a:b]) for a,b in BINS]
 early=fraction_ratio(sum(fc[:4]),sum(risk[:4]));late=fraction_ratio(sum(fc[4:8]),sum(risk[4:8]))
 H=fraction_ratio(late,early) if early is not None and late is not None else None
 return dict(lag_counts=lc,opportunities=opp,first_counts=fc,risk_counts=risk,S2=sum(lc[:32]),E8=fraction_ratio(sum(lc[:8]),sum(lc[:32])),occupancy=[fraction_ratio(c,o) for c,o in zip(counts,op)],H=H,Lmax=max(runs,default=0),run13=any(r>=13 for r in runs),run_lengths=runs,median_onset=statistics.median(onsets) if onsets else None,pairs_with_returns=len(onsets))

def flatness(S,H):
 masks=[set(range(n)) for n in OPEN[:len(S)]];bc=[s.copy() for s in masks]
 for h in H:
  for i,s in ((h['i'],h['start']),(h['j'],h['other_start'])):bc[i].update(range(s,s+h['length']))
 out={}
 for name,mask in [('flatness',[set() for _ in S]),('b',masks),('bc',bc)]:
  c=collections.Counter(x for i,s in enumerate(S) for t,x in enumerate(s) if t not in mask[i]);n=sum(c.values());num=83*sum(x*x for x in c.values())-n*n
  out[name]=num/n if n else None;out[name+'_rational']=[num,n] if n else None
 return out

def structure(S,H,node_cap=20000000):
 maps=[dict(h['arrows']) for h in H];nc=0;adj=collections.defaultdict(list);edges=[]
 for j,g in enumerate(maps):
  for i in range(j):
   f=maps[i]
   if isae(H[i]) and isae(H[j]):continue
   for x in f.keys()&g.keys():
    if g[x] in f and f[x] in g:nc+=f[g[x]]!=g[f[x]]
 for i,h in enumerate(H):
  for e in ((h['i'],h['j'],h['start'],h['end'],h['offset'],maps[i],2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in maps[i].items()},2*i+1)):
   adj[e[0]].append(e);edges.append(e)
 best=conflicts=0
 for a,b,s,t,d,f,code in edges:
  for e in adj[b]:
   if e[1]==a:continue
   for z in adj[e[1]]:
    if z[1]!=a or d+e[4]+z[4]!=0:continue
    lo=max(s,e[2]-d,z[2]-d-e[4]);hi=min(t,e[3]-d,z[3]-d-e[4])
    if lo>=hi:continue
    good=bad=0
    for x in set(S[a][lo:hi]):
     y=z[5][e[5][f[x]]];good+=y==x;bad+=y!=x
    conflicts+=bad
    if not bad:best=max(best,good)
 count=nodes=0;capped=False
 def visit(root,current,used,delta,lo,hi,first,last,depth):
  nonlocal count,nodes,capped
  nodes+=1
  if nodes>node_cap:capped=True;return
  for a,b,s,t,d,f,code in adj[current]:
   if code==(last^1):continue
   lower=max(lo,s-delta);upper=min(hi,t-delta)
   if lower>=upper:continue
   if b==root:
    if depth+1<=8 and delta+d==0 and first<(code^1):
     count+=1
     if count>=69:return
   elif depth+1<8 and b>root and b not in used:visit(root,b,used|{b},delta+d,lower,upper,first,code,depth+1)
   if capped or count>=69:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if capped or count>=69:break
  if capped or count>=69:break
 z=dict(passages=len(H),extras=sum(not isae(h) for h in H),closures=count,closure_status='UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT',closure_nodes=nodes,noncommuting=nc,triangle_agreements=best,triangle_conflicts=conflicts)
 return z

def events(r,fault=None):
 hits={f:r[f]>=n and not(f=='closures' and r['closure_status']=='UNKNOWN') and not(f=='triangle_agreements' and r['triangle_conflicts']) for f,n in FLOORS.items()}
 joint=all(hits.values()) and not r['triangle_conflicts'];oc=r['occupancy'];corner=joint and r['doubles']==0 and 45<=r['S2']<=95 and oc[0] is not None and oc[1] is not None and oc[0]<=6/144 and oc[1]>=8/144
 Q=all(r[f]>=n for f,n in TARGET.items())
 return dict(hits=hits,joint=joint,corner=corner,Q=Q,E=Q if fault=='Q_for_E' else Q and corner)

def score(p,verify=True):
 if p['status']!='SUCCESS':return {k:p[k] for k in ('trial','id','language','book','status','control')}
 S=p['S'];H=p['H']
 if verify:
  assert tuple(map(len,S))==LENGTHS;assert tuple(lcp(a,b) for a,b in itertools.combinations(S,2))==PREFIX
  assert all(type(x)is int and 0<=x<83 for s in S for x in s)
 z={k:p[k] for k in ('trial','id','stage','language','book','status','control')};z.update(graph(S,H));z.update(returns(S));z.update(flatness(S,H));z.update(structure(S,H));z['doubles']=sum(x==y for s in S for x,y in zip(s,s[1:]));z['passage_histogram']=dict(collections.Counter(str(h['length']) for h in H));z.update(events(z));return z
