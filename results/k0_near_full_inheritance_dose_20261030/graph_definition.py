#!/usr/bin/env python3
"""Independent synthetic graph/reducer preflight; no physical packets or Eye data."""
import collections, itertools, json, hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
NAMES=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements')
BASE=(18,13,4,69,119,25)
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def configs():
 yield 'base',BASE
 for i,n in enumerate(NAMES):
  for d in (-1,1):
   t=list(BASE);t[i]+=d;yield n+('_minus' if d<0 else '_plus'),tuple(t)
def reduce(v,t):
 out={}
 for i,n in enumerate(NAMES):
  if n=='closures' and (v['closure_status']=='UNKNOWN' or (v['closure_status']=='AT_LEAST' and v[n]<t[i])): out[n]=None
  else:out[n]=v[n]>=t[i] and (n!='triangle_agreements' or v['triangle_failures']==0)
 return out,False if False in out.values() else None if None in out.values() else True

def count(S,H,cap=70,nodecap=20000000):
 maps=[dict(h['arrows']) for h in H];adj=collections.defaultdict(list);edges=[];offs=collections.defaultdict(set)
 for i,h in enumerate(H):
  f=maps[i];offs[h['i'],h['j']].add(h['offset'])
  for e in ((h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1)):
   adj[e[0]].append(e);edges.append(e)
 def extra(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) not in AE
 nc=sum(f.get(g[a])!=g.get(f[a]) for i,f in enumerate(maps) for j,g in enumerate(maps[:i]) if extra(H[i]) or extra(H[j]) for a in f.keys() & g.keys() if f.get(g[a]) is not None and g.get(f[a]) is not None)
 best=bad=0
 for a,b,s,t,d,f,_ in edges:
  for z in adj[b]:
   if z[1]==a:continue
   for q in adj[z[1]]:
    if q[1]!=a or d+z[4]+q[4]:continue
    lo=max(s,z[2]-d,q[2]-d-z[4]);hi=min(t,z[3]-d,q[3]-d-z[4])
    if lo>=hi:continue
    vals=[q[5][z[5][f[x]]]==x for x in set(S[a][lo:hi])]
    bad+=vals.count(False)
    if all(vals):best=max(best,len(vals))
 witnesses=[];nodes=0;unknown=False
 def walk(root,at,seen,delta,lo,hi,first,last,path):
  nonlocal nodes,unknown
  nodes+=1
  if nodes>nodecap:unknown=True;return
  for e in adj[at]:
   if e[6]==last^1:continue
   l=max(lo,e[2]-delta);r=min(hi,e[3]-delta)
   if l>=r:continue
   if e[1]==root:
    if len(path)+1<=8 and delta+e[4]==0 and first<(e[6]^1):witnesses.append(path+[e[6]])
   elif len(path)+1<8 and e[1]>root and e[1] not in seen:
    walk(root,e[1],seen|{e[1]},delta+e[4],l,r,first,e[6],path+[e[6]])
   if unknown or len(witnesses)>=cap:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],[e[6]])
   if unknown or len(witnesses)>=cap:break
  if unknown or len(witnesses)>=cap:break
 return dict(passages=len(H),extras=sum(map(extra,H)),max_offsets=max(map(len,offs.values()),default=0),closures=len(witnesses),closure_status='UNKNOWN' if unknown else 'AT_LEAST' if len(witnesses)>=cap else 'EXACT',closure_cap=cap,closure_witnesses=witnesses,noncommuting=nc,triangle_agreements=best,triangle_failures=bad)

def edge(i,j,offset=0,f=None,lo=0,hi=2):
 f=f or {0:0,1:1};return dict(i=i,j=j,start=lo,end=hi,other_start=lo+offset,other_end=hi+offset,offset=offset,length=hi-lo,arrows=list(map(list,f.items())))
def run():
 # Graphs with separate parallel-edge bundles: choose(12,2)=66; add 1/3.
 for counts,target in [([12,2,2],68),([12,3],69),([12,3,2],70)]:
  H=[edge(2*i,2*i+1) for i,n in enumerate(counts) for _ in range(n)];S=[[0,1] for _ in range(2*len(counts))]
  v=count(S,H,cap=71);assert (v['closures'],v['closure_status'])==(target,'EXACT')
  if target==70:assert count(S,H)['closure_status']=='AT_LEAST'
 assert count([[0,1]]*2,[edge(0,1)]*2,nodecap=0)['closure_status']=='UNKNOWN'
 # Distinct offsets or nonoverlap prevent closure; opposite maps are inverted.
 assert count([[0,1]]*2,[edge(0,1),edge(0,1,1)])['closures']==0
 assert count([[0,1]*3]*2,[edge(0,1,lo=0,hi=2),edge(0,1,lo=2,hi=4)])['closures']==0
 triangle=[edge(0,1),edge(1,2),edge(0,2),edge(0,2,f={0:1,1:0})]
 v=count([[0,1]]*3,triangle);assert v['triangle_agreements']==2 and v['triangle_failures']>0
 for d in (-1,0,1):
  v=dict(zip(NAMES,[x+d for x in BASE]));v.update(closure_status='EXACT',triangle_failures=0)
  assert all(reduce(v,BASE)[0].values())==(d>=0)
  for _,t in configs():
   h,j=reduce(v,t);assert j==all(h.values())
 v=dict(zip(NAMES,BASE));v.update(closures=69,closure_status='AT_LEAST',triangle_failures=0)
 assert reduce(v,dict(configs())['closures_plus'])[0]['closures'] is None
 v.update(closure_status='UNKNOWN');assert reduce(v,BASE)[0]['closures'] is None
 v.update(closure_status='EXACT',closures=70,triangle_failures=1)
 assert all(not reduce(v,t)[0]['triangle_agreements'] for name,t in configs() if name in ('base','triangle_agreements_minus','triangle_agreements_plus'))
 return {'namespace':368000000,'artificial_only':True,'exact_closures':[68,69,70],'saturation':70,'unknown':True,'offset_and_overlap':True,'triangle_global_veto':True,'score_crossings':True,'at_least_69_does_not_prove_70':True}
if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
