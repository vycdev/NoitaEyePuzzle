"""Fit marginal composite scores with separate conditioning normalization."""
import json
import sys
import time
from collections import Counter
from math import isclose, log
from moments import ARMS, parameters, pools, generate, rng_for
from profile_law import addhist, brute, cover, joint
from screen import L, OUT, LANG

ALL = ARMS+['uniform']
FLOOR = 1e-9
NORM = 1+FLOOR*sum(d+1 for d in range(1,84))


def fit(lang,arm,texts,par):
    start = time.perf_counter()
    mass = [Counter() for n in L]
    total = 0
    prob = 0
    for i in range(4096 if arm!='uniform' else 1):
        if arm=='uniform':
            words = ['A'*n for n in L]
            banks = [{'A':83} for w in words]
        else:
            words = generate(rng_for(lang+'-profile-train',i),texts[:16])
            banks = [pools(w,arm,par) for w in words]
            if None in banks:
                continue
        miss = [addhist(table,joint(w,b,True)) for table,w,b in zip(mass,words,banks)]
        prob += cover(miss)
        total += 1
        if (i+1)%1024==0:
            print(lang,arm,i+1,round(time.perf_counter()-start,1),flush=True)
    assert all(isclose(sum(t.values()),total,rel_tol=1e-10) for t in mass)
    # Store only cells changing smoothed probabilities by > 1e-12 relative.
    scores = [{k:log((p/total+FLOOR)/NORM) for k,p in t.items() if p/total>1e-21} for t in mass]
    print(lang,arm,total,prob/total,sum(map(len,scores)),flush=True)
    return dict(training=total,acceptance=prob/total,logp=scores,seconds=time.perf_counter()-start)


def main(lang):
    assert lang in LANG
    t = time.perf_counter()
    texts,par = parameters(lang)
    report = dict(brute=brute(),floor=log(FLOOR/NORM))
    for arm in ALL:
        model = fit(lang,arm,texts,par)
        report[arm] = {key:v for key,v in model.items() if key!='logp'}
        # Separate files by arm to respect the per-file limit.
        data = json.dumps(model,separators=(',',':'))+'\n'
        assert len(data)<1048576
        (OUT/f'{lang}-{arm}.json').write_text(data)
    report['seconds'] = time.perf_counter()-t
    (OUT/f'{lang}-fit.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main(sys.argv[1])
