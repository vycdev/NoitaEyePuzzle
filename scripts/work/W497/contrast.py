"""Distance and exact log-sum optimization over all-letter Euler twins."""
from draws import *
import trails
import time
from collections import Counter
import math
from itertools import product
from bisect import bisect_left
import euler_support as support


def distance_dp(options):
    counts = Counter({0:1})
    best = {0:(0,())}
    for rows in options:
        c,b = Counter(),{}
        for delta,value,row in rows:
            for d,freq in counts.items():
                c[d+delta] += freq
                s,w = best[d]
                b[d+delta] = max(b.get(d+delta,(-10**30,())),(s+value,(*w,row)))
        counts,best = c,b
    return sum(n for d,n in counts.items() if d>=199),max(x for d,x in best.items() if d>=199)


def half(groups):
    for item in product(*groups):
        yield sum(x[0] for x in item),(sum(x[1] for x in item),tuple(x[2] for x in item))


def independent(options):
    right = sorted(half(options[5:]))
    distances = [d for d,_ in right]
    maxima = [None]*len(right)
    top = (-10**30,())
    for i in reversed(range(len(right))):
        top = maxima[i] = max(top,right[i][1])
    best = (-10**30,())
    count = 0
    for d,(s,w) in half(options[:5]):
        j = bisect_left(distances,199-d)
        count += len(right)-j
        if j<len(right):
            y,q = maxima[j]
            best = max(best,(s+y,w+q))
    return count,best


def study(case,tables,replay):
    key,wire,lang = case['key'],case['wire'],case['language']
    options = []
    for b in wire:
        f,_ = trails.paths(b,audit.shift(key),False)
        choices = []
        for tail in f:
            row = tuple(b[:24])+tail
            text = audit.invert([row],key)[0]
            terms = [running.term(q,running.PALETTES[lang],tables[lang])
                     for q in zip(text,text[1:],text[2:],text[3:])]
            units = [x*2**64 for x in terms]
            assert all(y.is_integer() for y in units)
            choices.append((sum(x!=y for x,y in zip(row,b)),sum(map(int,units)),row))
        options.append(choices)
    qualified,(score,rows) = distance_dp(options)
    assert independent(options)==(qualified,(score,rows))
    candidate = list(map(list,rows))
    distance = samples.check_null(wire,candidate)
    den = math.prod(support.trail_count(b[24:]) for b in wire)
    lower = max(support.continued_lower_bound(wire,t['wire'])[0] for t in case['twins'])
    assert den>=lower>qualified
    result = running.solve(candidate,tables)
    audit.verify(candidate,result,replay)
    assert score/2**64/1000 == audit.score(audit.invert(candidate,key),replay[lang])
    print(lang,qualified,den,lower,qualified/(lower-1),distance,result['winners'])
    if result['offer']:
        for b in result['offer']['text']:
            print(''.join(running.ABC[x] for x in b))
    return dict(qualified=qualified,total=den,lower=lower,upper_probability=qualified/(lower-1),
                distance=distance,wire=candidate,planted_score=score/2**64/1000,
                winners=result['winners'],best=result['best'])


if __name__=='__main__':
    start = time.process_time()
    trails.deadline = start+300
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    cases = generate(books,'development',False)
    data = [study(cases[i],tables,replay) for i in [0,2]]
    write(OUT/'contrast.json',dict(data=data,cpu=time.process_time()-start))
