import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare755 import *
def power():
 clock('power_before');real=readrows(G/'rectangle_rows.jsonl');n=json.loads((D/'SCREEN.json').read_text())['selected_per_language'];rng=np.random.default_rng(755970001);pools={}
 for l in LANGS:
  a=matrix(real,l,'E8');pools[l]=(a-a.mean(0)-a.mean(1)[:,None]+a.mean()).ravel()
 st=dict(controls_done=True,complete=True,instrument=True,logic_repairs=0,no_value_repairs=0,formatting_repairs=0);out={};raw=[]
 # No fitted model: exchange actual double-centered packet residuals and add the stated constant arm shift.
 for shift in [.07,.05]:
  yes=0;labels=collections.Counter()
  for b in range(500):
   mats={l:(rng.choice(pools[l],(32,n))+.4-shift,rng.choice(pools[l],(32,n))+.4) for l in LANGS};z=paired_stats(mats,seed=755975000+b,reps=199,perms=10000);z.update(confirmed=0,calibrated=False,pooled_SD95=[0,.1]);label=finalizer(z,st);yes+=label=='LATE_KEYS';labels[label]+=1;raw.append({'shift':shift,'rep':b,'label':label,'statistics':z})
  out[str(shift)]={'reps':500,'LATE_KEYS':yes,'power':yes/500,'exact95':A.interval(yes,500),'labels':dict(labels),'scope':'conditional on controls/pilot/spike passing; residual-exchange held-out alternative, full real finalizer; no tail credit'};print('late power',shift,yes,flush=True)
 # Exact conditional key test power under two explicitly stated Bernoulli dependence extremes.
 cp={}
 for coupling in ['independent_cells','perfect_within_key']:
  yes=0
  for b in range(1000):
   if coupling=='independent_cells':mats={l:(rng.binomial(1,.10,(32,32)),rng.binomial(1,.05,(32,32))) for l in LANGS}
   else:mats={l:(np.tile(rng.binomial(1,.10,32),(32,1)),np.tile(rng.binomial(1,.05,32),(32,1))) for l in LANGS}
   cr=corner_result(mats);yes+=cr['label']=='CORNER_KEYED'
  cp[coupling]={'reps':1000,'power':yes/1000,'exact95':A.interval(yes,1000),'selected_rate':.10,'control_rate':.05}
 save('POWER.json',{'late':out,'corner':cp,'instrument_power':out['0.07']['power']>=.70,'seed':755970001,'scope':'finite simulated alternatives; not all possible rare-key/source laws'});save('generated/power_replicates.json',raw);clock('power_checkpoint');return out
 if False:pass
if __name__=='__main__':power()
