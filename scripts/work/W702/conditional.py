"""Finite conditional expectation and small exhaustive checks."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product, combinations
import json
from math import perm, sqrt
from random import Random
import time

import numpy as np
from replay import brute, eligible, layout, positions, read_eyes, OUT, A9, NAMES
from screen import score


def signature(row,tail):
    components=[]
    for a,b in zip(row[:3],row[3:6]):
        block={a,b}
        other=[]
        for seen in components:
            if block.isdisjoint(seen):
                other.append(seen)
            else:
                block.update(seen)
        components=other+[block]
    def atom(block):
        fixed=tuple(sorted(tail[v] for v in block if v in tail))
        return len(block)-len(fixed),fixed
    return tuple(sorted(map(atom,components)))


@lru_cache(None)
def free_count(sizes,caps):
    if not sizes:
        return 1
    k=sizes[0]
    total=0
    for v,m in Counter(caps).items():
        if v>=k:
            rem=list(caps)
            rem[rem.index(v)]-=k
            total+=m*perm(v,k)*free_count(sizes[1:],tuple(sorted(rem)))
    return total


@lru_cache(None)
def probability(sig,tail_groups,capacities):
    caps=list(capacities)
    left=[]
    num=1
    heads=0
    for k,fixed in sig:
        heads+=k
        if not fixed:
            left.append(k)
            continue
        a=tail_groups[fixed[0]]
        if any(tail_groups[j]!=a for j in fixed) or caps[a]<k:
            return Fraction(0)
        num*=perm(caps[a],k)
        caps[a]-=k
    num*=free_count(tuple(left),tuple(sorted(caps)))
    return Fraction(num,perm(sum(capacities),heads))


def check():
    tiny=0
    # Six labels, four free slots. Test all triples of unordered distinct pairs
    # (including repeated edges), both matching and conflicting fixed groups.
    for slots in ((0,0,1,1,0,1),(0,1,2,2,1,1),(0,0,0,1,2,2)):
        caps=tuple(slots[:4].count(i) for i in range(max(slots)+1))
        assignments=[v+slots[4:] for v in permutations(slots[:4])]
        for edges in product(combinations(range(6),2),repeat=3):
            sig=signature(sum(zip(*edges),()),{4:0,5:1})
            good=sum(all(v[a]==v[b] for a,b in edges) for v in assignments)
            assert probability(sig,slots[4:],caps)==Fraction(good,len(assignments))
            tiny+=1
    # Exercise all 8 masks on overlapping raw matches and empty/short panels.
    rng=Random(702)
    x=[[0,1,2,0,1,2,0,1]]+[[i if (mask>>i)&1 else i+3 for i in range(3)]
                             for mask in range(8)]
    n=0
    for w in [x, [[],[1],[2,3]]+x[:6],[[1]*12]*9,[[0,1,2]*4,[3,4,5]*3]+x[:7]]:
        m=np.array([np.arange(83)%3,np.zeros(83,dtype=int)]+
                   [[rng.randrange(4) for _ in range(83)] for _ in range(50)],np.uint8)
        assert score(w,m).tolist()==[brute(w,q) for q in m]
        n+=len(m)
    return tiny,n


def main():
    t=time.perf_counter()
    tiny=check()
    w=[x[26:] for x in read_eyes()]
    d,d9=positions()
    tail={int(x):j for j,x in enumerate(np.argsort(d)[74:])}
    rows=eligible(w).tolist()
    sigs=Counter(signature(row,tail) for row in rows)
    primary=json.loads((OUT/'eyes.json').read_text())['settings']
    out=dict(checked=tiny,comparisons=sum((len(w[i])-2)*(len(w[j])-2) for i,j in A9),
             eligible=len(rows),signatures=len(sigs),by_cell={})
    for a,kind in product((27,30),('block','mod')):
        groups=layout(a,kind).tolist()
        tail_g=tuple(groups[74:])
        caps=tuple(groups[:74].count(i) for i in range(a))
        cuts=[]
        for k in range(7):
            sub={sig:n for sig,n in sigs.items() if sum(len(x[1]) for x in sig)==k}
            prob={sig:probability(sig,tail_g,caps) for sig in sub}
            mean=sum((sub[sig]*prob[sig] for sig in sub),Fraction(0))
            cuts.append(dict(tail=k,n=sum(sub.values()),mean=float(mean),exact=str(mean),
                             impossible=sum(n for sig,n in sub.items() if not prob[sig])))
        tag=f'{a}_{kind}'
        hits={}
        for deck,inv in [('D',d),('D9',d9)]:
            m=np.asarray(groups)[inv]
            v=[]
            for i,j in A9:
                for s in range(len(w[i])-2):
                    for r in range(len(w[j])-2):
                        x,y=w[i][s:s+3],w[j][r:r+3]
                        if all(b!=c and m[b]==m[c] for b,c in zip(x,y)):
                            v.append([NAMES[i],s+26,NAMES[j],r+26,x,y,len(set(x+y)&tail.keys())])
            assert len(v)==primary[deck+'_'+tag]['total']['n']
            hits[deck]=v
        mean=sum(Fraction(x['exact']) for x in cuts)
        r=primary['D_'+tag]['total']
        se=(r['mean']-float(mean))*sqrt(9999)/r['sd']
        out['by_cell'][tag]=dict(cuts=cuts,mean=float(mean),exact=str(mean),mc_se=se,hits=hits)
        print(tag,mean,float(mean),se,hits,flush=True)
    out['seconds']=time.perf_counter()-t
    (OUT/'conditional.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
