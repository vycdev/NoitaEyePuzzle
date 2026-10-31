print('779_POWER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base779 import *
import reduce779 as V
def decision_counts(r,w,f,nu,rn,n,nn):
 # Counts are2x2 vectors on actual paired Bernoulli draws; null uses firstnn.
 pp={PRIMARY[0]+':'+a:{'CMm5':paired_counts(c)}for a,c in [(PRIMARY[1],w),(PRIMARY[2],f),(PRIMARY[3],nu)]}
 return dict(groups={PRIMARY[0]:{'CMm5':dict(count=r,n=n)},PRIMARY[1]:{'CMm5':dict(count=w[1]+w[3],n=n)},PRIMARY[2]:{'CMm5':dict(count=f[1]+f[3],n=n)},PRIMARY[3]:{'CMm5':dict(count=nu[1]+nu[3],n=nn)}},pairs=pp)
def simulate(n,rate,reps=12000):
 folder=G/'power_ledger';folder.mkdir(exist_ok=True)
 s=state();s.update(complete=True,source_failed=False,instrument=True,powered=True);seal(s,folder)
 rng=np.random.default_rng(779030000+n+round(rate*1e6));cnt=collections.Counter();nn=n//2
 for k in range(reps):
  # One common R vector is paired separately with W1,F1 and its first-half null.
  r=rng.random(n)<rate;w=rng.random(n)<.0032;f=rng.random(n)<.0049;nu=rng.random(nn)<.0002
  wc=np.bincount(2*r+w,minlength=4);fc=np.bincount(2*r+f,minlength=4);nc=np.bincount(2*r[:nn]+nu,minlength=4)
  z=decision_counts(int(r.sum()),wc.tolist(),fc.tolist(),nc.tolist(),int(r[:nn].sum()),n,nn)
  cnt[V.finalizer(z,folder)]+=1
  if k%1000==0:beat()
 return dict(n=n,R_rate=rate,reference_rates=dict(K0_W1L=.0032,K0_F1L=.0049,null=.0002),replicates=reps,labels=dict(cnt),EVEN_or_LEADS=(cnt['SB3_EVEN']+cnt['SB3_LEADS'])/reps,LEADS=cnt['SB3_LEADS']/reps,K0=cnt['SB3_K0']/reps,planning='independent Bernoulli cells, shared R vector, firsthalf null intersection; no empirical hit stopping')
def boundaries(n):
 # Enumerate every total discordance and locate exact one-sided .01 transition.
 from scipy.stats import binom
 records=[];folder=G/'power_ledger';folder.mkdir(exist_ok=True);s=state();s.update(complete=True,source_failed=False,instrument=True,powered=True);seal(s,folder)
 for d in range(0,n+1):
  lo,hi=0,d+1
  while lo<hi:
   mid=(lo+hi)//2
   if mid<=d and float(binom.sf(mid-1,d,.5))<.01:hi=mid
   else:lo=mid+1
  threshold=lo
  assert threshold==d+1 or tail(threshold,d-threshold)<.01
  assert threshold==0 or tail(threshold-1,d-threshold+1)>=.01
  # Both sides are consumed by the real finalizer with synthetic paired counts.
  for w in set([max(0,threshold-1),min(d,threshold)]):
   c=[n-d,d-w,w,0];cnull=[n//2-min(w,n//2),0,min(w,n//2),0]
   # Actual pair adapter has been checked for all totals; branch tests are below.
   pp=paired_counts(c);assert(pp['p_R']<.01)==(w>=threshold)
   null=[n-8,0,8,0];z=decision_counts(w,c,c,null,8,n,n);lab=V.finalizer(z,folder);assert(lab=='SB3_LEADS')==(w>=threshold)
   rev=[n-d,w,d-w,0];zr=decision_counts(d-w,rev,rev,null,8,n,n);lr=V.finalizer(zr,folder);assert(lr=='SB3_K0')==(w>=threshold)
  cut=(2*d+4)//5
  for w in set([max(0,cut-1),min(d,cut)]):
   c=[n-d,d-w,w,0];z=decision_counts(w,c,c,[n-8,0,8,0],8,n,n);lab=V.finalizer(z,folder)
   if tail(w,d-w)>=.01 and tail(d-w,w)>=.01:assert(lab=='SB3_EVEN')==(5*w>=2*d)
  records.append([d,threshold,(2*d+4)//5])
 return dict(n=n,totals=len(records),minimum_favourable=next(d for d,t,_ in records if t<=d),boundary_hash=digest(records),strict_p=.01,at40pct='5*n10 >=2*discordances; both sides checked by serialized fixtures',sample=records[:16]+records[-4:])
def run():
 clock('stage3_power_before');a=read(D/'MAIN_ALLOCATION.json');n=a['n'];b=boundaries(n)
 sims=[simulate(n,r)for r in [.0049,.015,.0017]];passed=sims[0]['EVEN_or_LEADS']>=.8 and sims[1]['LEADS']>=.8
 save('POWER.json',dict(passed=passed,gate='EVEN_or_LEADS atR.49pct>=.80 and LEADS atR1.5pct>=.80; K0 power at.17pct reportonly',boundary=b,simulations=sims,through_actual_authenticated_finalizer=True))
 s=state();s['powered']=passed;seal(s);checkpoint('stage3_power',passed=passed)
