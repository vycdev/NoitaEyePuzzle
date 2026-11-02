from common881 import *
from reuse881 import SITES as S,OLD,SB
import statistics
CELLS=['REAL','BIN_F','RUN_F','PAIR_F','SUM_F','NONE']
SEARCH=None

def setup():
 global SEARCH
 S.setup();S.closure([])
 if SEARCH is None:
  SEARCH=C.CDLL(str(G/'search881.dylib'));SEARCH.optimize881.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_uint64,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p]

def candidates(cell,trial):
 """Pre-text candidate units; SUM receives only counts/mean and framing."""
 rng=random.Random(seed('units',cell,trial));units=[];meta=[]
 if cell=='SUM_F':return summary_candidates(S.SUMMARY,rng)
 if cell=='BIN_F':
  for i,j,b in sorted({(i,j,S.lagbin(i,j,t))for i,j,t in OLD.ANCHORS}):
   lo,hi=[(1,4),(5,8),(9,16),(17,32),(33,64),(65,1027)][b]
   for lag in range(lo,hi+1):
    end=FORK[i,j]+lag;start=max(FORK[i,j]+1,end-3)
    if end<min(L[i],L[j]):units.append((i,j,start,end-start+1));meta.append(dict(anchor=[i,j,end],origin_bin=b))
 elif cell in ['RUN_F','PAIR_F']:
  for origin,(i,j,ts)in enumerate(S.RUNS):
   n=len(ts);lag=ts[0]-FORK[i,j];b=S.lagbin(i,j,ts[0]);lo,hi=[(1,4),(5,8),(9,16),(17,32),(33,64),(65,1027)][b]
   dest=[(i,j,FORK[i,j]+d)for d in range(lo,hi+1)if FORK[i,j]+d!=ts[0]]if cell=='RUN_F'else[(a,c,FORK[a,c]+lag)for a,c,f in TREE if(a,c)!=(i,j)]
   for a,c,t in dest:
    if t+n<=min(L[a],L[c]):units.append((a,c,t,n));meta.append(dict(origin=[i,j,ts[0]],origin_id=origin,length=n))
 else:raise ValueError(cell)
 rng.shuffle(meta)if False else None
 return units,meta

def summary_candidates(summary,rng):
 """No REAL pair/clock/site object is available to this proposal function."""
 assert set(summary)=={'dose','mean_run'},'SUM_INPUT_LEAK'
 units=[];meta=[];pairs=[(i,j)for i,j,f in TREE];mean=summary['mean_run'];weights=summary['dose'];total=sum(weights)
 for _ in range(6000):
  i,j=rng.choice(pairs);pick=rng.random()*total;b=0
  while pick>=weights[b]:pick-=weights[b];b+=1
  lo,hi=[(1,4),(5,8),(9,16),(17,32),(33,64)][b];lag=rng.randint(lo,hi);t=FORK[i,j]+lag
  n=1+int(math.log1p(-rng.random())/math.log1p(-1/mean))
  if t+n<=min(L[i],L[j]):units.append((i,j,t,n));meta.append(dict(summary_only=True,proposed_bin=b,length=n))
 return units,meta

def build(cell,trial,iterations=18000,initial=None):
 setup()
 if cell=='REAL':p=dict(S.REAL);p['anatomy']=dict(p['anatomy'],variant=cell,planned_before_text=True,read_ciphertext=False);return p
 if cell=='NONE':
  p=dict(OLD.build('NONE',trial));p['anatomy']=dict(p['anatomy'],variant=cell,planned_before_text=True,read_ciphertext=False);return p
 units,meta=candidates(cell,trial);ints=lambda xs:(C.c_int*len(xs))(*xs)
 flat=sum((list(x)for x in units),[]);chosen=(C.c_int*len(units))();n=C.c_int();out=(C.c_int*7)();forks=[FORK.get((i,j),0)for i in range(9)for j in range(9)]
 if initial is not None:
  occupied=set()
  for m in initial['anatomy']['units']:
   unit=(*m['destination'],m['length'])
   idx=next(j for j,(u,mm)in enumerate(zip(units,meta))if tuple(u)==unit and j not in occupied and mm.get('origin_id')==m.get('origin_id'))
   chosen[n.value]=idx;n.value+=1;occupied.add(idx)
 roundno=0;rounds=[];target=S.REAL['anatomy']['forced_bins'];begun=time.monotonic()
 while True:
  SEARCH.optimize881(S.BASE_INTS,len(S.BASE),ints(flat),len(units),ints(L),ints(forks),ints(target),seed('search',cell,trial,roundno)if roundno else seed('search',cell,trial),iterations,chosen,C.byref(n),out)
  rounds.append(list(out)[:6]);roundno+=1
  if all(abs(out[j]-target[j])<=max(.2*target[j],3)for j in range(4))or time.monotonic()-begun>=5:break

 selected=[units[x]for x in list(chosen)[:n.value]];ss=sorted({(i,j,t+k)for i,j,t,n in selected for k in range(n)})
 u=S.closure(ss);assert u.ok and u.bins==list(out)[:6]
 manifests=[]
 for idx in list(chosen)[:n.value]:
  i,j,t,n=units[idx];m=dict(meta[idx],destination=[i,j,t],length=n,sites=[[i,j,t+k]for k in range(n)]);manifests.append(m)
 p=S.plan_from(ss,dict(variant=cell,trial=trial,search_round_doses=rounds,units=manifests,anchors=len(selected),summary_only=cell=='SUM_F',proposal_reads=['five closure counts','mean run length','generic supplied framing','seed']if cell=='SUM_F'else['REAL runs'if cell in ['RUN_F','PAIR_F']else'per-pair anchor lag bins','seed'],planned_before_text=True,read_ciphertext=False,search_reads=['forced closure','opening/no24 feasibility'],added_runs=sum(max(v-1,0)for v in collections.Counter(m['origin_id']for m in manifests).values())if cell in ['RUN_F','PAIR_F']else 0,description_bits=124 if cell=='SUM_F'else 16+15*len(ss)))
 return p

