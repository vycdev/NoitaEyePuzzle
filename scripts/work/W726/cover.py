"""Portable, completely integer-checkable SD proofs. See verify_cover.py."""
from itertools import product
import math
import time
import numpy as np
from inputs726 import eye,dump
from universal import premises,other_rows
from kernel import matrices
from lattice import euclid,lll
from dual import terms
from order import recheck, bounds, cycle_rows, separate, verify


def cover(m,pairs,d):
    t0 = time.monotonic()
    rows = tuple(sorted(other_rows(pairs,d)))
    a,b,c = matrices(m,rows)
    k = euclid(a,t0+240)
    k = lll(np.hstack((k,4*(k@b))),t0+240)[:,:len(a)]
    assert not np.any(k@a)
    bits = k@b
    fixed = (k@c).ravel()
    alt = recheck(m,pairs,d,rows,k)
    choices = []
    center = []
    for u,z in alt:
        lo,hi = bounds(u,z)
        choices.append(range(82*((lo+81)//82),hi+1,82))
        center.append(lo+hi)
    total = math.prod(map(len,choices))
    record = {'d':d,'total':total,'sizes':list(map(len,choices))}
    if total>500000:
        return record
    left = np.array(list(product(*choices)),dtype=np.int64)
    dist = np.sum((left*2-np.array(center))**2,axis=1)
    left = left[np.argsort(dist,kind='stable')]
    edges = sorted({key[1:] for row in rows for key in terms(m,row) if key[0]=='b'})
    ineq = cycle_rows(edges)
    proofs = []
    status = 'covered'
    while len(left):
        if len(proofs)>=400 or time.monotonic()>t0+240:
            status = 'cap'
            break
        vals = left[0]
        ans = separate(bits,vals-fixed,ineq)
        if ans is None:
            status = 'unresolved'
            break
        w,cyc = ans
        cert = verify(alt,vals.tolist(),w,cyc)
        slack = cert['target']-cert['upper']
        assert slack>0 and max(abs(left-vals).max(),1)*sum(abs(w))+slack<2**62
        left = left[(left-vals)@w.astype(np.int64)+slack<=0]
        proofs.append(dict(weights=w.tolist(),cycles=cyc))
    record.update(status=status,left=len(left),separators=len(proofs))
    if not len(left):
        record.update(proofs=proofs,rows=rows,basis=k.tolist())
    return record


def main():
    start = time.monotonic()
    out = {}
    m = eye()
    for name,g,pairs in premises():
        if g=='H':
            for d in ([14,15] if name=='raw' else [5,6]):
                r = cover(m,pairs,d)
                print(name,d,{k:v for k,v in r.items() if k not in ('proofs','basis','rows')},flush=True)
                out[name+str(d)] = r
    dump('cover.json',dict(results=out,seconds=round(time.monotonic()-start,3)))


if __name__=='__main__':
    main()
