from base778 import *
import reduce778 as V
from pre778 import ledger,seal_at
from scipy.stats import binom
def zcounts(n,win,loss,both=0):return paired_counts([n-win-loss-both,loss,win,both])
def decision(pairs,nullcount):return dict(pairs={'R63_W1_BX:'+a:{'CMm5':p}for a,p in pairs.items()},groups={'R63_W1_BX_NULL':{'CMm5':{'count':int(nullcount)}}})
def run(n=8192,reps=20000):
 clock('stage3_power_before');folder=G/'power_ledger';folder.mkdir(exist_ok=True);seal_at(ledger(),folder);assert tail(6,0)>=.01 and tail(7,0)<.01
 refs=['K0_W1','K0_F1','R63_W1_BX_NULL'];strong=zcounts(n,64,0);bounds=[];tested=0
 for d in range(n+1):
  boundary=int(binom.isf(.01,d,.5))+1
  if boundary>d:continue
  for w in [boundary-1,boundary]:
   c=zcounts(n,w,d-w);zz=decision({a:c for a in refs},d-w);got=V.finalizer(zz,folder);expected='W1BX_LEADS'if w==boundary else'NULL_REACHES'
   if d-w==0 and w<boundary:expected='W1BX_LEAN'
   assert got==expected,(d,w,got,expected);tested+=1
  c=zcounts(n,d-boundary,boundary);pp={a:strong for a in refs};pp['K0_F1']=c;assert V.finalizer(decision(pp,0),folder)=='W1BX_K0';tested+=1
  # Both sides of every feasible40%-of-discordances boundary, with a strong null.
  b40=(2*d+4)//5
  for w in [max(0,b40-1),b40]:
   c=zcounts(n,w,d-w);pp={a:strong for a in refs};pp['K0_F1']=c;got=V.finalizer(decision(pp,0),folder)
   expected='W1BX_K0'if c['p_K']<.01 else'W1BX_LEADS'if c['p_R']<.01 else'W1BX_EVEN'if 5*w>=2*d else'W1BX_LEAN'
   assert got==expected,(d,w,got,expected);tested+=1
  bounds.append([d,boundary,b40])
 (G/'power_boundaries.json').write_text(canon(bounds));rng=np.random.default_rng(778031000+n);scenarios={}
 for rate in [.0017,.0049,.0037,.012]:
  hits=rng.binomial(n,rate,size=reps);arrays={}
  for a,p in [('K0_W1',.0032),('K0_F1',.0049),('R63_W1_BX_NULL',.0002)]:
   both=rng.binomial(hits,p);other=rng.binomial(n-hits,p);arrays[a]=np.stack([n-hits-other,other,hits-both,both],axis=1)
  labels=collections.Counter()
  for j in range(reps):
   ps={a:paired_counts(v[j].tolist())for a,v in arrays.items()};null=int(arrays['R63_W1_BX_NULL'][j,1]+arrays['R63_W1_BX_NULL'][j,3]);labels[V.finalizer(decision(ps,null),folder)]+=1
  scenarios[str(rate)]=dict(rate=rate,reps=reps,labels=dict(labels),probabilities={a:dict(rate=labels[a]/reps,exact95=interval(labels[a],reps))for a in V.LABELS},EVEN_or_better=dict(rate=(labels['W1BX_EVEN']+labels['W1BX_LEADS'])/reps,exact95=interval(labels['W1BX_EVEN']+labels['W1BX_LEADS'],reps)))
 p_k0=scenarios['0.0017']['probabilities']['W1BX_K0']['rate'];p_even=scenarios['0.0049']['EVEN_or_better']['rate'];powered=p_k0>=.8 and p_even>=.8
 result=dict(n=n,planning=dict(K0_F1=.0049,K0_W1=.0032,null=.0002),scenarios=scenarios,powered=powered,gate=dict(K0_at0017=p_k0,EVEN_or_better_at0049=p_even,threshold=.8),minimum_favourable_discordances=7,boundaries=dict(discordance_counts=len(bounds),finalizer_calls=tested,sign_both_sides=True,reverse=True,EVEN40percent_both_sides=True,sha256=sha(G/'power_boundaries.json')),coupling='Shared R flags, independently drawn conditional control flags. Same full primary n as finalizer. Planning assumption, not empirical power.',actual_finalizer_and_authenticated_ledger=True)
 save('POWER.json',result);s=state();s['powered']=powered;seal(s);checkpoint('stage3_power',powered=powered,gate=result['gate']);return dict(powered=powered,gate=result['gate'])
