from common881 import *
from decision881 import *
import numpy as np
from scipy.stats import beta

def stream(p):return [json.loads(s)for s in Path(p).read_text().splitlines()]
def powerA():
 clock('A_power_before');pilot=read(D/'A_PILOT.json');fault=read(D/'A_FAULT_POWER4.json');forecast=pilot['seconds']*8;passed=fault['label']=='REBUILD_DISAGREES'and forecast<1500
 z=dict(pass_=passed,**{'pass':passed},fault_label=fault['label'],planned_n=1024,fault_cells=fault['groups'],forecast_seconds=forecast,pilot_seconds=pilot['seconds'],interpretation='Required actual1024-per-cell wrong-side legality mutant must reach REBUILD_DISAGREES; this is the stipulated instrument check, not universal statistical power for arbitrary small defects. Earlier weak/capped mutants retained separately.')
 write(D/'A_POWER.json',z);checkpoint('A_power_complete',**z)

def powerB():
 clock('B_power_before');tic=time.monotonic();rows=stream(G/'B_pilot/rows.jsonl');cells=['REAL','BIN_F','RUN_F','PAIR_F','SUM_F','NONE'];g={c:sorted([r for r in rows if r['cell']==c],key=lambda r:r['index'])for c in cells};plans=read(D/'B_PLANS.json')['cells'];rng=np.random.default_rng(seed('B-whole-rule-power'));iters=1000;counts=collections.Counter()
 point=[]
 for c in cells:
  n=1024 if c=='REAL'else 512
  for i in range(n):point.append(dict(g[c][i%128],index=i))
 expected=finalB(point,plans,dict(complete=True,powered=True))['label']
 for rep in range(iters):
  idx=np.empty(1024,dtype=np.int64)
  for phase in range(12):
   at=np.arange(phase,1024,12);pool=np.arange(phase,128,12);idx[at]=rng.choice(pool,len(at))
  rr=[]
  for c in cells:
   n=1024 if c=='REAL'else 512
   rr.extend(dict(cell=c,index=i,LATE5=g[c][j]['LATE5'],CMm5=g[c][j]['CMm5'],S2=g[c][j]['S2'],S2_band=g[c][j]['S2_band'],bins=g[c][j]['bins'],gap_counts=g[c][j]['gap_counts'],JOINT51=g[c][j]['JOINT51'],first_fail=g[c][j]['first_fail'])for i,j in enumerate(idx[:n]))
  counts[finalB(rr,plans,dict(complete=True,powered=True))['label']]+=1
 k=counts[expected];lower=float(beta.ppf(.025,k,iters-k+1))if k else 0;forecast=read(D/'B_PILOT.json')['seconds']*(3584/768);passed=k/iters>=.8 and forecast<1800
 z=dict(**{'pass':passed},expected=expected,counts=dict(counts),power=k/iters,lower95=lower,n=iters,main_forecast_seconds=forecast,interpretation='Conditional whole-first-match-label stability from measured128 paired trial tuples, joint resampling within12 book/language phases, actual1024/512 allocation and875 randomized half-rate test. Matching is fixed from pre-text bank; no uniform-power claim near boundaries. Only the measured point alternative is live; all simulated competing label frequencies are listed.',seconds=time.monotonic()-tic)
 write(D/'B_POWER.json',z);checkpoint('B_power_complete',**z)
if __name__=='__main__':powerA()if sys.argv[1]=='A'else powerB()
