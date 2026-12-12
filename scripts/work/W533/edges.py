"""Interventions on the original development draws. Condition on language and difference."""
import time
import math
from collections import Counter
import paired
from draws import *


def cuts(tails,shifts,logp,heads):
    values = {}
    for d in shifts:
        # only three circular suffix quads are lost at this cut
        triples = [tuple(x[len(x)//2+d:len(x)//2+d+3]) for x in tails]
        lost = [logp(tuple(x[i:i+4])) for x in tails
                for i in range(len(x)//2+d-3,len(x)//2+d)]
        values[d] = max(map(sum,zip(*map(heads,triples))))-math.fsum(lost)
    return values


def direct(tails,shifts,table):
    size,freq,ctx = table
    def val(q):
        return math.log((1+freq[q])/(size+ctx[q[:3]]))
    totals = {}
    for d in shifts:
        rows = [bytes(x[d:]+x[:d]) for x in tails]
        fixed = [val(x[i:i+4]) for x in rows for i in range(len(x)-3)]
        totals[d] = max(math.fsum(fixed+[val(bytes([h])+x[:3]) for x in rows])
                        for h in range(size))
    return totals


def study(lang,band):
    data = read(OUT/f'paired_{lang}_{band.start}.json')
    starts = samples.Starts(books[lang],band)
    funcs = paired.build(tables)[int(lang=='FI')]
    results = {}
    delta = 0
    mismatches = [0,0]
    for c in data['cases']:
        i = c['index']
        seed = ['W533','paired',i,lang,band.start]
        gen = proposals(starts,seed)
        for _ in range(c['attempt']):
            natural = next(gen)
        text = natural['plain']
        (u,v),h = c['key']
        assert h==text[0][0]
        _,donor = starts.window(h,24,natural['windows'],rng_for(*seed,'donor',c['attempt']))
        shifts = range(-min(u,v),16-max(u,v))
        menu = [(0,0)]+[(s,t) for n in range(1,19) for s,t in [(n,0),(0,n),(n,n)]]+[(23,0)]
        for s,t in menu:
            tails = [donor[1:s+1]+b[s+1:len(b)-t]+donor[24-t:] for b in text]
            if (s,t) in [(0,0),(23,0)]:
                assert samples.full(emit([[h]+x for x in tails],c['key']))
            boundary = [x[-18:]+x[:18] for x in tails]
            vals = cuts(boundary,shifts,*funcs)
            diff = {k:v-vals[0] for k,v in vals.items()}
            if s==18 and not t:
                reference = diff
            if s==23:
                assert reference==diff
            if i<2:
                literal = direct(tails,shifts,replay[lang])
                delta = max(delta,max(abs(literal[d]-literal[0]-diff[d]) for d in shifts))
                assert delta<1e-8
            top = max(diff.values())
            keys = [d for d in shifts if top-diff[d]<1e-8]
            label = 'tie' if len(keys)>1 else 'win' if keys==[0] else 'positive' if keys[0]>0 else 'negative'
            results.setdefault(f'{s},{t}',Counter())[label]+=1
            if s in [0,23] and not t:
                j = int(s>0)
                mismatches[j] += (label=='win')!=c['arms'][j]['diag']
    return dict(lang=lang,start=band.start,results=results,delta=delta,mismatches=mismatches)


if __name__=='__main__':
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    report = []
    for lang in ['EN','FI']:
        for band in DEVELOPMENT:
            report.append(study(lang,band))
            print(lang,band,report[-1]['delta'],flush=True)
    write(OUT/'edges.json',dict(cases=report,cpu=time.process_time()-start))
