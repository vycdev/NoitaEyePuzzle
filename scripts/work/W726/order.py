"""Follow-up 10. Separate necessary lift cases using order-cycle inequalities."""
from collections import Counter,defaultdict
from itertools import product
import time
import warnings
import numpy as np
from scipy.optimize import linprog,OptimizeWarning
from inputs726 import eye,dump
from universal import TAIL,comparisons,other_rows,premises
from lattice import euclid,lll
from kernel import matrices
from dual import terms


def cycles(edges):
    nbr = defaultdict(set)
    for a,b in edges:
        nbr[a].add(b)
        nbr[b].add(a)

    def visit(path):
        start = path[0]
        if len(path)>2 and start in nbr[path[-1]]:
            if path[1]<path[-1]:
                yield path
            return
        if len(path)<6:
            for v in sorted(nbr[path[-1]]):
                if v>start and v not in path and not nbr[v].intersection(path[1:-1]):
                    yield from visit(path+[v])
    for s in sorted(nbr):
        yield from visit([s])


def cycle_rows(edges):
    out = []
    pos = {e:i for i,e in enumerate(edges)}
    for cyc in cycles(edges):
        for path in (cyc,cyc[::-1]):
            coeff = [0]*len(edges)
            rhs = 1
            for x,y in zip(path,path[1:]+path[:1]):
                coeff[pos[min(x,y),max(x,y)]] = 1 if x<y else -1
                rhs -= int(x>y)
            out.append((path,coeff,rhs))
    return out


def separate(bits,rhs,ineq):
    n,m = bits.shape
    weights = np.vstack((bits,np.array([a for _,a,_ in ineq],dtype=int))).astype(float)
    obj = np.r_[rhs.astype(float),[r for _,_,r in ineq]]
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options',category=OptimizeWarning)
        result = linprog(np.r_[-obj,np.ones(m)],A_ub=np.hstack((weights.T,-np.eye(m))),
                         b_ub=np.zeros(m),bounds=[(-1,1)]*n+[(0,1)]*len(ineq)+[(0,None)]*m,
                         method='highs',options={'threads':1,'parallel':False})
    assert result.success
    if result.fun>=-1e-6:
        return None
    w = np.array([round(x*10**7) for x in result.x[:len(obj)]],dtype=object)
    return w[:n],[(ineq[j][0],int(z)) for j,z in enumerate(w[n:]) if z]


def recheck(m,pairs,d,rows,k):
    allowed = set(comparisons(pairs,d))
    def expand(v):
        fixed = 0
        order = Counter()
        clocks = Counter()
        glyph = Counter()
        for (a,b),w in zip(rows,v):
            if w:
                assert (a,b) in allowed or (b,a) in allowed
                for (i,c),j in ((a,w),(b,-w)):
                    clocks[c] += j
                    x,y = m[i][c],m[i][c-1]
                    if x in TAIL:
                        fixed += j*(73+TAIL.index(x)+(y in TAIL and TAIL.index(y)>TAIL.index(x)))
                    else:
                        glyph[x] += j
                        if y not in TAIL:
                            order[y,x] -= j
        assert not any(clocks.values()) and not any(glyph.values())
        return fixed,order
    return list(map(expand,k))


def bounds(u,z):
    pairs = {tuple(sorted(e)) for e in z}
    return (u+sum(min(z[a,b],z[b,a]) for a,b in pairs),
            u+sum(max(z[a,b],z[b,a]) for a,b in pairs))


def verify(eq,vals,w,cycles):
    target = 0
    lhs = Counter()
    for (fixed,row),v,y in zip(eq,vals,w):
        target += (v-fixed)*y
        for e,r in row.items():
            lhs[e] += y*r
    for cyc,x in cycles:
        assert x>0 and len(cyc)==len(set(cyc))>=3 and not set(cyc).intersection(TAIL)
        target += x
        for e in zip(cyc,cyc[1:]+cyc[:1]):
            lhs[e] += x
    _,upper = bounds(0,lhs)
    assert target>upper
    return {'lift':vals,'weights':list(w),'cycles':cycles,'target':target,'upper':upper}


def run(m,pairs,d):
    rows = tuple(sorted(other_rows(pairs,d)))
    a,b,c = matrices(m,rows)
    k = euclid(a,time.monotonic()+60)
    k = lll(np.hstack((k,4*(k@b))),time.monotonic()+60)[:,:len(a)]
    assert not np.any(k@a)
    bits = k@b
    fixed = (k@c).ravel()
    alt = recheck(m,pairs,d,rows,k)
    all_lifts = []
    for i,(u,z) in enumerate(alt):
        lo,hi = bounds(u,z)
        assert lo==fixed[i]+sum(min(x,0) for x in bits[i])
        assert hi==fixed[i]+sum(max(x,0) for x in bits[i])
        choices = list(range(82*((lo+81)//82),hi+1,82))
        assert choices and all(x%41==x%2==0 for x in choices)
        all_lifts.append(choices)
    kept = []
    total = 1
    for i in sorted(range(len(k)),key=lambda i:len(all_lifts[i])):
        size = len(all_lifts[i])
        if size<=4 and total*size<=256:
            kept.append(i)
            total *= size
    edges = sorted({key[1:] for row in rows for key in terms(m,row) if key[0]=='b'})
    ineq = cycle_rows(edges)
    proofs = []
    for vals in product(*(all_lifts[j] for j in kept)):
        ans = separate(bits[kept],np.array(vals)-fixed[kept],ineq)
        if ans is None:
            break
        proofs.append(verify([alt[j] for j in kept],vals,*ans))
    record = dict(n=len(k),kept=kept,branches=total,separated=len(proofs),inequalities=len(ineq))
    if len(proofs)==total:
        record['proofs'] = proofs
    return record


def main():
    start = time.monotonic()
    out = {}
    m = eye()
    for name,g,pairs in premises():
        if g not in ('H','HR'):
            continue
        for d in ([15] if name=='raw' else [4,5]):
            result = run(m,pairs,d)
            print(name,g,d,result['branches'],result['separated'],result['inequalities'],flush=True)
            out[name+g+str(d)] = result
    dump('order.json',{'results':out,'seconds':round(time.monotonic()-start,3)})


if __name__=='__main__':
    main()
