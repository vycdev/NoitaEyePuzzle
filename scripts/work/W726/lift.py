"""Follow-up 9. Separate the simultaneous integer lifts using a dual LP."""
from collections import Counter
import warnings
import numpy as np
from scipy.optimize import linprog,OptimizeWarning
import time
from inputs726 import eye, dump
from universal import premises, other_rows, comparisons, TAIL
from kernel import matrices
from lattice import euclid,lll


def derive(m,pairs,d):
    rows = tuple(sorted(other_rows(pairs,d)))
    a,b,c = matrices(m,rows)
    k = euclid(a,time.monotonic()+60)
    v = lll(np.hstack((k,4*(k@b))),time.monotonic()+60)[:,:len(a)]
    assert not np.any(v@a)
    bits = v@b
    const = (v@c).ravel()
    lower = const+np.minimum(0,bits).sum(axis=1)
    upper = const+np.maximum(0,bits).sum(axis=1)
    keep = (upper//82 - (lower-1)//82)==1
    return rows,v[keep],bits[keep],const[keep],(upper[keep]//82)*82


def dual(bits,target):
    # Maximize w.target - sum(max(0,(w.B)_j)), bounded scale.
    n,m = bits.shape
    if n==0:
        return None
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options',category=OptimizeWarning)
        result = linprog(np.r_[-target.astype(float),np.ones(m)],
                         A_ub=np.hstack((bits.T.astype(float),-np.eye(m))),
                         b_ub=np.zeros(m),bounds=[(-1,1)]*n+[(0,None)]*m,
                         method='highs',options={'threads':1,'parallel':False})
    assert result.success
    if result.fun>=-1e-6:
        return None
    weights = np.array([round(x*10**7) for x in result.x[:n]],dtype=object)
    assert weights@target>sum(max(x,0) for x in weights@bits)
    return weights


def verify(m,pairs,d,rows,basis,weights,multiples):
    # Counter of literal ordered predecessor events, complementary by reversal.
    valid = set(comparisons(pairs,d))
    def interval(co):
        clocks = Counter()
        cards = Counter()
        order = Counter()
        fixed = 0
        for ((i,c),(j,t)),v in zip(rows,co):
            if not v:
                continue
            assert ((i,c),(j,t)) in valid or ((j,t),(i,c)) in valid
            clocks[c] += v
            clocks[t] -= v
            for panel,pos,f in [(i,c,v),(j,t,-v)]:
                x,y = m[panel][pos],m[panel][pos-1]
                if x in TAIL:
                    fixed += f*(73+TAIL.index(x)+(y in TAIL and TAIL.index(y)>TAIL.index(x)))
                else:
                    cards[x] += f
                    if y not in TAIL:
                        order[x,y] -= f
        assert not any(clocks.values()) and not any(cards.values())
        lo = hi = fixed
        for a,b in {tuple(sorted(edge)) for edge in order}:
            lo += min(order[a,b],order[b,a])
            hi += max(order[a,b],order[b,a])
        return lo,hi
    witnesses = []
    for i,w in enumerate(weights):
        if not w:
            continue
        lo,hi = interval(basis[i])
        z = multiples[i]
        assert z%2==z%41==0 and z-82<lo<=z<=hi<z+82
        witnesses.append((i,w,lo,hi,z))
    lo,hi = interval(weights@basis)
    value = sum(w*z for _,w,_,_,z in witnesses)
    assert value>hi
    return dict(weights=witnesses,range=[lo,hi],required=value)


def main():
    m = eye()
    start = time.monotonic()
    out = {}
    seen = {}
    for name,g,pairs in premises():
        if g not in ('H','HR'):
            continue
        report = {}
        for d in (range(16,11,-1) if name=='raw' else range(7,-1,-1)):
            key = tuple(sorted(other_rows(pairs,d)))
            if key not in seen:
                rows,k,b,c,z = derive(m,pairs,d)
                w = dual(b,z-c)
                seen[key] = (rows,k,w,z)
            rows,k,w,z = seen[key]
            report[d] = {'lifts':len(k)}
            if w is not None:
                report[d]['proof'] = verify(m,pairs,d,rows,k,w,z)
            print(name,g,d,len(k),w is not None,round(time.monotonic()-start,2),flush=True)
        out[name+g] = report
    dump('lift.json',{'results':out,'seconds':round(time.monotonic()-start,3)})


if __name__=='__main__':
    main()
