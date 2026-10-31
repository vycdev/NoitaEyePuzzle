"""Whole-rule planning through the real finalizer; no pilot rare-count gate."""
from base775 import *
import reduce775 as V
from pre775 import seal_at,ledger
def run(n=8192,small_n=4096,reps=20000):
 clock('stage3_power_before');rng=np.random.default_rng(775031000+n);folder=G/'power_ledger';folder.mkdir(exist_ok=True);seal_at(ledger(),folder);out={}
 assert tail(6,0)>=.01 and tail(7,0)<.01
 boundaries=[]
 for nn in sorted({n,small_n}):
  for losses in range(nn+1):
   lo,hi=0,nn-losses+1
   while lo<hi:
    mid=(lo+hi)//2
    if mid<=nn-losses and tail(mid,losses)<.01:hi=mid
    else:lo=mid+1
   if lo>nn-losses:continue
   for wins in [lo-1,lo]:
    c=paired_counts([nn-wins-losses,losses,wins,0]);z=dict(pairs={'R63_BX:'+a:{'CMm5':c}for a in ['K0_W1','K0_F1','K0_BX','R63_BX_NULL']},groups={'R63_BX_NULL':{'CMm5':{'count':losses}}});got=V.finalizer(z,folder);assert got==('BX_LEADS'if wins==lo else'NULL_REACHES'if losses else'BX_EVEN'),(nn,wins,losses,got)
   # Reverse branch: hold all other contrasts strongly in favour of BX.
   strong=paired_counts([nn-64,0,64,0]);c=paired_counts([nn-lo-losses,lo,losses,0]);z=dict(pairs={'R63_BX:'+a:{'CMm5':strong}for a in ['K0_W1','K0_F1','K0_BX','R63_BX_NULL']},groups={'R63_BX_NULL':{'CMm5':{'count':0}}});z['pairs']['R63_BX:K0_F1']['CMm5']=c;assert V.finalizer(z,folder)=='BX_K0'
   boundaries.append([nn,losses,lo])
 save('POWER_BOUNDARIES.json',boundaries,G)
 def scenario(rate,repetitions):
  data={part:rng.binomial(size,rate,size=repetitions)for part,size in [('small',small_n),('rest',n-small_n)]};pairs={}
  for a,rr in [('K0_W1',.0025),('K0_F1',.006),('K0_BX',.0002),('R63_BX_NULL',.0002)]:
   c=np.zeros((repetitions,4),dtype=np.int64)
   for part,size in [('small',small_n),('rest',n-small_n)]:
    if a=='K0_BX'and part=='rest':continue
    hits=data[part];both=rng.binomial(hits,rr);only_k=rng.binomial(size-hits,rr);c+=np.stack([size-hits-only_k,only_k,hits-both,both],axis=1)
   pairs[a]=c
  labels=collections.Counter()
  for j in range(repetitions):
   zz=dict(pairs={'R63_BX:'+a:{'CMm5':paired_counts(c[j].tolist())}for a,c in pairs.items()},groups={'R63_BX_NULL':{'CMm5':{'count':int(pairs['R63_BX_NULL'][j,1]+pairs['R63_BX_NULL'][j,3])}}});labels[V.finalizer(zz,folder)]+=1
  return dict(R63_BX_rate=rate,reps=repetitions,labels=dict(labels),probabilities={a:dict(rate=labels[a]/repetitions,exact95=interval(labels[a],repetitions))for a in ['BX_LEADS','BX_K0','BX_EVEN','NULL_REACHES']})
 for rate in [.012,.002]:out[str(rate)]=scenario(rate,reps)
 middle={str(rate):scenario(rate,4000)for rate in [.004,.005,.006,.007,.008,.009]}
 powered=out['0.012']['probabilities']['BX_LEADS']['rate']>=.8 and out['0.002']['probabilities']['BX_K0']['rate']>=.8
 result=dict(n=n,small_n=small_n,planning=dict(BX_leads=.012,BX_reverse=.002,K0_F1=.006,K0_W1=.0025,K0_BX=.0002,null=.0002),minimum_favourable_discordances=7,exact_boundaries=dict(feasible=len(boundaries),sizes=sorted({n,small_n}),each_feasible_loss_count_tested=True,both_sides_through_actual_finalizer=True,reverse_branch=True,hash=digest(boundaries)),coupling='Independent control flags, shared BX flags and shared first-small stratum; same trial intersection as production. Planning assumptions, not empirical power.',whole_rule_through_actual_finalizer=True,scenarios=out,middle_rates=middle,powered=powered)
 save('POWER.json',result);s=state();s['powered']=powered;seal(s);checkpoint('stage3_power',powered=powered);print(canon(dict(powered=powered,leads=out['0.012']['probabilities']['BX_LEADS'],reverse=out['0.002']['probabilities']['BX_K0'])),flush=True);return dict(powered=powered)
