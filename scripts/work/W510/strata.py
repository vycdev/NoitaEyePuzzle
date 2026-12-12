"""Fresh starts in all 34 runos, trained on primary cases only."""
import json
import math
import time
from collections import Counter
from statistics import mean, stdev
from screen import (OUT, ARMS, LANG, L, save, rng_for, generate, source, allocate,
                    replay_allocation, emit, occupancy, features, distance)

RIVALS = ['static','expected','ranked']
MODES = ['all','means','within']


def models(lang):
    data = json.loads((OUT/(lang+'.json')).read_text())
    rows = [list(map(features,g)) for g in data]
    stats = json.loads((OUT/'calibration.json').read_text())[lang]['stats']
    sd = stats['sd']
    within = [math.sqrt(mean(stdev(x[k] for x in g[:256])**2 for g in rows)) for k in range(4)]
    models = {}
    for mode,s in zip(MODES,[sd,sd[:2],within]):
        center = stats['centers']
        radius = sorted(distance(x,center[0],s) for x in rows[0][256:])[243]
        models[mode] = center,s,radius
    return models


def decision(x,model):
    centers,s,radius = model
    ds = [distance(x,c,s) for c in centers]
    linear = [sum(b*(2*a-b)/w**2 for a,b,w in zip(x,c,s)) for c in centers]
    pred = ds.index(min(ds))
    assert pred==linear.index(max(linear))
    return pred, ds[0]<radius


def budgets(word,arm,freq,alphabet):
    if arm in ('scaled','fixed'):
        b = allocate(word,freq,arm)
        assert b == replay_allocation(word,freq,arm)
        return b[0]
    if arm=='uniform':
        return {}
    if arm=='ranked':
        sizes = sorted([min(5,math.ceil(f/3)) for f in Counter(word).values()],reverse=True)
        assert sum(sizes)<=83
        letters = sorted(set(word),key=lambda c:(-freq[c],c))
        b = dict(zip(letters,sizes))
        check = sorted([1+sum(word.count(c)>t for t in (3,6,9,12)) for c in set(word)],reverse=True)
        assert [b[c] for c in sorted(sorted(set(word)),key=freq.__getitem__,reverse=True)]==check
    else:
        n = 114 if arm=='static' else len(word)
        t = sum(freq.values())
        b = {c:min(5,max(1,math.ceil(n*freq[c]/(3*t)))) for c in alphabet}
        assert all(b[c]==1+sum(n*freq[c]>3*i*t for i in range(1,5)) for c in alphabet)
    doubles = {a for a,d in zip(word,word[1:]) if a==d}
    for c in doubles:
        b[c] = max(2,b[c])
    assert sum(b.values())<=83 and all(b[c]>=1+int(c+c in word) for c in word)
    return b


def check_arm(lang,arm,texts,freq,alphabet,frozen):
    counts = {m:[] for m in frozen}
    xs = []
    attempts = []
    i = 0
    for verse in texts:
        block = {m:[0]*5 for m in frozen}
        passed = 0
        start = i
        while passed<32:
            assert i<10000
            rng = rng_for(f'{lang}-strata-{arm}',i)
            i += 1
            words = generate(rng,[verse]) if arm!='uniform' else [' '*n for n in L]
            rows = [emit(rng,w,budgets(w,arm,freq,alphabet)) for w in words]
            if len(set(b''.join(rows)))!=83:
                continue
            x = features(list(map(occupancy,rows)))
            xs.append(x)
            passed += 1
            for m,model in frozen.items():
                a,inside = decision(x,model)
                block[m][a] += 1
                block[m][3] += inside
                block[m][4] += a==0 and inside
        attempts.append(i-start)
        for m in frozen:
            counts[m].append(block[m])
    totals = {m:list(map(sum,zip(*blocks))) for m,blocks in counts.items()}
    print(lang,arm,i,totals,flush=True)
    return dict(proposals=i,attempts=attempts,counts=counts,totals=totals,means=list(map(mean,zip(*xs))))


if __name__=='__main__':
    start = time.perf_counter()
    report = {}
    for lang in LANG:
        frozen = models(lang)
        texts,freq,pin = source(lang)
        alphabet = sorted(set(freq).union(''.join(texts)))
        report[lang] = {arm:check_arm(lang,arm,texts,freq,alphabet,frozen) for arm in ARMS+RIVALS}
        report[lang]['radii'] = {m:vals[2] for m,vals in frozen.items()}
    report['seconds'] = time.perf_counter()-start
    save('strata',report)
