"""Pre-text site interventions. All dose decisions use equality closure only."""
from common878 import *
from counter878 import tie_bins
import sb878 as SB
import legacy_sites878 as OLD
import statistics
CELLS=['REAL','BIN_M','RUN_M','PAIR_M','SUM_M']
REAL=None;BASE=None;SUMMARY=None;RUNS=None

def lagbin(i,j,t):
 d=t-FORK[i,j]
 return 0 if d<=4 else 1 if d<=8 else 2 if d<=16 else 3 if d<=32 else 4 if d<=64 else 5

def counts(sites):
 out=[0]*6
 for i,j,t in sites:out[lagbin(i,j,t)]+=1
 return out

NATIVE=None;BASE_INTS=None
class NativeUF:
 def __init__(self,roots,bins,ok):self.p=roots;self.bins=bins;self.ok=ok
 def root(self,a):return self.p[a]
 def components(self):
  d=collections.defaultdict(list)
  for i,r in enumerate(self.p):d[r].append(i)
  return list(d.values())
def closure(ss):
 global NATIVE,BASE_INTS
 if NATIVE is None:
  NATIVE=C.CDLL(str(G/'plan878.dylib'));NATIVE.evaluate878.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_int]+[C.c_void_p]*4
  BASE_INTS=(C.c_int*(2*len(BASE)))(*sum((list(x)for x in BASE),[]))
 sites=(C.c_int*(3*len(ss)))(*sum((list(x)for x in ss),[]));roots=(C.c_int*1027)();result=(C.c_int*7)();forks=(C.c_int*81)(*[FORK.get((i,j),0)for i in range(9)for j in range(9)])
 NATIVE.evaluate878(BASE_INTS,len(BASE),sites,len(ss),(C.c_int*9)(*L),forks,roots,result)
 return NativeUF(list(roots),list(result)[:6],bool(result[6]))
def forced(u):return [(i,j,t)for i,j,f in TREE for t in range(f+1,min(L[i],L[j]))if u.root(OFF[i]+t)==u.root(OFF[j]+t)]
def feasible(u):return u.ok

def runs(ss):
 out=[]
 for i,j in itertools.combinations(range(9),2):
  ts=sorted(t for a,b,t in ss if (a,b)==(i,j));current=[]
  for t in ts:
   if current and t!=current[-1]+1:out.append((i,j,current));current=[]
   current.append(t)
  if current:out.append((i,j,current))
 return out

def setup():
 global REAL,BASE,RUNS,SUMMARY
 if REAL is not None:return
 REAL=OLD.build('REAL',0);BASE=REAL['edges'];RUNS=runs(REAL['sites'])
 # Exactly six numbers: five closure bins and rational mean run length.
 SUMMARY=dict(dose=REAL['anatomy']['forced_bins'][:5],mean_run=sum(len(t)for i,j,t in RUNS)/len(RUNS))

def expand(aa):return sorted({(i,j,t)for i,j,s in aa for t in range(max(FORK[i,j]+1,s-3),s+1)})
def materialize(ss,ordered=None):
 wanted=list(dict.fromkeys(ordered or sorted(set(ss))));closure([])
 NATIVE.materialize878.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_int]+[C.c_void_p]*3
 xs=(C.c_int*(3*len(wanted)))(*sum((list(h)for h in wanted),[]));ok=(C.c_int*len(wanted))();forks=(C.c_int*81)(*[FORK.get((i,j),0)for i in range(9)for j in range(9)])
 NATIVE.materialize878(BASE_INTS,len(BASE),xs,len(wanted),(C.c_int*9)(*L),forks,ok)
 return [h for h,v in zip(wanted,ok)if v],[h for h,v in zip(wanted,ok)if not v]

