"""SD transition factor when unequal ranks are followed by equal ranks."""
from fractions import Fraction
from time import perf_counter
import json
import numpy as np
from shared import B, TMP, OUT
from selection import batch


def physical(n):
    rows=[[j for j in range(n) if j!=i] for i in range(n)]
    m=n-1
    # Number of shared ranks delivering a shared card after the two current slots.
    agree=np.array([[sum(x==y for x,y in zip(u,v)) for v in rows] for u in rows],np.int64)
    np.fill_diagonal(agree,0)
    # First draw ranges over ordered different ranks on the two explicit decks.
    out=np.empty((n,n),np.int64)
    for i,a in enumerate(np.array(rows)):
        for j,b in enumerate(np.array(rows)):
            scores=agree[a[:,None],b]
            out[i,j]=scores.sum()-np.trace(scores)
    assert (out>=0).all() and (out<=m*m*(m-1)).all()
    return out


def cuts(n):
    # For rank t, a successor is below the gap shift if the previous output
    # exceeds t. Count equal sides of this cut, then remove equal first ranks
    # and equal first cards by inclusion and exclusion.
    m=n-1
    out=np.zeros((n,n),np.int64)
    a=np.arange(n)
    for t in range(m):
        low=t+1-(a<=t).astype(np.int64)
        high=m-low
        same_side=low[:,None]*low+high[:,None]*high
        equal_rank=m-np.abs(low[:,None]-low)
        equal_card=(m-1)+(a[:,None]==a)
        equal_both=m-np.abs(a[:,None]-a)
        out+=same_side-equal_rank-equal_card+equal_both
    return out


def tiny(n):
    # Rebuild the three-rank experiment from scratch.
    m=n-1
    decks=[list(range(n)) for _ in range(n)]
    for i,row in enumerate(decks):
        row.pop(i)
    return np.array([[sum(a[r]!=b[s] and decks[a[r]][t]==decks[b[s]][t]
                        for r in range(m) for s in range(m) if r!=s for t in range(m))
                        for b in decks] for a in decks])


def run():
    t=perf_counter()
    for n in range(3,13):
        assert np.array_equal(physical(n),tiny(n)) and np.array_equal(tiny(n),cuts(n))
    w=physical(83)
    assert np.array_equal(w,cuts(83))
    peak=int(w.max())
    den=82*81*82
    q=Fraction(peak,den)
    m=np.load(TMP/'matched.npy')
    eye=batch()['eye'][0]
    amounts={}
    events={}
    for col,dn in ((0,'D.SD'),(3,'D9.SD')):
        y=B.C['ref_trace'](B.E,B.SPEC[dn])
        tests=[(6,8,24),(0,1,28),(6,8,34),(0,1,36),(6,8,41)]
        if col:
            tests=tests[1:]
        used=set()
        for a,b,c in tests:
            assert B.E[a][c]!=B.E[b][c] and B.E[a][c+1]==B.E[b][c+1]
            assert y[a,c]!=y[b,c] and y[a,c+1]==y[b,c+1]
            used.update([c,c+1])
        assert len(used)==2*len(tests) and not (col and {25,38}&used)
        ok=(m[:,col,3:]==eye[col,3:]).all(1)
        low=m[:,col,1]<=eye[col,1]
        events[dn]=dict(rank=int(ok.sum()),rank_and_R=int((ok&low).sum()),R=int(low.sum()),
                        n=len(m),factor=float(q**len(tests)),positions=tests)
        for lang in B.LANG:
            lim=json.loads((OUT/('ceiling_'+lang+'.json')).read_text())
            marks=json.loads((OUT/('marked_'+lang+'.json')).read_text())
            for depth in (2,3,4):
                if col or depth==4:
                    rec=lim['SD'][dn+str(depth)]
                    p,err=rec['ratio'],rec['se']
                else:
                    rec=marks[str(depth)]
                    assert rec['effective'][1]>=20 and not rec['mean'][4]
                    p,err=rec['ratio'],rec['ratio_se']
                factor=events[dn]['factor']
                amounts[dn+lang+str(depth)] = [factor*p,factor*err]
    result=dict(toys=10,peak=peak,denominator=den,reduced=str(q),max_ratio=float(q),
        n_peak=int((w==peak).sum()),first_maximum=np.argwhere(w==peak)[0],minimum=int(w.min()),
        matched=events,adjusted_ceilings=amounts,seconds=perf_counter()-t)
    B.dump('ending',result)
    print(result)


if __name__=='__main__':
    run()
