"""Minimum substitution counts for the necessary quotient condition only."""
from functools import lru_cache
from itertools import product
import json
from time import perf_counter
from physical import OUT, physical, LABELS

ALL = range(83)
DIGITS = list(product(range(5),repeat=3))[:83]


@lru_cache(None)
def cost(x,y,physical_cost):
    if physical_cost:
        return sum(a!=b for a,b in zip(DIGITS[x],DIGITS[y]))
    return int(x!=y)


def forward(row,m,d):
    last = {66:0}
    for t,x in enumerate(row[1:],1):
        curr = {}
        for a,w in last.items():
            chart = list(ALL)
            chart.remove(a)
            for i in range(m):
                z = chart[(17*t+i)%82]
                curr[z] = min(curr.get(z,10000),w+cost(z,x,d))
        last = curr
    return min(last.values())


def reverse(row,m,d):
    # For prospective label z the previous label was either smaller or larger.
    # A smaller predecessor makes the rank z-1. A larger one makes it z.
    tail = [0]*83
    for t in range(len(row)-1,0,-1):
        x = row[t]
        prev = [10000]*83
        for z in ALL:
            c = sum((x//s)%5!=(z//s)%5 for s in (1,5,25)) if d else int(z!=x)
            val = tail[z]+c
            for a in range(z) if (z-1-17*t)%82<m else ():
                prev[a] = min(prev[a],val)
            for a in range(z+1,83) if (z-17*t)%82<m else ():
                prev[a] = min(prev[a],val)
        tail = prev
    return tail[66]


def brute(row,m,d):
    best = 10000
    for seq in product(ALL,repeat=len(row)-1):
        p = (66,)+seq
        if all(a!=z and (z-(a<z)-17*i)%82<m for i,(a,z) in enumerate(zip(p,p[1:]),1)):
            best = min(best,sum(cost(x,y,d) for x,y in zip(row,p)))
    return best


def control(m,d):
    checked = 0
    for a,b in product([0,16,17,42,66,82],repeat=2):
        if a==66 or a==b:
            continue
        row = [66,a,b]
        assert brute(row,m,d)==forward(row,m,d)==reverse(row,m,d)
        checked += 1
    row = [66]
    for i in range(1,136):
        k = (17*i+(m-1)*(i%2))%82
        row.append(k+(k>=row[-1]))
    assert forward(row,m,d)==reverse(row,m,d)==0
    return checked


def main():
    start = perf_counter()
    _,wire,pin = physical()
    result = dict(wire=pin,exhaustive=0,panels={})
    for m in (26,30):
        for d in (False,True):
            result['exhaustive'] += control(m,d)
            col = ('EN' if m==26 else 'FI')+('_eyes' if d else '_cells')
            for name,b in zip(LABELS,wire):
                val = forward(b,m,d)
                assert val==reverse(b,m,d)
                result['panels'].setdefault(name,{})[col] = val
    result['sum'] = {k:sum(r[k] for r in result['panels'].values())
                     for k in result['panels']['E1']}
    result['seconds'] = perf_counter()-start
    with (OUT/'distance.json').open('x') as f:
        print(json.dumps(result),file=f)
    print(result)


if __name__=='__main__':
    main()