def plan_from(ss,meta):
 u=closure(ss);groups=u.components();ids=[0]*1027
 for k,g in enumerate(groups):
  for q in g:ids[q]=k
 neq=sorted({tuple(sorted((ids[OFF[i]+f],ids[OFF[j]+f])))for i,j,f in TREE})
 windows=sorted({(i,j,s)for i,j,t in ss for s in range(max(FORK[i,j]+1,t-23),min(t,min(L[i],L[j])-24)+1)})
 clauses=[[ids[OFF[i]+s+k]if z==0 else ids[OFF[j]+s+k]for k in range(24)for z in [0,1]]for i,j,s in windows]
 assert feasible(u)
 return dict(ids=ids,groups=groups,neq=neq,clauses=clauses,sites=ss,loss=meta.get('loss',[]),edges=BASE,anatomy=dict(meta,forced_bins=u.bins,selected_bins=counts(ss),selection_hash=digest(ss),planned_before_text=True,read_ciphertext=False))

def summary_runs(summary,rng):
 """Only summary, generic framing and RNG enter; no REAL object or site array."""
 out=[];mean=summary['mean_run'];length=max(1,round(mean))
 for b,dose in enumerate(summary['dose']):
  lo,hi=[(1,4),(5,8),(9,16),(17,32),(33,64)][b]
  for z in range(math.ceil(dose/length)):
   i,j=rng.choice(list(itertools.combinations(range(9),2)));lag=rng.randint(lo,hi)
   start=FORK[i,j]+lag;n=min(length,min(L[i],L[j])-start,FORK[i,j]+65-start)
   out.append((i,j,list(range(start,start+n))))
 return out

def build(variant,trial):
 setup()
 if variant=='REAL':
  p=dict(REAL);p['anatomy']=dict(REAL['anatomy'],variant='REAL',planned_before_text=True,read_ciphertext=False);return p
 rng=random.Random(seed('plan',variant,trial));moves=[];removed=[]
 if variant=='BIN_M':
  anchors=OLD.relocate(OLD.ANCHORS,'BIN',trial);removal_order=anchors[:];rng.shuffle(removal_order)
  def get(aa):return materialize(expand(aa),aa+[h for h in expand(aa)if h not in aa])
  selected,loss=get(anchors);wanted=expand(anchors)
  # Remove seeded anchors in each lag bin until every forced dose is <= REAL.
  while any(a>b for a,b in zip(closure(selected).bins,SUMMARY['dose']+[REAL['anatomy']['forced_bins'][5]])):
   bad={j for j,(a,b)in enumerate(zip(closure(selected).bins,SUMMARY['dose']+[0]))if a>b}
   h=next((h for h in removal_order if h in anchors and lagbin(*h)in bad),next((h for h in removal_order if h in anchors),None))
   assert h is not None
   anchors.remove(h);removed.append(h);selected,loss=get(anchors)
 elif variant in ['RUN_M','PAIR_M','SUM_M']:
  rr=summary_runs(SUMMARY,rng)if variant=='SUM_M'else RUNS
  candidates=[]
  for i,j,ts in rr:
   n=len(ts);start=ts[0];lag=start-FORK[i,j];b=lagbin(i,j,start)
   if variant=='RUN_M':
    lo,hi=[(1,4),(5,8),(9,16),(17,32),(33,64),(65,1027)][b]
    starts=list(range(FORK[i,j]+lo,min(FORK[i,j]+hi,min(L[i],L[j])-n)+1));rng.shuffle(starts)
    choices=[(i,j,t)for t in starts]
   elif variant=='PAIR_M':
    pairs=[(a,c)for a,c,f in TREE if(a,c)!=(i,j)and FORK[a,c]+lag+n<=min(L[a],L[c])];rng.shuffle(pairs);choices=[(a,c,FORK[a,c]+lag)for a,c in pairs]
   else:choices=[(i,j,start)]
   # A move is all-or-none. No site of a run is silently split at move time.
   chosen=None
   for a,c,t in choices:
    block=[(a,c,t+k)for k in range(n)]
    if not set(block)&set(candidates)and feasible(closure(candidates+block)):chosen=(a,c,t,block);break
   if chosen:
    a,c,t,block=chosen;candidates+=block;moves.append(dict(origin=[i,j,start],destination=[a,c,t],length=n,sites=block))
   else:moves.append(dict(origin=[i,j,start],destination=None,length=n,sites=[]))
  selected=sorted(set(candidates));wanted=selected[:];loss=[];order=selected[:];rng.shuffle(order)
  while any(a>b for a,b in zip(closure(selected).bins,SUMMARY['dose']+[0])):
   bad={j for j,(a,b)in enumerate(zip(closure(selected).bins,SUMMARY['dose']+[0]))if a>b}
   h=next((h for h in order if h in selected and lagbin(*h)in bad),next((h for h in order if h in selected),None));assert h is not None
   selected.remove(h);removed.append(h)
 else:raise ValueError(variant)
 return plan_from(selected,dict(variant=variant,trial=trial,anchor_bins=counts(selected),requested_bins=counts(wanted),loss_bins=counts(loss),loss=loss,removed=removed,moves=moves,summary_only=variant=='SUM_M'))

