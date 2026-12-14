"""Recover extremal witness paths independently. Enumerate matrix periods."""
from collections import Counter
import itertools
import time
from draws import *


def witness(n,a,b,coord,d):
    delta = [0]*n
    delta[coord+1]=d
    dif = running.mix(delta[1:],(a,b))
    # Work with actual predecessor deletion lists and base-83 output pairs.
    parent = []
    cost = {(66,66):0}
    for t,h in enumerate(dif,1):
        choices = {}
        for (u,v),old in cost.items():
            for i,x in enumerate(audit.CHART[u]):
                y = audit.CHART[v][(i+h)%82]
                item = (old+(x!=y),u,v)
                if (x,y) not in choices or item<choices[x,y]:
                    choices[x,y]=item
        parent.append(choices)
        cost = {k:v[0] for k,v in choices.items()}
    end = min(cost,key=cost.get)
    route = [end]
    for layer in reversed(parent):
        route.append(layer[route[-1]][1:])
    wire = [list(w) for w in zip(*route[::-1])]
    text = audit.invert(wire,(a,b,0))
    assert [(y-x)%82 for x,y in zip(*text)]==delta
    assert emit(text,(a,b,0))==wire==audit.forward(text,(a,b,0))
    assert hamming(wire[:1],wire[1:])==cost[end]
    return cost[end],text


def periods(a,b):
    # The orbit of both basis vectors determines the matrix.
    def step(v):
        x,y=v
        r=(x+a*y)%82
        return r,(y+b*r)%82
    def orbit(v):
        w=step(v)
        k=1
        while w!=v:
            w=step(w)
            k+=1
            assert k<=82**2
        return k
    import math
    first,second = orbit((1,0)),orbit((0,1))
    period = first*second//math.gcd(first,second)
    m = (1,a,b,1+a*b)
    current = (1,0,0,1)
    for i in range(1,period+1):
        current = tuple(sum(current[2*r+j]*m[j*2+c] for j in (0,1))%82
                        for r in (0,1) for c in (0,1))
        assert (current==(1,0,0,1))==(i==period)
    return period


def main():
    start=time.process_time()
    rows = [list(map(int,s.split())) for s in (BULK/'costs').read_text().splitlines()]
    assert len(rows)==64*2*41
    assert [r[:4] for r in rows]==[[*p,i,d] for p in running.PAIRS
                                    for i in range(2) for d in range(1,42)]
    result=[]
    for i,n in enumerate(LENGTHS):
        j=4+2*i
        dist=Counter()
        for row in rows:
            dist[row[j]]+=1 if row[3]==41 else 2
        low=min(dist)
        key=min(r[:4] for r in rows if r[j]==low)
        got,text=witness(n,*key)
        assert got==low
        loose=sum(r[j]!=r[j+1] for r in rows)
        print(n,low,key,max(dist),loose,flush=True)
        result.append(dict(n=n,hist=dist,witness=text,key=key,loose=loose))
    per = [periods(*p) for p in running.PAIRS]
    print(Counter(per))
    write(OUT/'propagate.json',dict(cpu=time.process_time()-start,periods=per,
                                    costs=pin(BULK/'costs'),rows=result))


if __name__=='__main__':
    main()
