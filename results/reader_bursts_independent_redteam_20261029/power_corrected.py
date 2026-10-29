import json, math, time
from pathlib import Path
import numpy as np
from scipy.special import ndtr
P=Path(__file__).resolve().parent
x=json.loads((P/'PILOT_CORRECTED_TABLE.json').read_text());d=np.array([v for _,v in x['paired']]);rng=np.random.default_rng(339010000); t=time.monotonic();passn=0; ties=0
for _ in range(1000):
    sample=np.concatenate([rng.choice(d[::2],1000),rng.choice(d[1::2],1000)])
    total=int(sample.sum()); denom=math.sqrt(float(sample@sample)); ties+=int(total==0)
    # Paired random signs: E=0 and variance=sum(d^2), continuity-corrected normal tail.
    p=1. if denom==0 else min(1.,2*float(ndtr(-max(0,abs(total)-1)/denom)))
    passn+=p<.01
cells=x['cells'];k0=[q for q in cells if q['cell']=='k0'];control=all(q['any13']==q['n'] and q['return13']==0 and q['mask']==0 and not q['spectrum'] for q in k0)
forecast=2*(4.404*2000/128*2+10)
out={'replicates':128,'pairs':2688,'power':passn/1000,'bootstrap_resolution':.001,'ties':ties,'pilot_zero_paired_differences':int((d==0).sum()),'pilot_mean_difference':float(d.mean()),'pilot_languages':[float(d[::2].mean()),float(d[1::2].mean())],'k0_exact':control,'forecast_seconds_2x':forecast,'timing_seconds':time.monotonic()-t,'method':'1000 stratified whole-replicate bootstrap draws; paired random-sign normal approximation with continuity correction, no exact permutation p-value or finite null p-grid asserted'}
(P/'POWER_CORRECTED.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