def validate(p):
 a=p['anatomy'];assert a['planned_before_text'] and not a['read_ciphertext'],'THIN_CIPHERTEXT'
 assert a['forced_bins']==counts(forced(closure(p['sites']))),'CLOSURE_DOSE'
 for m in a.get('moves',[]):
  if m['destination'] is None:continue
  i,j,t=m['destination'];assert m['sites']==[[i,j,t+k]for k in range(m['length'])]or m['sites']==[(i,j,t+k)for k in range(m['length'])],'SPLIT_MOVE'
  x,y,s=m['origin']
  if a['variant']=='RUN_M':assert(i,j)==(x,y)and lagbin(i,j,t)==lagbin(x,y,s)
  if a['variant']=='PAIR_M':assert(i,j)!=(x,y)and t-FORK[i,j]==s-FORK[x,y]
 return True

def generate(variant,trial,index,plan=None):
 p=plan or build(variant,trial);validate(p);SB.PLAN=p;attempt=0
 while True:
  s=SB.generate(trial+attempt*1000000,index);attempt+=1
  if not s['reject_no24']:break
 s.update(anatomy=dict(p['anatomy'],realized_bins=tie_bins(s['pt'])),attempts=attempt,generator_inputs=['conditioned SB3L supplied map openings and lead-ins','pre-text '+variant])
 return s

def dose_classification(rows,target):
 means=[statistics.mean(r[j]for r in rows)for j in range(6)]
 err=[(a-b)/b if b else float(a!=b)for a,b in zip(means,target)]
 return dict(n=len(rows),mean_forced_bins=means,relative_error=err,status='MATCHED'if all(abs(x)<=.10 for x in err[:4])else'NOT_MATCHED')

def build_stage():
 clock('build_before');start=time.monotonic();folder=G/'plans';folder.mkdir(exist_ok=True);rows=[]
 for index in range(128):
  assert time.monotonic()-start<3000,'build 50 minute limit'
  for cell in CELLS:
   p=build(cell,878120000+index);validate(p);write(folder/f'{cell}_{index}.json',p)
   rows.append(dict(cell=cell,index=index,forced_bins=p['anatomy']['forced_bins']))
  if index%16==0:print('plans',index,round(time.monotonic()-start,2),flush=True)
 target=REAL['anatomy']['forced_bins'];tables={}
 for cell in CELLS:
  rs=[r for r in rows if r['cell']==cell]
  tables[cell]=dose_classification([r['forced_bins']for r in rs],target)
 bits=dict(summary_values=[*SUMMARY['dose'],SUMMARY['mean_run']],summary_encoding='five uint12 closure counts and one float64 mean, generic framing/seed excluded equally',summary_bits=124,real_encoding='uint16 count, each selected site uint4 pair body + uint4 pair body + uint7 clock',real_bits=16+15*len(REAL['sites']),real_sites=len(REAL['sites']),real_runs=len(RUNS))
 write(D/'PLANS.json',dict(target=target,cells=tables,description_bits=bits));write(D/'PLANS_READY.json',dict(namespace=878120000,status='READY'));checkpoint('build_plans_complete',seconds=time.monotonic()-start,cells=tables)
if __name__=='__main__':build_stage()
