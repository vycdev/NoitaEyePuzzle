"""866's fenced SB3L and787's settled SB3L, using copied868 sampler."""
from common871 import *
import sb871 as SB
PLANS={}
def plan(machine):
 if machine in PLANS:return PLANS[machine]
 if machine=='I_ARC':
  SB.PLAN=None;p=SB.plan();PLANS[machine]=p;return p
 edges=[]
 for group in read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['passage_only']['classes']:
  ps=[OFF[x['body']]+x['position']for x in group];edges.extend((ps[0],q)for q in ps[1:])
 for i,j,f in TREE:edges.extend((OFF[i]+t,OFF[j]+t)for t in range(f))
 base=[tuple(x)for x in read(ROOT/'results/eye_return_ties_20261030/SITES.json')['all_sites']if x[2]-FORK[tuple(x[:2])]<=32]
 def closure(sites):
  u=UF()
  for a,b in edges:u.union(a,b)
  for i,j,t in sites:u.union(OFF[i]+t,OFF[j]+t)
  return u
 def early(u):return {(i,j,t)for i,j,f in TREE for t in range(f+1,min(f+5,L[i],L[j]))if u.root(OFF[i]+t)==u.root(OFF[j]+t)}
 def feasible(u):
  for i,j,f in TREE:
   if u.root(OFF[i]+f)==u.root(OFF[j]+f):return False
   for s in range(f+1,min(L[i],L[j])-23):
    if all(u.root(OFF[i]+t)==u.root(OFF[j]+t)for t in range(s,s+24)):return False
  return True
 baseline_early=early(closure(base));anchors=[h for h in base if h[2]-FORK[h[:2]]>=4]
 wanted=sorted({(i,j,t)for i,j,s in anchors for t in range(max(FORK[i,j]+1,s-3),s+1)})
 selected=[];loss=[];fenced=[]
 for h in anchors+[x for x in wanted if x not in anchors]:
  u=closure(selected+[h])
  if not feasible(u):loss.append(h);continue
  if h not in anchors and early(u)-baseline_early:fenced.append(h);continue
  selected.append(h)
 groups=closure(selected).components();ids=[0]*1027
 for k,g in enumerate(groups):
  for q in g:ids[q]=k
 neq=sorted({tuple(sorted((ids[OFF[i]+f],ids[OFF[j]+f])))for i,j,f in TREE})
 windows=sorted({(i,j,s)for i,j,t in selected for s in range(max(FORK[i,j]+1,t-23),min(t,min(L[i],L[j])-24)+1)})
 clauses=[[ids[OFF[i]+s+k]if q==0 else ids[OFF[j]+s+k]for k in range(24)for q in [0,1]]for i,j,s in windows]
 p=dict(ids=ids,groups=groups,neq=neq,clauses=clauses,sites=selected,loss=loss,fenced=fenced,edges=edges)
 PLANS[machine]=p;return p
def generate(trial,index,machine):
 SB.PLAN=plan(machine);s=SB.generate(trial,index);s['generator_inputs']=['conditioned SB3L anchor'];s['anchor_variant']='settled3_unfenced'if machine=='I_ARC'else'no_back_F4_fenced';return s
