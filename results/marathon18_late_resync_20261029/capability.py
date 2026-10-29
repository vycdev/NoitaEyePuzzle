from common import *
import copy
from fractions import Fraction
from analysis import sign,differences,finalizer
import stats as S
import numpy as np
from scipy.stats import beta
SAVED=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029/generated/main_v2_packets.jsonl')

def controller(power,advanced,pilot=None):
 if not power:return 'POWER STOP'
 if not advanced:return 'NONE'
 if pilot is None:return 'PILOT READY'
 return 'CANDIDATE' if any(x=='CANDIDATE' for x in pilot.values()) else 'NONE'

def fixture_shift(s,u):
 # A known measurement alternative: preserve S2 while moving integer hits late.
 counts=s['lag_counts'].copy();n=s['S2'];early=sum(counts[:8]);m=min(early,n//10+int(u<(n%10)/10))
 todo=m
 for i in range(8):v=min(todo,counts[i]);counts[i]-=v;todo-=v
 assert not todo
 todo=m
 for i in range(8,32):
  v=min(todo,s['opportunities'][i]-counts[i]);counts[i]+=v;todo-=v
 assert not todo and sum(counts[:32])==n and all(0<=x<=o for x,o in zip(counts,s['opportunities']))
 z=copy.deepcopy(s);z['lag_counts']=counts;z['bins']=[sum(counts[l:h]) for l,h in S.EDGES];z['E8']=sum(counts[:8])/n
 assert Fraction(early,n)-Fraction(sum(counts[:8]),n)==Fraction(m,n)
 return z,Fraction(m,n)

def run():
 clock('Stage2 before power')
 base=[S.recount(q['S'])|{'language':q['language'],'trial':q['trial']} for q in rows(SAVED) if q['id']=='TB3']
 assert len(base)==256 and all(s['S2']>0 for s in base)
 rng=np.random.default_rng(271900000);groups={l:[s for s in base if s['language']==l] for l in ['en','fi']}
 powers=[];shifts=[];mins=[];tie_hist={}
 for rep in range(2048):
  d=[]
  for l in ['en','fi']:
   for i in rng.integers(0,len(groups[l]),size=16):
    p,delta=fixture_shift(groups[l][i],float(rng.random()));d.append(delta)
  test=sign(d);holm=min(1,2*test['p']);powers.append(holm<.01);shifts.extend(float(x) for x in d);mins.append(test['nonzero']);tie_hist[32-test['nonzero']]=tie_hist.get(32-test['nonzero'],0)+1
  if rep<4:save(f'generated/rehearsal/late_shift_{rep}.json',dict(test=test,Holm2_p=holm,shifts=list(map(float,d))))
 successes=sum(powers);lower=float(beta.ppf(.05,successes,2048-successes+1)) if successes else 0
 fixtures=rows(GEN/'fixture_scores.jsonl');refs=[s for s in fixtures if s['id']=='TB3'];floors={}
 for a in ARMS:floors[a]=sign(differences([s for s in fixtures if s['id']==a],refs))
 floorpass=all(z['Holm2_floor']<.01 for z in floors.values())
 # Physical altered-array detector calibration, distinct from the integer power law.
 q=next(q for q in rows(SAVED) if q['id']=='TB3');physical=copy.deepcopy(q['S']);before=S.recount(physical);a,b=physical[:2];end=min(len(a),len(b));d=next(i for i in range(end) if a[i]!=b[i]);assert d==24
 for k in range(1,33):
  t=d+k
  if k<=8:b[t]=next(x for x in range(83) if x not in {a[t],b[t-1],b[t+1] if t+1<len(b) else -1})
  elif a[t]!=b[t-1] and (t+1==len(b) or a[t]!=b[t+1]):b[t]=a[t]
 after=S.recount(physical);assert after['E8']<before['E8'] and sum(after['lag_counts'][8:32])>sum(before['lag_counts'][8:32])
 assert all(x!=y for s in physical for x,y in zip(s,s[1:]))
 save('PHYSICAL_POSITIVE_CONTROL.json',dict(status='PASS',before=before,after=after,exact_dot10=False,scope='Physical array assay response only; the .10 effect in power is the separately explicit integer-count plant. Supplied-key decode is inapplicable to these deliberately edited ciphertext arrays.'))
 branches=[controller(False,[]),controller(True,[]),controller(True,['RA12']),controller(True,['RA12'],{'RA12':'NONE'}),controller(True,['RA12'],{'RA12':'CANDIDATE'})]
 assert branches==['POWER STOP','NONE','PILOT READY','NONE','CANDIDATE']
 z=dict(status='PASS' if lower>=.8 and floorpass else 'POWER STOP',n=32,reps=2048,detections=successes,capability=successes/2048,lower95=lower,mean_actual_E8_decrease=float(np.mean(shifts)),min_actual_E8_decrease=min(shifts),max_actual_E8_decrease=max(shifts),tie_histogram=tie_hist,control_min_nonzero=min(mins),control_Holm2_floor_max=2.**(1-min(mins)),actual_saved_arm_tied_floors=floors,all_actual_floors_below_dot01=floorpass,correction='Conservative first Holm factor2; at most2 arms may advance. With1 advanced arm actual factor is1.',controller_branches=branches,scope='Capability for this strongly paired count-level late-shift alternative only. No mechanism variance or universal power guarantee; no all-arm effect requirement.',hard_source_checks=read('SOURCE_SUPPORT.json')['status'])
 save('CAPABILITY.json',z);clock('Stage2 capability checkpoint');print(json.dumps(clean(z)),flush=True)
 return z
if __name__=='__main__':run()
