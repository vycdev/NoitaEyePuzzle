"""Recover the pilot receipt after JSON rejected NumPy integer scalar; no new plants."""
import step137 as m
from scipy.stats import binom
import numpy as np,time
from pathlib import Path
m.checkpoint('pilot receipt recovery before')
q=m.rows(m.GEN/'pilot_packets.jsonl');count=m.checktrip(q,True)
rng=np.random.default_rng(137800001);hits=0
for _ in range(10000):
 a,b,_=rng.multinomial(256,[.25,.05,.70]);n=int(a+b);k=min(int(a),int(b));p=min(1.,2*float(binom.cdf(k,n,.5))) if n else 1.;hits+=p<.01
lower=float(m.beta.ppf(.05,hits,10000-hits+1)) if hits else 0.
elapsed=m.datetime.datetime.now(m.datetime.timezone.utc).timestamp()-(m.GEN/'pilot_jobs.json').stat().st_mtime
ok=count>=8 and lower>=.90
m.write('PILOT.json',{'status':'PASS' if ok else 'STOP','trials':32,'requiring_repair':int(count),'mechanics_and_independent_checks':'PASS','power_hits':int(hits),'power_simulations':10000,'power_lower_one_sided_95':lower,'main_forecast_seconds_1_5x_conservative':elapsed*12,'pilot_elapsed_upper_bound_seconds':elapsed,'receipt_recovery':'initial serialization rejected NumPy int64; calculations rerun on same sealed pilot packets and fixed simulation seed; binomial CDF computes the identical two-sided symmetric exact test'})
m.checkpoint('pilot receipt recovered '+str(ok))
assert ok
