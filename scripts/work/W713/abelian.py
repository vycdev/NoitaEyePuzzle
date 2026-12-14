"""Integer obstruction by coprime minors. Python 3.9, local compiled library."""
import ctypes as C
from collections import Counter
import itertools
from math import gcd,isqrt,prod
from random import Random
from time import perf_counter, process_time
import json

import field
import frames
import controls
import run

LIB = C.CDLL(str(frames.ROOT/'generated/work_W713/minors.dylib'))
for fn in (LIB.endings,LIB.transpose_check):
    fn.argtypes = [C.c_int,C.c_int,C.c_char_p,C.c_uint32,C.POINTER(C.c_uint32)]
    fn.restype = None


def primes(n):
    for p in range(n,2,-2):
        if all(p%j for j in range(3,isqrt(p)+1,2)):
            yield p


def crt(rows,second=False):
    """For m rows, evaluate the m-n+1 minors with identical first n-1 rows."""
    n,m = len(rows[0]),len(rows)
    assert m>=n and all(len(r)==n and min(r)>=-2 and max(r)<=2 for r in rows)
    # Twice the ceiling of Hadamard. Exact integer arithmetic throughout.
    squares = [sum(x*x for x in r) for r in rows]
    bound = prod(squares[:n-1])*max(squares[n-1:])
    a = bytes(x%256 for r in rows for x in r)
    f = LIB.transpose_check if second else LIB.endings
    count = m-n+1
    residues = (C.c_uint32*count)()
    det = [0]*count
    mod = 1
    for i,p in enumerate(primes(8191 if second else 134217727),1):
        f(n,m,a,p,residues)
        k = pow(mod,-1,p)
        det = [d+(r-d)*k%p*mod for r,d in zip(residues,det)]
        mod *= p
        if mod*mod > 4*bound:
            det = [d if d*2<mod else d-mod for d in det]
            assert all(d*d<=bound for d in det)
            return det,dict(primes=i,product_bits=mod.bit_length(),bound2_bits=bound.bit_length())
    raise ValueError('insufficient CRT product')


def bareiss(a):
    rows = [r[:] for r in a]
    n = len(rows)
    d, s = 1,1
    for j in range(n-1):
        pos = next((i for i in range(j,n) if rows[i][j]),None)
        if pos is None:
            return 0
        if pos!=j:
            s = -s
            rows[pos],rows[j] = rows[j],rows[pos]
        k = rows[j][j]
        for i in range(j+1,n):
            for c in range(j+1,n):
                x = k*rows[i][c]-rows[i][j]*rows[j][c]
                assert x%d==0
                rows[i][c] = x//d
        d = k
    return s*rows[-1][-1]


def checks():
    rng = Random(713)
    count = Counter()
    for n in list(range(1,13))*8+[35,67,84]:
        matrix = [[rng.randrange(-2,3) for _ in range(n)] for _ in range(n+5)]
        if n>1:
            matrix[-1] = matrix[0][:]
        val = [bareiss(matrix[:n-1]+[r]) for r in matrix[n-1:]]
        assert crt(matrix)[0]==crt(matrix,True)[0]==val
        count['determinants'] += len(val)
        count['zero'] += val.count(0)
    for a,d in (([[1,1],[1,-1]],-2),([[2,1],[1,2]],3),([[0,1],[0,2]],0)):
        assert crt(a)[0]==crt(a,True)[0]==[d]
        count['special'] += 1
    return count


def build(y,L,s):
    data = {}
    n = 81*(L+1)
    for i,r in enumerate(y):
        if i==4:
            continue
        for t in range(s+1,len(r)):
            z = [0]*n
            for j in range(L+1):
                for v,sg in ((r[t-j],1),(r[s-j],-1),(y[4][t-j],-1),(y[4][s-j],1)):
                    if v:
                        z[81*j+v-1] += sg
            data[i,t] = z
    return data


def rebuild(y,L,s,keys):
    """Independent incidence construction. First make unit columns for
    single events, difference within a panel, then between panels."""
    def delta(p,t):
        out = Counter()
        for u,w in ((t,1),(s,-1)):
            for lag,v in enumerate(y[p][u-L:u+1][::-1]):
                if v!=0:
                    out[lag*81+v-1] += w
        return out
    res = []
    for p,t in keys:
        d = delta(p,t)
        d.subtract(delta(4,t))
        res.append([d[j] for j in range(81*(L+1))])
    return res


def pick(data,rng):
    # Get a nonsingular binary minor so at least one determinant is odd.
    order = list(data)
    rng.shuffle(order)
    n = len(data[order[0]])
    basis = [0]*n
    selected,left = [],[]
    for k in order:
        x = sum((v%2)<<i for i,v in enumerate(data[k]))
        while x:
            j = x.bit_length()-1
            if basis[j]:
                x ^= basis[j]
            else:
                basis[j] = x
                selected.append(k)
                break
        else:
            left.append(k)
    if len(selected)!=n:
        return None
    # Leave several choices to complete the same minor.
    rng.shuffle(selected)
    return selected+left


def certificate(data,y,L,s,rng,deadline):
    aggregate = 0
    proofs = []
    attempts = 0
    n = 81*(L+1)
    for trial in range(1,13):
        if process_time()>deadline:
            break
        order = pick(data,rng)
        if order is None:
            break
        attempts += 1
        vals,d1 = crt([data[k] for k in order])
        assert vals[0]%2==1
        # Keep one completing row whenever possible, otherwise greedily
        # choose the smallest gcd until no further improvement is possible.
        chosen = []
        last = aggregate
        while last!=1:
            g,j = min((gcd(last,v),j) for j,v in enumerate(vals) if v)
            if g==last:
                break
            chosen.append(j)
            last = g
        if not chosen:
            continue
        keys = order[:n-1]+[order[n-1+i] for i in chosen]
        mat = rebuild(y,L,s,keys)
        assert mat==[data[k] for k in keys]
        expected = [vals[i] for i in chosen]
        other,d2 = crt(mat,True)
        assert expected==other
        aggregate = gcd(aggregate,*other)
        assert aggregate==last
        proofs.append(dict(trial=trial,rows=keys,det=other,one=d1,two=d2))
        if aggregate==1:
            break
    return dict(gcd=aggregate,L=L,start=s,n=n,m=len(data),attempts=attempts,proofs=proofs)


def run_all():
    cpu = process_time()
    start = perf_counter()
    rng = Random(713)
    checks_out = checks()
    print(checks_out,flush=True)
    msgs = frames.inputs()
    bases = frames.decks()
    results = {}
    for name,f,u in frames.MACHINES:
        y,bad = frames.packet(bases[name],f,u,msgs)
        assert not bad
        for arm in ('start','late'):
            label = run.key((name,f,u))+'_'+arm
            attempts = []
            for L in range(8 if arm=='start' else 7,1,-1):
                if process_time()-cpu>1190:
                    break
                s = L if arm=='start' else (22 if f=='F2' else 24)
                data = build(y,L,s)
                report = certificate(data,y,L,s,rng,cpu+1190)
                attempts.append(report)
                print(label,L,report['attempts'],report['gcd'],round(process_time()-cpu,2),flush=True)
                if report['gcd']==1:
                    break
            results[label] = attempts
            frames.save('integer.json',dict(tests=checks_out,results=results,
                       seconds=round(perf_counter()-start,3),cpu=round(process_time()-cpu,3)))


if __name__=='__main__':
    run_all()
