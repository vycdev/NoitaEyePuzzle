print('786_FULL_BOUNDARIES_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v3context786 import *
import reduce786 as V
import numpy as np
from scipy.stats import binom
clock('validation_full_boundaries_before',delivery=True);folder=G/'full_power_boundaries';s=dict(state(),controls_done=True,failed_control=False,complete=True,instrument=True,powered=True);seal(s,folder);cutoffs=[];api=[]
for d in range(2049):
 p=binom.sf(np.arange(d+1)-1,d,.5);good=np.flatnonzero(p<.002);w=int(good[0]) if len(good) else d+1;assert bool(np.all((p<.002)==(np.arange(d+1)>=w)))
 if w<=d:
  term=math.comb(d,w);numerator=term
  for j in range(w+1,d+1):term=term*(d-j+1)//j;numerator+=term
  assert numerator*500<2**d and (numerator+math.comb(d,w-1))*500>=2**d
 else:assert 500>=2**d
 cutoffs.append(w)
 for ww in [max(0,w-1),min(w,d)]:
  ll=d-ww;nn=1024 if d<=1024 else 2048
  a=[dict(trial=786980000+i,index=i,stage='fixture',book=1,language='en',control=False,E=i<ww) for i in range(nn)];b=[dict(trial=786980000+i,index=i,stage='fixture',book=1,language='en',control=False,E=ww<=i<ww+ll) for i in range(nn)];pair=V.pair(a,b,'E');assert(pair['p']<.002)==(ww>=w)
  primitive=dict(cells={'K41_WP':dict(n=nn,reference_p=pair['p'],null_p=pair['p'],shape=dict(planning_shape=False))});lab=V.finalize(primitive,folder);assert lab==('WORD_PARTIAL' if ww>=w else 'WORD_NONE');api.append([d,ww,ll,lab])
 if d%64==0:beat()
assert cutoffs[8]==9 and cutoffs[9]==9
save('POWER_FULL_BOUNDARY_VALIDATION.json',dict(passed=True,n=[1024,2048],all_discordance_counts=2049,all_legal_win_loss_pairs=2049*2050//2,paired_API_and_actual_finalizer_boundary_cases=len(api),minimum_favourable_no_losses=9,cutoffs=cutoffs,exact_integer_tail_proof='At each boundary the exact binomial numerator*500 is strictly below2^d; at the preceding count it is at least2^d. Every legal win/loss count is checked by vectorized monotonic classification, with production paired joins and actual finalizer at each transition.',case_hash=digest(api),clock=clock('validation_full_boundaries_after',delivery=True)))
