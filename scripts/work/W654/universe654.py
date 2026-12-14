"""All short observations, including unreachable ones, on a five-card model."""
from itertools import product, permutations
from collections import defaultdict, Counter
from common654 import solve, cpu, save, digest, restore
import forward654 as f
import reverse654 as bmod

def canon(w):
    names={}
    return tuple(names.setdefault(x,len(names)) for x in w)

def physical(m):
    truth=defaultdict(set)
    keys=0
    for nonspace in [2,3]:
        if m[nonspace]==4 or m[0]==4: continue
        for d in permutations(range(5)):
            keys+=1
            rows=[]
            for w in product(range(2),repeat=3):
                deck=list(d)
                wire=[]
                for t in w:
                    wire.append(deck[0 if t==1 else nonspace])
                    deck.append(deck.pop(0))
                    if t==1: deck=[deck[x] for x in m]
                rows.append((w,wire))
            for (a,u),(c,v) in product(rows,repeat=2):
                signature=canon(u+v)
                for j,t in enumerate(a):
                    truth[c,signature].add((a[:j]+a[j+1:],j,t))
    return truth,keys

def method(module,m,wires,short):
    answers={}
    for full in product(range(2),repeat=3):
        for wire in wires:
            observed=[list(wire[:3]),list(wire[3:])]
            hits=module.solve_panel([[],list(full)],observed,0,short,m,2,0)
            if hits:
                answers[full,wire]={(short[z],j,t) for z,j,t in hits}
                for (z,j,t),w in hits.items():
                    p=dict(crib=[restore(short[z],j,t),list(full)],glyphs=observed)
                    solve.replay(p,m,w)
    return answers

def run():
    start=cpu()
    # Swapping the two panels preserves reset and common key constraints.
    # Solve one damaged-first representative and count both ordered cases.
    wires=sorted({canon(x) for x in product(range(5),repeat=6)})
    short=list(product(range(2),repeat=2))
    assert len(wires)==202
    totals=Counter()
    runs=[]
    for m in permutations(range(5)):
        (truth,keys),t=solve.timed(physical,m,limit=30)
        A,a=solve.timed(method,f,m,wires,short,limit=30)
        B,b=solve.timed(method,bmod,m,wires,short,limit=30)
        assert truth==A==B
        pos=2*sum(map(len,A.values()))
        nonempty=2*sum(len({w for w,j,t in vals}) for vals in A.values())
        obs=2*8*len(wires)*4
        totals.update(keys=keys,moves=1,observations=obs,nonempty=nonempty,
                      positive=pos,negative=obs*6-pos)
        runs.append([m,keys,nonempty,pos,t,a,b,digest(sorted((key,sorted(vals)) for key,vals in A.items()))])
        if len(runs)%30==0: print(len(runs),totals,cpu()-start,flush=True)
    save('universe.json',dict(cpu=cpu()-start,totals=totals,runs=runs))
if __name__=='__main__': run()
