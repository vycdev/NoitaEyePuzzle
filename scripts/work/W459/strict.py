"""Restrict even the rarity filter to free training cells. Independent refit."""
from collections import Counter
import json
import random
from time import perf_counter
from audit import rebuild, replay
from screen import OUT, FREE, MID, START, fit, evaluate, shuffle, L


def histogram(a):
    return Counter(a[j][i] for j in range(6) for i in FREE[j])


if __name__ == '__main__':
    begin = perf_counter()
    meta = json.loads((OUT/'plants.json').read_text())
    packets = list(rebuild(meta,L))
    rates = [histogram(a)[c] for _,arm,a,res in packets if arm=='D' for c in res]
    limits = [sum(map(len,FREE[:6]))//83,max(rates)]
    results = {}
    print(min(rates),limits,flush=True)
    for idx,(name,arm,a,res) in enumerate(packets):
        rng = random.Random(459000+idx)
        hist = histogram(a)
        records = []
        active = []
        for limit in limits:
            eligible = {c for c,n in hist.items() if min(rates)<=n<=limit}
            chosen = fit(a,eligible)
            ev = evaluate(a,chosen)
            record = dict(score=ev['score'],chosen=list(chosen),
                          true=len(set(res)&set(chosen)),rank=1 if ev['score'] else 1000)
            ref = replay(a,eligible,MID,START)
            assert ref['score']==ev['score'] and list(ref['chosen'])==list(chosen)
            if ev['score']:
                active.append((record,eligible))
            records.append(record)
        if active:
            for _ in range(999):
                shuffle(a,rng)
                for record,eligible in active:
                    score = evaluate(a,fit(a,eligible))['score']
                    assert replay(a,eligible,MID,START)['score']==score
                    record['rank'] += score>=record['score']
        results[name+arm] = records
    for i,limit in enumerate(limits):
        for lang in meta:
            for arm in 'DOA':
                vs = [r[i] for k,r in results.items() if k.startswith(lang) and k.endswith(arm)]
                print(limit,lang,arm,sum(v['rank']<=50 for v in vs),
                      sum(v['true'] for v in vs),sum(v['score']>0 for v in vs))
    (OUT/'strict.json').write_text(json.dumps(dict(rates=Counter(rates),limits=limits,results=results)))
    print(perf_counter()-begin)
