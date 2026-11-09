"""Exact full-A27 function witnesses; no Eye data or source draw."""
from cs1213_clock import *
def nonalias(d):
 # Same pre49 history-memory witness as the pinned prefix-count machine.
 a=[1]*3;b=[0,1,1];key,sig=draw(1213100000,d);key.update(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9);sig=list(range(83));mem=None
 for current in range(27):
  aa=a+[current];bb=b+[current];x=encode(d,key,sig,[aa])[0][-1];y=encode(d,key,sig,[bb])[0][-1]
  if x!=y:mem=dict(histories=[a,b],next_letter=current,cell=3,outputs=[x,y]);break
 assert mem
 # Every frozen old suffix member is P-periodic on a constant suffix.
 periodic=[]
 for P in [13,17,19,23]:
  found=None
  for letter in range(27):
   pt=[[1]*49+[letter]*(n-49)for n in L];ct=encode(d,key,sig,pt);body=4
   for t in range(50,L[body]-P):
    if ct[body][t]!=ct[body][t+P]:found=dict(old_period=P,body=body,letter=letter,cells=[t,t+P],outputs=[ct[body][t],ct[body][t+P]]);break
   if found:break
  assert found,(d['name'],P);periodic.append(found)
 # Candidate P13 is periodic at all t>=94 in body4, for all27 suffix letters.
 # Against each1211warp, enumerate every old P,k and phase shift. Intersect
 # old physical sites that would retain ALL these P13 equalities. Fewer than
 #27 sites forbids any old A27 image, even without the AF restriction.
 old=read(ROOT/'results/marathon107_1211_20261108/DESIGNS1211.json')['designs'];warps=[]
 for c in old:
  maxfixed=0;profiles=[]
  for Q in [13,17,19,23]:
   for k in range(6):
    for sh in range(Q):
     fixed=set(range(83))
     for t in range(94,123):
      n=t-ALIGN[4];j=(c['warp_table'][n-c['warp_min']]+sh)%Q+Q*k;jj=(c['warp_table'][n+13-c['warp_min']]+sh)%Q+Q*k;r=rankperm(j);rr=rankperm(jj);fixed.intersection_update(x for x in range(83)if r[x]==rr[x])
     maxfixed=max(maxfixed,len(fixed));profiles.append([Q,k,sh,len(fixed)])
  assert maxfixed<27,(c['name'],maxfixed)
  warps.append(dict(name=c['name'],max_fixed_sites=maxfixed,profiles=len(profiles),all_below27=True));write(G/f'outputs/old_warp_period13_{c["name"]}.json',profiles)
 # Independently emit all27 candidate probes and verify every stated equality.
 probes=[]
 for letter in range(27):
  pt=[[1]*49+[letter]*(n-49)for n in L];ct=encode(d,key,sig,pt);assert all(ct[4][t]==ct[4][t+13]for t in range(94,123));probes.append(dict(letter=letter,body4_suffix=ct[4][94:136]))
 p=G/f'outputs/separation_{d["name"]}.json';write(p,dict(key=key,sigma=sig,predecessor=mem,frozen_periods=periodic,warp_separation=warps,candidate_27probes=probes))
 return dict(name=d['name'],status='PASS',witness=pin(p),against=['M1-3','M1-6','all12DESIGNS1200','PFXWORD7','PFXCOUNT7','all14MARATHON107','frozen_suffix_host'],proof='Pre49 two histories with same last/current letters give unequal candidate outputs, separating every predecessor-only old model for arbitrary old keys and alphabet/glyph renamings. One-switch periodicity violations separate each constant-detent suffix period. Separately candidate legal P13 gives all27letter13-step equalities after its one switch. Every old warp/P/rank/phase shift has fewer than27physical sites retaining all those equalities, so no old27site alphabet image can duplicate this complete encoder function. Bijective glyph naming preserves equalities and alphabet renaming permutes the27probes.',scope='Exact nonaliasing of full-A27 encoder functions for these declared menus, not disjoint ciphertext languages or an Eye prediction.')
if __name__=='__main__':
 for d in designs():print(nonalias(d)['name'],flush=True)
