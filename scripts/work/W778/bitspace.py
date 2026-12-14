"""Follow-up 3. Exact Hb assignment counts on fresh synthetic packets. No target fitting."""
from collections import Counter
from functools import lru_cache
import time

import numpy as np

from common import L, LANG, P, Q, C, NEXT, equal, count, hist, output, loops, simple_input, TMP
from joint import sample, gen


def make_clauses(x, hits, st, m):
    """One forced event per matched bigram, retaining duplicates."""
    clauses = []
    for z in hits:
        i, j, c = int(P[z]), int(Q[z]), int(C[z])
        a, b = x[i], x[j]
        edges = set()
        for k in range(max(st,c-m),c):
            u,v = a[k],b[k]
            if u!=v:
                edges.add((min(u,v),max(u,v)))
        clauses.append(tuple(sorted(edges)))
    return sorted(clauses, key=len)


def reduce_graph(clauses, n):
    """One zero per connected component leaves an exact product of free flips."""
    comp = list(range(n))
    for clause in clauses:
        for i,j in clause:
            a,b = sorted((comp[i],comp[j]))
            if a != b:
                comp = [a if c==b else c for c in comp]
    variables = [i for i in range(n) if comp[i]!=i]
    index = {x:i for i,x in enumerate(variables)}
    reduced = [tuple((index.get(i,-1),index.get(j,-1)) for i,j in clause) for clause in clauses]
    return variables,reduced


@lru_cache(maxsize=24)
def masks(d):
    width = 1<<d
    allbits = (1<<width)-1
    v = []
    for j in range(d):
        step = 1<<j
        if j<3:
            pattern = (0xaa,0xcc,0xf0)[j]
            block = int.from_bytes(bytes([pattern])*max(1,width//8),'little') & allbits
        else:
            block = int.from_bytes((bytes(step//8)+b'\xff'*(step//8))*(width//(step*2)),'little')
        v.append(block)
    return allbits,v


def solve(clauses,n):
    variables,rules = reduce_graph(clauses,n)
    d = len(variables)
    if sum(not a for a in rules)>=2:
        return 0,0,d,None
    if d>26:
        return None,None,d,None
    k = min(d,18)
    universe,low = masks(k)
    n0,n1 = 0,0
    best, w = 2,None
    for hi in range(1<<(d-k)):
        bits = low + [universe if (hi>>j)&1 else 0 for j in range(d-k)] + [0]
        zero,one = universe,0
        for clause in rules:
            hit = universe
            for u,v in clause:
                hit &= ~(bits[u]^bits[v])
                if not hit:
                    break
            one = (one & ~hit) | (zero & hit)
            zero &= ~hit
            if not (one or zero):
                break
        n0 += zero.bit_count()
        n1 += one.bit_count()
        if (zero and best>0) or (one and best>1):
            best = 0 if zero else 1
            q = zero or one
            val = (hi<<k) + (q & -q).bit_length()-1
            w = [0]*n
            for j,site in enumerate(variables):
                w[site] = (val>>j)&1
    return n0<<(n-d),(n0+n1)<<(n-d),d,w


def hits_for(clauses, bits):
    return sum(all(bits[u]==bits[v] for u,v in row) for row in clauses)


def verify():
    g = gen('tiny')
    for n in range(2,11):
        for _ in range(100):
            clauses = [[tuple(g.integers(n,size=2)) for _ in range(g.integers(1,5))]
                       for _ in range(g.integers(1,14))]
            counts = [hits_for(clauses,[(x>>i)&1 for i in range(n)]) for x in range(1<<n)]
            a,b,d,w = solve(clauses,n)
            assert a==counts.count(0) and b==a+counts.count(1)
            if w is not None:
                assert hits_for(clauses,w) == min(counts)
    # Force high-bit chunking, with an analytic solution for stars, including duplicates.
    for n in range(19,24):
        edges = [[(0,i)] for i in range(1,n)]
        a,b,d,w = solve(edges,n)
        assert a==2 and b==2*n and hits_for(edges,w)==0
        assert solve(edges*2,n)[:2]==(2,2)


def main():
    t0 = time.perf_counter()
    verify()
    res,bulk = {},{}
    for lang in LANG:
        n = len(L.ALPHA[lang])
        for st in (1,3):
            g = gen('bitspace',lang,st)
            x = sample(g,lang,st,2000)
            b = g.integers(2,size=(len(x),n),dtype=np.int16)
            ex = equal(x)
            pairs = ex[:,NEXT] & ex[:,NEXT+1]
            rows = x.tolist()
            last = None
            for m in (2,3,4):
                arm = 'Hb'+str(m)
                r = count(ex & equal(hist(x,arm,st,b,n)))[:,1]
                data, witnesses = [],0
                for j,row in enumerate(rows):
                    clauses = make_clauses(row,NEXT[pairs[j]],st,m)
                    assert hits_for(clauses,b[j])==r[j]
                    z,l,d,w = solve(clauses,n)
                    data.append([z if z is not None else -1,l if l is not None else -1,d])
                    if w is not None:
                        cnt = loops(simple_input(x[j],w,arm,st))[1]
                        assert cnt == (0 if z>0 else 1)
                        witnesses += 1
                raw = np.array(data)
                good = raw[:,0]>=0
                if last is not None:
                    valid = good & (last[:,0]>=0)
                    assert np.all(raw[valid,:2] >= last[valid,:2])
                last = raw
                key = f'{lang}/{st}/{arm}'
                bulk[key] = raw
                masses = raw[good,:2]/2**n
                res[key] = dict(n=len(x), resolved=int(good.sum()), witnesses=witnesses,
                                feasible=(masses>0).sum(0).tolist(),
                                fair=masses.mean(0).tolist(), se=(masses.std(0,ddof=1)/np.sqrt(len(masses))).tolist(),
                                sampled=[int((r==0).sum()),int((r<=1).sum())],
                                maximum=int(raw[:,2].max()), active=Counter(map(int,raw[:,2])))
                print(key,res[key]['feasible'],res[key]['fair'],res[key]['maximum'],round(time.perf_counter()-t0,1),flush=True)
                output('bitspace',dict(rows=res,seconds=time.perf_counter()-t0))
    np.savez_compressed(TMP/'bitspace.npz',**bulk)


if __name__ == '__main__':
    main()
