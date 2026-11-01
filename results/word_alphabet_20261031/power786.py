print('786_POWER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
import reduce786 as V
import numpy as np
from scipy.stats import binom

def run():
 clock('stage3_power_before');sim=20000;rng=np.random.default_rng(786090000);n=2048;nn=1024;S=dict(state(),controls_done=True,failed_control=False,complete=True,instrument=True,powered=True);folder=G/'power';seal(S,folder);out={}
 for word in [.015,.001]:
  prim=[]
  for cell in BUILT:
   # First1024 have word, letter and own null, so the same word draw contributes
   # to both exact comparisons. The remaining1024 have word and letter only.
   triples=list(itertools.product([0,1],repeat=3));pr=np.array([(word if w else 1-word)*(.003 if r else .997)*(.0002 if z else .9998) for w,r,z in triples]);ct=rng.multinomial(nn,pr,size=sim);pairs=list(itertools.product([0,1],repeat=2));pr2=np.array([(word if w else 1-word)*(.003 if r else .997) for w,r in pairs]);ct2=rng.multinomial(n-nn,pr2,size=sim)
   wref=ct[:,[j for j,(w,r,z) in enumerate(triples) if w and not r]].sum(1)+ct2[:,[j for j,(w,r) in enumerate(pairs) if w and not r]].sum(1);lref=ct[:,[j for j,(w,r,z) in enumerate(triples) if r and not w]].sum(1)+ct2[:,[j for j,(w,r) in enumerate(pairs) if r and not w]].sum(1);wnull=ct[:,[j for j,(w,r,z) in enumerate(triples) if w and not z]].sum(1);lnull=ct[:,[j for j,(w,r,z) in enumerate(triples) if z and not w]].sum(1)
   p=binom.sf(wref-1,wref+lref,.5);q=binom.sf(wnull-1,wnull+lnull,.5);prim.append((p,q))
  labels=collections.Counter()
  for i in range(sim):
   p=dict(stage='power',cells={a:dict(n=n,reference_p=float(prim[j][0][i]),null_p=float(prim[j][1][i]),shape=dict(planning_shape=False),corners=0) for j,a in enumerate(BUILT)})
   labels[V.finalize(p,folder)]+=1
  out[str(word)]=dict(branches={a:V.ev(labels[a],sim) for a in read(D/'PROTOCOL.json')['labels']},WORD_PARTIAL_or_better=V.ev(labels['WORD_CANDIDATE']+labels['WORD_PARTIAL'],sim),WORD_NONE=V.ev(labels['WORD_NONE'],sim),per_cell_both={a:V.ev(int(((prim[j][0]<.002)&(prim[j][1]<.002)).sum()),sim) for j,a in enumerate(BUILT)})
 high=out['0.015']['WORD_PARTIAL_or_better']['exact95'][0];low=out['0.001']['WORD_NONE']['exact95'][0];passed=high>=.80 and low>=.80
 pilot=read(D/'PILOT_COUNTS.json');rate=sum(pilot['actual'].values())/pilot['elapsed_seconds'];expected=8*2048+4*1024;forecast=expected/rate;save('POWER.json',dict(n=n,nulls=nn,simulations=sim,actual_finalizer=True,boundaries='POWER_BOUNDARY_CONTROLS.json',minimum_favourable_discordances=9,planning=dict(word_high=.015,word_low=.001,letter=.003,null=.0002,shape_false_conservative=True),coupling='independent Bernoulli cells; common arm draw within two paired comparisons; all4 built cells tested. H82 NOT_BUILT has no zero rows. Cross-cell coupling is a planning assumption.',points=out,gate=passed,lower95_high=high,lower95_low=low,forecast=dict(pilot_packets_per_second=rate,main_expected_packets=expected,main_seconds=forecast,main_twice_seconds=2*forecast)))
 s=state();s['powered']=passed;seal(s);save('MAIN_ALLOCATION.json',dict(n=2048,nulls=1024,report=256,shrink=False,built=BUILT,not_built=['H82_WP','H82_WF'],forecast_seconds=forecast,time_left_seconds=14400-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),reason='Full cohort fits measured rate with validation and delivery reserve; census continues even if unpowered.'));checkpoint('stage3_power',status='DONE',passed=passed,forecast_seconds=forecast)
if __name__=='__main__':run()
