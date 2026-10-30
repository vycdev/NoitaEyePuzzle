import time,json,pathlib,datetime,math
import numpy as np
from scipy import stats
from analysis607 import read,score,writers,save
from slow607 import recount
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';q=read(G/'pilot/packets.jsonl');rows=json.loads((G/'pilot/scores.json').read_text());by={(r['trial'],r['id']):r for r in rows};ts=sorted(t for t,c in by if c=='core8');d=np.array([by[t,'core8']['late']-by[t,'TC4']['late'] for t in ts]);resid=d-d.mean();rng=np.random.default_rng(607400000);z=resid[rng.integers(0,16,(10000,32))];crit=stats.t.ppf(.975,31)
def passing(a):return np.abs(a.mean(axis=1))/(a.std(axis=1,ddof=1)/np.sqrt(32))>crit
null=int(passing(z).sum());power=int(passing(z-.015).sum())
def ci(k):return list(map(float,stats.binomtest(k,10000).proportion_ci(confidence_level=.95)))
t=time.monotonic()
for p in q[:24]:
 a=score(p);b=recount(p['S'],p['H'])
 for k,v in b.items():assert a[k]==v,(p['trial'],p['id'],k)
slow=time.monotonic()-t
t=time.monotonic();writers(rows,G/'pilot/rebuild');final=time.monotonic()-t
for name in ('summary','comparisons','failure'):assert (G/'pilot/rebuild'/f'{name}.json').read_bytes()==(G/'pilot/tables'/f'{name}.json').read_bytes()
def real(name):return float((G/name).read_text().split()[1])
gen=real('pilot_generate.time');sc=real('pilot_score.time')
# Explicitly cost 32 main plus 8 regenerated blocks; all packet scores and
# inverse roundtrips, slow recount for 8 blocks, two table finalizations.
forecast=2*(gen*40/16+sc*40/16+slow+final*2)
status='PASS' if power>=8000 and null<=500 and forecast+1200<=5400 else ('UNPOWERED' if power<8000 or null>500 else 'BUDGET_STOP')
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':status,'pilot_blocks':16,'differences':d.tolist(),'simulations':10000,'power':power/10000,'power_ci95':ci(power),'null_size':null/10000,'null_size_ci95':ci(null),'seed':607400000,'pilot_generation_seconds':gen,'pilot_scoring_roundtrip_seconds':sc,'slow_24_packets_seconds':slow,'finalizer_seconds':final,'doubled_forecast_seconds':forecast,'delivery_reserve_seconds':1200,'forecast_limit_including_reserve':5400,'formula':'2*(pilot_generate*40/16 + pilot_score*40/16 + slow_24_packets + 2*finalizer)','assumptions':'empirical centered pilot block residuals represent main block differences; t intervals assume approximate symmetry and appropriate block independence; books are shared, not independent book draws'}
save(D/'PILOT_GATE.json',r);print(json.dumps(r,indent=2));assert status=='PASS'
