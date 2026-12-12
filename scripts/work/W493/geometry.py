"""Enumerate post-opening runs and exact frequencies of admissible masks."""
from collections import Counter
import itertools as it
import time
import numpy as np
from main import UNITS,dump,rng_for
from exact import recover,values,raw
from refined import panels


def bitset(t):
    return sum(1<<int(i) for i in set(t))


def placements(word,cells,rigid):
    runs=[list(g) for k,g in it.groupby(range(24,len(word)),key=cells.__contains__) if k]
    widths=list(map(len,runs))
    if not runs:
        yield []
    elif rigid:
        for delta in range(24-min(cells),len(word)-max(cells)):
            yield [(run[0]+delta,len(run)) for run in runs]
    else:
        for offset in it.combinations(range(len(word)-24-sum(widths)+1),len(runs)):
            yield [(24+d+sum(widths[:j]),widths[j]) for j,d in enumerate(offset)]


def replay_placements(word,cells,rigid):
    gaps=np.diff([-10]+sorted(cells))
    starts=np.array(sorted(cells),int)[gaps!=1]
    ends=np.array(sorted(cells),int)[np.diff(sorted(cells)+[1000])!=1]+1
    lengths=ends-starts
    if not cells:
        yield set()
        return
    for where in it.product(*(range(24,len(word)-length+1) for length in lengths)):
        if any(b<=a+n for a,n,b in zip(where,lengths,where[1:])):
            continue
        if rigid and len(set(starts-where))>1:
            continue
        yield set().union(*(set(word[a:a+l]) for a,l in zip(where,lengths)))


def eligible(x,op,end,w,s,rigid):
    choices=[]
    counts=[]
    checks=[]
    for u,g in enumerate(UNITS):
        sets=[]
        for i in g:
            direct=Counter(frozenset(v) for v in replay_placements(w[i],s[i],rigid))
            a=Counter(bitset(it.chain.from_iterable(w[i][j:j+k] for j,k in p))
                      for p in placements(w[i],s[i],rigid))
            assert a=={bitset(t):n for t,n in direct.items()}
            sets.append(a)
        fixed=bitset(np.flatnonzero(op[u]))
        size=int(end[u].sum())
        quotas=[(bitset(np.flatnonzero(x[u]==c)),int((x[u,end[u]]==c).sum())) for c in set(x[u])]
        valid=Counter()
        for row in it.product(*(d.items() for d in sets)):
            bits=fixed
            mult=1
            for b,n in row:
                bits|=b
                mult*=n
            if bits.bit_count()==size and all((bits&f).bit_count()==k for f,k in quotas):
                valid[bits]+=mult
        # Independent fold of partial unions, then match the multiset of free counts.
        partial=Counter({frozenset(np.flatnonzero(op[u])):1})
        for i in g:
            bank=Counter(frozenset(v) for v in replay_placements(w[i],s[i],rigid))
            following=Counter()
            for a,k in partial.items():
                for b,j in bank.items():
                    union=a|b
                    if len(union)<=size:
                        following[union]+=k*j
            partial=following
        target=sorted(x[u,~end[u]])
        second={bitset(t):n for t,n in partial.items() if len(t)==size
                and sorted(x[u,list(set(range(83))-t)])==target}
        assert second==valid and bitset(np.flatnonzero(end[u])) in valid
        choices.append(np.array([[(tag>>j)&1 for j in range(83)] for tag in valid],bool))
        counts.append(np.array(list(valid.values()),np.int64))
        checks.append([int(np.prod([a.total() for a in sets])),valid.total(),len(valid)])
    return choices,counts,checks


def test(x,op,end,w,s,rigid):
    choices,weights,checks=eligible(x,op,end,w,s,rigid)
    z=values(x,end[None])[0,2]
    allm=np.array(list(it.product(*choices)))
    mult=np.array([np.prod(q) for q in it.product(*weights)])
    score=values(x,allm)[:,2]
    for m,c in zip(allm[:10],score):
        mu,var=raw(x,m)
        assert abs(((x.sum(0)**2).sum()-mu)/np.sqrt(var)-c)<1e-10
    extreme=score<=z+1e-10
    hits=mult[extreme].sum()
    n=mult.sum()
    ranks=[]
    for case in range(24):
        rng=rng_for("geometry-"+str(rigid),case)
        vals=score[np.searchsorted(mult.cumsum(),rng.integers(n,size=100),side='right')]
        ranks.append(int((vals<=vals[0]+1e-10).sum()))
    return dict(checks=checks,distinct=len(mult),hits=hits,n=n,p=hits/n,
                actual_weight=mult[(allm==end).all(axis=(1,2))].sum(),
                effective=1/np.sum((mult/n)**2),ties=mult[abs(score-z)<=1e-10].sum(),
                ranks=ranks,false_calls=sum(j<=5 for j in ranks))


if __name__=="__main__":
    t=time.perf_counter()
    x,m=recover()
    summary=[test(x,*m[:2],*panels(),rigid) for rigid in (True,False)]
    dump("geometry",summary)
    print(summary,time.perf_counter()-t)
