"""SB3L anchor interventions. Only this conditioned comparator reads sites."""
from common875 import *
from counter875 import tie_bins
import sb875 as SB
BASE=None;ANCHORS=None
CACHE={}
def lagbin(i,j,t):
 d=t-FORK[i,j]
 return 0 if d<=4 else 1 if d<=8 else 2 if d<=16 else 3 if d<=32 else 4 if d<=64 else 5
def counts(sites):
 out=[0]*6
 for i,j,t in sites:out[lagbin(i,j,t)]+=1
 return out
def pairbins(sites):return collections.Counter((i,j,lagbin(i,j,t)) for i,j,t in sites)
def setup():
 global BASE,ANCHORS
 if BASE is not None:return
 p=SB.plan();BASE=p['edges'];ss=read(ROOT/'results/eye_return_ties_20261030/SITES.json')['all_sites'];ANCHORS=[tuple(h) for h in ss if 4<=h[2]-FORK[tuple(h[:2])]<=32]
def relocate(anchors,variant,trial):
 rng=random.Random(seed('relocate',variant,trial));out=[]
 if variant=='REAL':return list(anchors)
 if variant=='NONE':return []
 if variant=='HALF':return sorted(rng.sample(anchors,len(anchors)//2))
 for i,j,f in TREE:
  times=sorted(t for a,b,t in anchors if (a,b)==(i,j));last=min(L[i],L[j]);n=last-f-1
  if not times:continue
  if variant=='SHIFT':
   d=rng.randrange(n);out.extend((i,j,f+1+(t-f-1+d)%n) for t in times)
  elif variant=='BIN':
   for lo,hi in [(1,4),(5,8),(9,16),(17,32),(33,64),(65,1027)]:
    k=sum(lo<=t-f<=hi for t in times);out.extend((i,j,t) for t in rng.sample(list(range(f+lo,min(last,f+hi+1))),k))
  else:raise ValueError(variant)
 return sorted(out)
def verify_relocation(before,after,variant,trial):
 assert len(after)==len(set(after))
 if variant=='NONE':assert not after;return
 if variant=='HALF':assert after==relocate(before,'HALF',trial),'HALF seed mismatch';return
 assert collections.Counter((i,j) for i,j,t in before)==collections.Counter((i,j) for i,j,t in after),'pair changed'
 if variant=='BIN':assert pairbins(before)==pairbins(after),'lag bin changed'
 if variant=='SHIFT':
  for i,j,f in TREE:
   a=sorted(t-f-1 for x,y,t in before if (x,y)==(i,j));b=sorted(t-f-1 for x,y,t in after if (x,y)==(i,j));n=min(L[i],L[j])-f-1
   if a:assert any(sorted((t+d)%n for t in a)==b for d in range(n)),'SHIFT not translation'
def build(variant,trial):
 if variant in CACHE:return CACHE[variant]
 setup();anchors=relocate(ANCHORS,variant,trial);verify_relocation(ANCHORS,anchors,variant,trial)
 def closure(ss):
  u=UF()
  for a,b in BASE:u.union(a,b)
  for i,j,t in ss:u.union(OFF[i]+t,OFF[j]+t)
  return u
 def feasible(u):
  for i,j,f in TREE:
   if u.root(OFF[i]+f)==u.root(OFF[j]+f):return False
   run=0
   for t in range(f+1,min(L[i],L[j])):
    run=run+1 if u.root(OFF[i]+t)==u.root(OFF[j]+t) else 0
    if run>=24:return False
  return True
 wanted=sorted({(i,j,t) for i,j,s in anchors for t in range(max(FORK[i,j]+1,s-3),s+1)})
 selected=[];loss=[]
 for h in anchors+[h for h in wanted if h not in anchors]:
  if feasible(closure(selected+[h])):selected.append(h)
  else:loss.append(h)
 u=closure(selected);groups=u.components();ids=[0]*1027
 for k,g in enumerate(groups):
  for q in g:ids[q]=k
 neq=sorted({tuple(sorted((ids[OFF[i]+f],ids[OFF[j]+f]))) for i,j,f in TREE})
 windows=sorted({(i,j,s) for i,j,t in selected for s in range(max(FORK[i,j]+1,t-23),min(t,min(L[i],L[j])-24)+1)})
 clauses=[[ids[OFF[i]+s+k] if z==0 else ids[OFF[j]+s+k] for k in range(24) for z in [0,1]] for i,j,s in windows]
 # Count equality closure independently of incidental generated letter ties.
 forced=[(i,j,t) for i,j,f in TREE for t in range(f+1,min(L[i],L[j])) if u.root(OFF[i]+t)==u.root(OFF[j]+t)]
 p=dict(ids=ids,groups=groups,neq=neq,clauses=clauses,sites=selected,loss=loss,edges=BASE,anatomy=dict(variant=variant,anchors=len(anchors),anchor_bins=counts(anchors),requested_bins=counts(wanted),selected_bins=counts(selected),loss_bins=counts(loss),forced_bins=counts(forced),anchor_hash=digest(anchors),selection_hash=digest(selected)))
 if variant in ['REAL','NONE']:CACHE[variant]=p
 return p
def generate(variant,trial,index,plan=None):
 p=plan or build(variant,trial);SB.PLAN=p;attempt=0
 while True:
  s=SB.generate(trial+attempt*1000000,index);attempt+=1
  if not s['reject_no24']:break
 s.update(anatomy=p['anatomy'],generator_inputs=['conditioned SB3L anchor','supplied map and openings','return intervention '+variant],attempts=attempt)
 s['anatomy']=dict(s['anatomy'],realized_bins=tie_bins(s['pt']))
 return s
