"""Separately written literal position checker, enumeration X oracle and MI."""
from itertools import product
from collections import Counter
import math

def certify(S,H,result,sizes=(24,24,24,11),exact_sizes=True):
    p=result['partition'];counts=Counter(p)
    assert len(p)==sum(map(len,[[0]*s for s in sizes])) if exact_sizes else len(p)==83
    assert all(isinstance(c,int) and 0<=c<len(sizes) for c in p)
    for c,size in enumerate(sizes):
        assert counts[c]==size if exact_sizes else counts[c]<=size
    selected=set(result['selected']);total=0
    for k,h in enumerate(H):
        left=S[h['i']][h['start']:h['end']];right=S[h['j']][h['other_start']:h['other_end']]
        assert len(left)==len(right)==h['length']
        ok=all(p[a]==p[b] for a,b in zip(left,right))
        assert ok==(k in selected)
        if ok:total+=len(left)
    assert total==result['lower']<=result['upper']
    return total

def passage_certificate(H,selected,p,sizes):
    assert sorted(Counter(p).values())==sorted(sizes)
    for i in selected:
        for a,b in H[i]['arrows']:assert p[a]==p[b]

def enumerate_x(H,sizes):
    N=sum(sizes);best=-1;winners=[]
    for p in product(range(len(sizes)),repeat=N):
        if tuple(p.count(c) for c in range(len(sizes)))!=tuple(sizes):continue
        score=0
        for h in H:
            if all(p[a]==p[b] for a,b in h['arrows']):score+=h['length']
        if score>best:best=score;winners=[p]
        elif score==best:winners.append(p)
    return best,winners

def literal_mi(S,p):
    pairs=[(p[s[i]],p[s[i+1]]) for s in S for i in range(len(s)-1)]
    count=Counter(pairs);left=Counter(a for a,b in pairs);right=Counter(b for a,b in pairs);n=len(pairs)
    return sum(c/n*math.log2(c*n/(left[a]*right[b])) for (a,b),c in count.items()) if n else 0.
