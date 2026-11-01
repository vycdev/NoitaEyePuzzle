print('788_POWER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
from decision788 import *
def rows(stage):return[json.loads(l)for slot in [0,1]for l in(G/stage/f'part{slot}'/'rows.jsonl').open()]
def run(reps=2000,seed=788600000):
 checkpoint('stage3_power_before');pilot=rows('pilot');rng=np.random.Generator(np.random.PCG64(seed));cells=PRIMARY+[a+'_NULL'for a in NULL_PARENTS];ends=['CMm5','LATE5'];ts=sorted({r['trial']for r in pilot if r['id']=='I_ARC'});by={(r['id'],r['trial']):r for r in pilot};n=4096;nn=1024
 # Copula ranks are obtained before fixed alternative marginal rates are imposed.
 # Unbuilt K0A has no empirical rate; the planning copula uses its plain text
 # dial as a declared surrogate, only for counterfactual construction power.
 X=np.zeros((len(ts),len(cells),2),bool)
 surrogate={a:(a.replace('K0A','K0').removesuffix('_NULL')if a.startswith('K0A')else a)for a in cells}
 for i,t in enumerate(ts):
  for j,a in enumerate(cells):
   b=surrogate[a];r=by.get((b,t));
   if r:
    for e,ep in enumerate(ends):X[i,j,e]=r[ep]
 empirical=X.mean(axis=0)
 pairs=list(primitive(pilot)['pairs']);base_rates={a:(.045,.29)if a in ['I_ARC','I_ARC_RB']else(.024,.009)if a=='I_SB3L'else(.01,.002)if a.startswith('K0_')else(.024,.01)if a=='I_SCAT'else(.0002,.0002)if a.endswith('_NULL')else(.015,.01)for a in cells}
 states=copy.deepcopy(state());states.update(complete=True,instrument=True,power_A=True,power_B=True,power_C=True,built={a:True for a in PRIMARY+REPORT},controls_done=True,failed_control=False)
 results={};allseeds={}
 for scenario in ['BEHIND_ARC_SPAN','CATCHES_FEW_SITES']:
  rates=dict(base_rates)
  if scenario.startswith('CATCHES'):
   rates.update(K0A_F1L=(.045,.29),K0A_FSL=(.045,.29),I_SCAT=(.045,.29))
  shares={p:Counter()for p in ['A','B','C']};R=np.array([rates[a]for a in cells]);targetK=0
  for rep in range(reps):
   ix=rng.integers(len(ts),size=n);v=X[ix];u=rng.random(v.shape);U=np.where(v,u*empirical,empirical+u*(1-empirical));Y=U<R
   # Every comparison in a replicate comes from this one global paired trial
   # matrix, including common parent subsets for all nulls.
   counts={a:int(Y[:nn if a.endswith('_NULL')else n,j,0].sum())for j,a in enumerate(cells)}
   K='K0A_F1L'if counts['K0A_F1L']>=counts['K0A_FSL']else'K0A_FSL';targetK+=K=='K0A_F1L';z=dict(K=K,K_counts={a:counts[a]for a in ['K0A_F1L','K0A_FSL']},plain=K.replace('K0A','K0'),pairs={},placements={a:dict(n=n,corners=counts[a],Omega_all=.5,Omega_corners=.5,b_all=.5)for a in PRIMARY})
   for pair in pairs:
    a,b=pair.split(':');ja=cells.index(a);jb=cells.index(b);limit=nn if a.endswith('_NULL')or b.endswith('_NULL')else n;pp={}
    for e,ep in enumerate(ends):
     aa=Y[:limit,ja,e];bb=Y[:limit,jb,e];w=int((aa&~bb).sum());l=int((bb&~aa).sum());pp[ep]=dict(wins=w,losses=l,p=tail(w,l),p_reverse=tail(l,w),p_two=min(1.,2*min(tail(w,l),tail(l,w))))
    z['pairs'][pair]=pp
   labels=decisions(z,states)
   for p,l in labels.items():shares[p][l]+=1
   if rep%128==0:heartbeat()
  results[scenario]=dict(replicates=reps,shape_condition='Interior two-sided Omega and b placement. K0A shape cannot be measured because its law is NOT_BUILT; no actual K0A inference is credited.',marginal_rates={a:list(v)for a,v in rates.items()},first_match_shares={p:{l:dict(k=shares[p][l],share=shares[p][l]/reps,exact95=interval(shares[p][l],reps))for l in LABELS[p]}for p in ['A','B','C']},K_F1L_selection_share=targetK/reps)
 # Exhaust every possible discordance total and the precise first significant
 # count boundary. The production paired tail is used, with strict p<cut.
 boundaries=[]
 for cut in [.002,.01,.005]:
  for total in range(4097):
   lo=int(binom.isf(cut,total,.5))+1 if total else 1
   lo=max(0,min(total+1,lo))
   while lo<=total and tail(lo,total-lo)>=cut:lo+=1
   while lo>0 and tail(lo-1,total-lo+1)<cut:lo-=1
   assert lo>total or tail(lo,total-lo)<cut
   assert lo==0 or tail(lo-1,total-lo+1)>=cut
   boundaries.append([cut,total,lo])
 path=G/'power/count_boundaries.json';write(path,boundaries)
 # Real serialized-row finalizer/renderer fixtures cover every reachable label
 # and are rerun here, ensuring count planning reads the production first-match
 # engine. They are not a separate proxy pairwise-power rule.
 fixtures=read(D/'FINALIZER_REHEARSAL.json')['fixtures'];proof=[];original=state()
 for f in fixtures:
  rs=read(G/'fixtures'/(f['part']+'_'+f['label']+'.json'));z=primitive(rs);st=copy.deepcopy(states);label=f['label'];part=f['part']
  if label=='FAILED_CONTROL':st['failed_control']=True
  elif label=='INCOMPLETE':st['complete']=False
  elif label=='INSTRUMENT_WEAK':st['instrument']=False
  elif label=='UNPOWERED':st['power_'+part]=False
  elif label=='NOT_BUILT':
   for a in (['K0A_F1L','K0A_FSL']if part=='A'else['I_SCAT']if part=='B'else['I_ARC_RB']):st['built'][a]=False
  elif label=='REBUILD_FAULT':st['wrong_line_located']=True
  seal(st);got=finalizer(rs,dict(Counter(r['id']for r in rs)),'fixture');assert got[part]==label and got==decisions(z,st);assert json.loads(renderer(z,got))['labels']==got;proof.append(dict(part=part,label=label,passed=True))
 seal(original)
 def share(s,p,l):return results[s]['first_match_shares'][p][l]['share']
 gates=dict(A=share('BEHIND_ARC_SPAN','A','K0ARC_BEHIND')>=.80 and share('CATCHES_FEW_SITES','A','K0ARC_CATCHES')>=.80,B=share('BEHIND_ARC_SPAN','B','ARC_SPAN')>=.80 and share('CATCHES_FEW_SITES','B','FEW_SITES')>=.80,C=min(share(s,'C','REBUILD_HOLDS')for s in results)>=.80)
 write(D/'POWER.json',dict(results=results,gates=gates,whole_rule=True,production_engine='decisions through serialized full-row finalizer equivalence on every reachable branch; all MC paired counts originate from one global trial matrix per replicate',copula='Pilot empirical binary rank copula, with independent uniform jitter inside positive/negative rank intervals; empirical endpoints0/1 are retained so every imposed marginal rate is exact. Original/null common subset1024. K0A uses plain-dial surrogate because its law is unbuilt.',pilot_counts=dict(Counter(r['id']for r in pilot)),empirical_rates={a:empirical[j].tolist()for j,a in enumerate(cells)},count_boundaries=dict(path=str(path.relative_to(ROOT)),sha256=filehash(path),cases=len(boundaries)),fixtures=proof,seed=seed,conditional_planning_only=True))
 s=state();s.update({'power_'+p:v for p,v in gates.items()});seal(s);checkpoint('stage3_power_complete',gates=gates)
if __name__=='__main__':run()
