print('782_POWER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
import reduce782 as V

def pairc(w,l,n):return paired_counts([n-w-l,l,w,0])
def base_decision(n=4096):
 z=dict(groups={a:dict(events={'CMm5':dict(count=40,n=n)},omega={'b':1.},corner_omega={'b':1.})for a in PRIMARY+NULLS},pairs={})
 for a,b in V.PAIRS:z['pairs'][a+':'+b]={'CMm5':pairc(40,0,n)}
 z['pairs']['IRREG_SB3L:R63_SB3L']={'CMm5':pairc(40,40,n)};return z

def boundaries(n):
 from scipy.stats import binom
 folder=G/'power_ledger';folder.mkdir(exist_ok=True);s=state();s.update(complete=True,instrument=True,powered_K0=True,powered_rails=True);seal(s,folder);records=[]
 for d in range(n+1):
  t=int(binom.ppf(.99,d,.5))+1 if d else 1
  while t<=d and tail(t,d-t)>=.01:t+=1
  while t>0 and tail(t-1,d-t+1)<.01:t-=1
  for w in set([max(0,t-1),min(d,t)]):
   p=pairc(w,d-w,n);assert(p['p_R']<.01)==(w>=t)
   z=base_decision(n);z['pairs']['R63_SB3L:'+DIALS[0]]={'CMm5':pairc(40,60,n)}
   # Other dials do not catch, chosen dial's own-null tail is the boundary.
   for a in DIALS[1:]:z['pairs'][a+':'+a+'_NULL']={'CMm5':pairc(0,0,n)}
   z['pairs'][DIALS[0]+':'+DIALS[0]+'_NULL']={'CMm5':p};got=V.finalizer(z,folder)['K0'];assert(got=='K0_CATCHES')==(w>=t)
   z=base_decision(n);z['pairs']['IRREG_SB3L:IRREG_SB3L_NULL']={'CMm5':p};got=V.finalizer(z,folder)['rails'];assert(got=='RAILS_KEEP')==(w>=t)
  for cut,num,den in [('25',1,4),('40',2,5)]:
   b=(num*d+den-1)//den
   for k in set([max(0,b-1),min(d,b)]):
    z=base_decision(n)
    for a in DIALS:z['pairs']['R63_SB3L:'+a]={'CMm5':pairc(d-k,k,n)}
    lab=V.finalizer(z,folder)['K0']
    if d:
     assert(lab=='K0_CATCHES')==(5*k>=2*d)
     if 5*k<2*d and 4*k>=d:assert lab=='K0_CLOSES'
     if 4*k<d and tail(d-k,k)<.01:assert lab=='K0_BEHIND'
  records.append([d,t,(d+3)//4,(2*d+4)//5])
  if d%256==0:beat()
 return dict(n=n,all_discordance_totals=n+1,minimum_favourable=next(d for d,t,*_ in records if t<=d),canonical_hash=digest(records),sample=records[:16]+records[-4:],actual_finalizer_null_tail_and_both_share_boundaries=True)

def simulate(n,best,ir,reps=4000):
 folder=G/'power_ledger';folder.mkdir(exist_ok=True);s=state();s.update(complete=True,instrument=True,powered_K0=True,powered_rails=True);seal(s,folder)
 rng=np.random.default_rng(782040000+n+round(best*1e6)*10+round(ir*1e6));cntK=collections.Counter();cntR=collections.Counter();nn=n//4;ni=1536*n//4096
 for it in range(reps):
  vv={'R63_SB3L':rng.random(n)<.039,'IRREG_SB3L':rng.random(n)<ir,**{a:rng.random(n)<(best if a==DIALS[0]else .007)for a in DIALS}}
  vv.update({a+'_NULL':rng.random(ni if a=='IRREG_SB3L'else nn)<.0002 for a in PRIMARY[1:]})
  z=dict(groups={a:dict(events={'CMm5':dict(count=int(v.sum()),n=len(v))},omega={'b':1.},corner_omega={'b':1.})for a,v in vv.items()},pairs={})
  for a,b in V.PAIRS:
   length=min(len(vv[a]),len(vv[b]));c=np.bincount(2*vv[a][:length]+vv[b][:length],minlength=4);z['pairs'][a+':'+b]={'CMm5':paired_counts(c.tolist())}
  got=V.finalizer(z,folder);cntK[got['K0']]+=1;cntR[got['rails']]+=1
  if it%256==0:beat()
 return dict(n=n,best_dial_rate=best,other_dials=.007,R63=.039,IRREG_rate=ir,null=.0002,reps=reps,K0={k:cntK[k]/reps for k in V.K_LABELS},rails={k:cntR[k]/reps for k in V.R_LABELS},coupling='Independent Bernoulli cells, common full-trial R63 and IRREG vectors, matched first-subset own nulls; Omega inside assumed for planning. Book/source/key transport and Omega not distribution-free.')

def rehearsal():
 clock('stage0_power_adapter_before');b=boundaries(128);save('PRE_COHORT_POWER_ADAPTER.json',dict(passed=True,boundary=b))
 # Serialized actual gate rows reach both strong and weak instrument branches.
 import controls782 as T
 rr=T.fixture_rows('K0_BEHIND');assert T.adapted(rr)
 s=state();s['instrument']=False;fld=G/'power_ledger';seal(s,fld);assert V.finalizer(base_decision(128),fld)=={'K0':'INCOMPLETE','rails':'INCOMPLETE'} # complete is false in live pre-cohort state
 save('PRE_COHORT_INSTRUMENT_ADAPTER.json',dict(passed=True,exact_sign=paired([True]*8,[False]*8),strict01=True,labels_rehearsed='FINALIZER_REHEARSAL.json'))
 # All inherited scientific pins and our control state are checked before first cohort.
 s=state();s['controls_done']=True;seal(s);checkpoint('stage0_adapter',passed=True)

def run():
 clock('stage3_power_before');n=read(D/'MAIN_ALLOCATION.json')['n'];b=boundaries(n);sims=[simulate(n,best,ir)for best,ir in [(.007,.033),(.019,.033),(.035,.033),(.007,.007)]]
 pk=sims[0]['K0']['K0_BEHIND']>=.80 and sims[2]['K0']['K0_CATCHES']>=.80;pr=sims[0]['rails']['RAILS_KEEP']>=.80 and sims[3]['rails']['RAILS_COST']>=.80
 save('POWER.json',dict(boundary=b,simulations=sims,passed_K0=pk,passed_rails=pr,gate_K0=['K0_BEHIND at all.7% >=.80','K0_CATCHES at one3.5% >=.80'],gate_rails=['RAILS_KEEP at3.3%,dials.7% >=.80','RAILS_COST at.7% >=.80'],unpowered_runs_census=True,actual_authenticated_finalizer=True))
 s=state();s.update(powered_K0=pk,powered_rails=pr);seal(s);checkpoint('stage3_power',passed_K0=pk,passed_rails=pr)
