"""One path exchange per body. Maximize language only in this adversarial control."""
import time
import math
from collections import Counter,defaultdict
from itertools import combinations
from draws import *


def blocks(b):
    pos = defaultdict(list)
    for i in range(24,len(b)):
        pos[b[i]].append(i)
    for group in pos.values():
        for i,k in combinations(group,2):
            for j in range(i+1,k+1):
                for l in pos[b[j]]:
                    if l>k:
                        yield b[:i+1]+b[k+1:l+1]+b[j+1:k+1]+b[i+1:j+1]+b[l+1:]


def arcs(b):
    edges = list(zip(b,b[1:]))
    intervals = defaultdict(list)
    for i,j in combinations(range(24,len(b)),2):
        intervals[b[i],b[j]].append((i,j))
    for group in intervals.values():
        for (i,j),(k,l) in combinations(group,2):
            if k>=j:
                path = edges[:i]+edges[k:l]+edges[j:k]+edges[i:j]+edges[l:]
                assert all(x[1]==y[0] for x,y in zip(path,path[1:]))
                yield [b[0]]+[x[1] for x in path]


def best(b,key,lang,i,j):
    candidates = set(map(tuple,blocks(b)))
    assert candidates==set(map(tuple,arcs(b)))
    eligible = sorted(x for x in candidates if 4*hamming([b],[x])>=len(b)-26)
    size,freq,ctx = replay[lang]
    def score(row):
        y = [key[2]]+running.restore(running.ranks([row])[0],key[:2])
        v = math.fsum(running.term(q,size,tables[lang]) for q in zip(y,y[1:],y[2:],y[3:]))
        z = bytes(audit.invert([row],key)[0])
        assert z==bytes(y)
        assert v==math.fsum(math.log((freq[z[i-3:i+1]]+1)/(ctx[z[i-3:i]]+size)
                                    if max(z[i-3:i+1])<size else 1e-9) for i in range(3,len(z)))
        return v
    x = max(eligible,key=score,default=None)
    blind = rng_for('W574','exchange',i,j).choice(eligible) if eligible else None
    good = sum(max(audit.invert([e],key)[0])<size for e in eligible)
    original = audit.invert([b],key)[0]
    def common(row):
        return next((t for t,(x,y) in enumerate(zip(original,audit.invert([row],key)[0])) if x!=y),len(b))
    prefix = max(eligible,key=common,default=None)
    return dict(total=len(candidates),eligible=len(eligible),letters=good,best=x,random=blind,prefix=prefix)


def span(a,b):
    run = longest = 0
    for x,y in zip(a,b):
        run = run+1 if x==y else 0
        longest = max(longest,run)
    return longest


def test(i,c):
    w,key,lang = c['wire'],c['key'],c['language']
    options = [best(b,key,lang,i,j) for j,b in enumerate(w)]
    rows = {}
    for arm in ('best','random','prefix'):
        x = [list(o.pop(arm) or []) for o in options]
        if not all(x):
            continue
        dist = samples.check_null(w,x)
        y = audit.invert(x,key)
        assert emit(y,key)==x==audit.forward(y,key)
        o = running.solve(x,tables)
        audit.verify(x,o,replay)
        rows[arm] = dict(distance=dist,wire=x,result=o,
                changes=[hamming([a],[b]) for a,b in zip(w,x)],
                spans=[span(a,b) for a,b in zip(c['plain'],y)],
                nonletters=[sum(z>=running.PALETTES[lang] for z in b) for b in y])
    return dict(options=options,arms=rows)


if __name__=='__main__':
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    report = [test(i,c) for i,c in enumerate(generate(books,'development',False))]
    write(OUT/'exchange.json',dict(cpu=time.process_time()-start,cases=report))