def verify(p):
 if S.BASE is None:setup()
 a=p['anatomy'];assert a['planned_before_text']and not a['read_ciphertext'],'PLAN_TEXT_LEAK';assert a['search_reads']==['forced closure','opening/no24 feasibility']if 'search_reads'in a else True
 ss=set(map(tuple,p['sites']))
 for m in a.get('units',[]):
  i,j,t=m['destination'];assert m['sites']==[[i,j,t+k]for k in range(m['length'])],'SPLIT_RUN';assert set(map(tuple,m['sites']))<=ss
  if a['variant']=='RUN_F':
   x,y,s=m['origin'];assert(i,j)==(x,y)and S.lagbin(i,j,t)==S.lagbin(x,y,s)and t!=s,'RUN_MOVE'
  if a['variant']=='PAIR_F':
   x,y,s=m['origin'];assert(i,j)!=(x,y)and t-FORK[i,j]==s-FORK[x,y],'PAIR_MOVE'
  if a['variant']=='SUM_F':assert m.get('summary_only')and 'origin'not in m,'SUM_PAIR_LEAK'
 assert S.closure(p['sites']).bins==a['forced_bins'],'DOSE_RECOUNT'
 return True

def classify(rows,target):
 means=[statistics.mean(r[j]for r in rows)for j in range(6)];errs=[(a-b)/b if b else int(a!=0)for a,b in zip(means,target)]
 per=[all(abs(r[j]-target[j])<=max(.2*target[j],3)for j in range(4))for r in rows]
 return dict(n=len(rows),mean=means,relative_error=errs,within_plan=sum(per),within_plan_share=sum(per)/len(rows),status='MATCHED'if all(abs(e)<=.1 for e in errs[:4])and sum(per)>=.9*len(rows)else'NOT_MATCHED',closest=min(rows,key=lambda r:sum(abs(r[j]-target[j])/target[j]for j in range(4))))

def run():
 clock('B_plans_before');tic=time.monotonic();setup();folder=G/'plans';folder.mkdir(exist_ok=True);stats=collections.defaultdict(list);extra=collections.defaultdict(list);hists=collections.defaultdict(collections.Counter)
 for i in range(128):
  for cell in CELLS:
   assert time.monotonic()-tic<2400,'B plan40 minute limit'
   p=build(cell,881410000+i);verify(p);write(folder/f'{cell}_{i}.json',p);stats[cell].append(p['anatomy']['forced_bins']);extra[cell].append(dict(sites=len(p['sites']),anchors=p['anatomy'].get('anchors',len(p['sites'])),added=p['anatomy'].get('added_runs',0)))
   hists[cell].update(len(ts)for a,b,ts in S.runs(p['sites']))
  if i%8==7:clock('B_plans_progress',index=i+1,seconds=time.monotonic()-tic)
 target=S.REAL['anatomy']['forced_bins'];table={c:classify(rs,target)for c,rs in stats.items()}
 for c in table:table[c].update(anchor_count=[min(r['anchors']for r in extra[c]),statistics.mean(r['anchors']for r in extra[c]),max(r['anchors']for r in extra[c])],site_count=[min(r['sites']for r in extra[c]),statistics.mean(r['sites']for r in extra[c]),max(r['sites']for r in extra[c])],added_runs=sum(r['added']for r in extra[c]),run_length_histogram=dict(hists[c]))
 write(D/'B_PLANS.json',dict(target=target,cells=table,summary=S.SUMMARY,summary_bits=124,REAL_bits=2686,search_iterations=18000,trial_base=881410000,pool_reuse='128 fixed pre-text plans per cell; pilot/main paired index uses index%128. This conditions inference on this plan bank.',seconds=time.monotonic()-tic));checkpoint('B_plans_complete',cells=table,seconds=time.monotonic()-tic)
_raw_build=build
def build(*args,**kwargs):
 from pretext881 import execute
 return execute(_raw_build,*args,**kwargs)
if __name__=='__main__':run()
