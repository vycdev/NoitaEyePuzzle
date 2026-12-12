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


def best(b,key,lang):
    candidates = set(map(tuple,blocks(b)))
    assert candidates==set(map(tuple,arcs(b)))
    eligible = sorted(x for x in candidates if 4*hamming([b],[x])>=len(b)-26)
    size,freq,ctx = replay[lang]
    def score(row):
        y = [key[1]]+running.restore(running.ranks([row])[0],key[0])
        v = math.fsum(running.term(q,size,tables[lang]) for q in zip(y,y[1:],y[2:],y[3:]))
        z = bytes(audit.invert([row],key)[0])
        assert z==bytes(y)
        assert v==math.fsum(math.log((freq[z[i-3:i+1]]+1)/(ctx[z[i-3:i]]+size)
                                    if max(z[i-3:i+1])<size else 1e-9) for i in range(3,len(z)))
        return v
    x = max(eligible,key=score,default=None)
    return dict(total=len(candidates),eligible=len(eligible),choice=x)


def test(c):
    w,key,lang = c['wire'],c['key'],c['language']
    options = [best(b,key,lang) for b in w]
    x = [list(o.pop('choice') or []) for o in options]
    if not all(x):
        return dict(options=options)
    dist = samples.check_null(w,x)
    y = audit.invert(x,key)
    assert emit(y,key)==x==audit.forward(y,key)
    o = running.solve(x,tables)
    audit.verify(x,o,replay)
    return dict(options=options,distance=dist,wire=x,result=o,
                changes=[hamming([a],[b]) for a,b in zip(w,x)],
                nonletters=[sum(z>=running.PALETTES[lang] for z in b) for b in y])


if __name__=='__main__':
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    report = [test(c) for c in generate(books,'development',False)]
    write(OUT/'exchange.json',dict(cpu=time.process_time()-start,cases=report))
