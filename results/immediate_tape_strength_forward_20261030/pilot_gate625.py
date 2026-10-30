import json,pathlib,time,datetime,math
import numpy as np
from scipy import stats
from analysis625 import read,score,writers,save,test
from slow625 import recount
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'
rows=json.loads((G/'pilot/scores.json').read_text()); by={(r['trial'],r['id']):r for r in rows}; ts=sorted(t for t,c in by if c=='core8')
d=np.array([by[t,'core8']['late']-by[t,'TC4']['late'] for t in ts]); residual=d-d.mean(); rng=np.random.default_rng(625400000); n=20000
# Identical scalar test and directional decision as main; all shifts use the same fixed resamples.
def verdict(a):
 r=test(a);return r['p_two_sided']<=.05, r['mean']<0 and r['p_two_sided']<=.05
z=residual[rng.integers(0,16,(n,32))]; counts=[0,0,0,0]
for row in z:
 two,neg=verdict(row);counts[0]+=two;counts[1]+=neg;counts[2]+=verdict(row-.015)[1];counts[3]+=verdict(row+.015)[1]
def wilson(k):
 p=k/n; z=stats.norm.ppf(.975); den=1+z*z/n; center=(p+z*z/(2*n))/den; half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den; return [center-half,center+half]
rates={name:{'count':int(k),'rate':k/n,'wilson95':wilson(k)} for name,k in zip(['two_sided_null','negative_null','negative_shift_power','positive_shift_promotion'],counts)}
t=time.monotonic()
for p in read(G/'pilot/packets.jsonl')[:24]:
 a=score(p);b=recount(p['S'],p['H']);assert all(a[k]==v for k,v in b.items())
slow=time.monotonic()-t;t=time.monotonic();writers(rows,G/'pilot/rebuild');final=time.monotonic()-t
for name in ('summary','comparisons','failure'):assert (G/'pilot/rebuild'/f'{name}.json').read_bytes()==(G/'pilot/tables'/f'{name}.json').read_bytes()
def real(name):return float((G/name).read_text().split()[1])
gen=real('pilot_generate.time');sc=real('pilot_score.time');forecast=2*(gen*40/16+sc*40/16+slow+2*final)
null=rates['two_sided_null']['wilson95'];power=rates['negative_shift_power']['wilson95'];elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime(2026,10,30,9,24,16,tzinfo=datetime.timezone.utc)).total_seconds()
status='UNPOWERED' if power[0]<.8 else 'CALIBRATION_FAILED' if null[0]<.035 or null[1]>.065 else 'BUDGET_STOP' if forecast+1200>5400 or elapsed+forecast+1200>10800 else 'PASS'
r={'status':status,'simulations':n,'seed':625400000,'differences':d.tolist(),'rates':rates,'forecast_seconds':forecast,'pilot_generate_seconds':gen,'pilot_score_seconds':sc,'slow_seconds':slow,'finalizer_seconds':final,'elapsed_seconds':elapsed,'assumptions':'independent normally distributed paired differences yield exact t null; empirical centered pilot differences, shared books and source/key priors condition this calibration; not uniform null validity'}
save(D/'PILOT_GATE.json',r);print(json.dumps(r,indent=2));assert status=='PASS'
