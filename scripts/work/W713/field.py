"""Small-field elimination and the tag-count decision. No language model."""
from collections import defaultdict
from itertools import product, chain
from math import gcd
from random import Random

CAP = 2_000_000
MENU = [(q,a,b,k) for q in (2,3) for a,b in product(range(q),repeat=2) if a or b
        for k in ('clock','fixed')]
ZERO = (0,0)


def weight(bits):
    return bin(bits).count('1')


def packed(terms, q):
    """Terms can repeat an index. Planes one and minus one are disjoint."""
    d = {}
    for i, v in terms:
        d[i] = (d.get(i,0)+v) % q
    return (sum(1<<i for i,v in d.items() if v==1),
            sum(1<<i for i,v in d.items() if v==2))


def negate(x, q):
    return x if q==2 else (x[1],x[0])


def plus(x, y, q):
    if q==2:
        return x[0]^y[0],0
    a,b = x
    c,d = y
    u,v = ~(a|b), ~(c|d)
    return (a&v)|(c&u)|(b&d), (b&v)|(d&u)|(a&c)


def insert(pivots, x, q):
    """Greatest set position first, so nuisance variables precede tags."""
    a,b = x
    if q == 2:
        while a:
            i = a.bit_length()-1
            r = pivots[i]
            if r is None:
                pivots[i] = a,0
                return i
            a ^= r[0]
    else:
        while a|b:
            i = (a|b).bit_length()-1
            r = pivots[i]
            if r is None:
                pivots[i] = (b,a) if b>>i else (a,b)
                return i
            c,d = r if b>>i else (r[1], r[0])
            u,v = ~(a|b), ~(c|d)
            a,b = (a&v)|(c&u)|(b&d), (b&v)|(d&u)|(a&c)
    return None


def indices(a):
    while a:
        i = a.bit_length()-1
        yield i
        a ^= 1<<i


def coordinates(rows,q):
    """Back substitution. Each coordinate is a form on d free coordinates."""
    forms = []
    d = 0
    for i,row in enumerate(rows):
        if row is None:
            forms.append((1<<d,0))
            d += 1
        else:
            assert row[0]>>i == 1
            v = ZERO
            for j in indices(row[0]^(1<<i)):
                v = plus(v,negate(forms[j],q),q)
            for j in indices(row[1]):
                v = plus(v,forms[j],q)
            forms.append(v)
    return d, forms


def transpose(forms, d):
    basis = [[0,0] for _ in range(d)]
    for i,(a,b) in enumerate(forms):
        for j in indices(a):
            basis[j][0] |= 1<<i
        for j in indices(b):
            basis[j][1] |= 1<<i
    return list(map(tuple,basis))


def unpack(x,m):
    return tuple(((x[0]>>i)&1)+2*((x[1]>>i)&1) for i in range(m))


def accepts(rows, vals, q):
    for r in rows:
        if r and (sum(vals[i] for i in indices(r[0]))-sum(vals[i] for i in indices(r[1])))%q:
            return False
    return True


def histories(y, q, a, b, mode, m=82):
    """One block per clock. Constant k has a single reference across clocks."""
    ref = None
    for t in range(max(map(len,y))):
        if mode == 'clock':
            ref = None
        rows = []
        for z in y:
            if len(z) <= t:
                continue
            terms = [(z[t],1)]
            if a and t:
                terms.append((m+z[t-1],-a))
            if b and t>=2:
                terms.append((m+z[t-2],-b))
            if ref is None:
                ref = [(i,-v) for i,v in terms]
            else:
                rows.append(packed(terms+ref,q))
        yield rows


def projections(blocks, q, m=82, width=164):
    """Snapshots at changed dimensions, including length 0.

    For a tag projection to shrink, a new pivot must land among T.
    The nuisance triangular block is always solvable backwards.
    Constant T (with zero history function) always survives.
    """
    p = [None]*width
    out = [(0,p[:m])]
    d = m
    for n, rows in enumerate(blocks,1):
        before = d
        for r in rows:
            i = insert(p,r,q)
            if i is not None and i < m:
                d -= 1
        if d < before:
            out.append((n,p[:m]))
        if d==1:
            break
    return out


def reps(q, basis):
    """Exactly one representative per nonconstant affine orbit.

    Coordinate 0 is free and we set it to 0. First nonzero free digit
    in the remainder is 1. Traverse all such words by a coprime stride.
    """
    dirs = basis[1:]
    total = (q**len(dirs)-1)//(q-1)
    if not total:
        return
    rng = Random(713)
    j, stride = rng.randrange(total), rng.randrange(1,total+1)
    while gcd(stride,total) != 1:
        stride = stride%total + 1
    for _ in range(total):
        v = j
        for i in reversed(range(len(dirs))):
            if v < q**i:
                break
            v -= q**i
        x = dirs[-i-1]
        for k in range(i):
            v, digit = divmod(v,q)
            if digit:
                col = dirs[len(dirs)-1-k]
                x = plus(x,col if digit==1 else negate(col,q),q)
        yield x
        j = (j+stride)%total


def test(rows, q, budget, detail=False):
    m = len(rows)
    d, forms = coordinates(rows,q)
    groups = defaultdict(list)
    for i, form in enumerate(forms):
        groups[form].append(i)
    classes = sorted(groups.values(), key=lambda c: (-len(c),c[0]))
    limits = sorted((m+i)//q for i in range(q))
    prof = dict(dim=d,nclass=len(classes),largest=len(classes[0]),
                pairs=sum(len(c)*(len(c)-1)//2 for c in classes),tried=0)
    if detail:
        prof['ties'] = [c for c in classes if len(c)>1]
    if len(classes[0]) > limits[-1]:
        return dict(prof,status='oversize'),None
    assert rows[0] is None
    # Free singleton coordinates can exactly fill residual counts. Keep
    # their full multiplicity in the dimension, counts and final witness.
    basis = transpose(forms,d)
    singles = [a|b for a,b in basis if weight(a|b)==1]
    core = [r for r in basis if weight(r[0]|r[1])>1]
    prof['independent_singles'] = len(singles)
    n = m-len(singles)
    # A constant restriction can itself have a balanced extension.
    constant = [ZERO] if n <= limits[-1] else []
    for x in chain(constant,reps(q,core)):
        if prof['tried'] == budget:
            return dict(prof,status='cap'),None
        prof['tried'] += 1
        a,b = map(weight,x)
        counts = [n-a-b,a,b][:q]
        order = sorted(range(q),key=counts.__getitem__)
        if all(counts[i]<=target for i,target in zip(order,limits)):
            vals = list(unpack(x,m))
            free = iter(singles)
            for i,target in zip(order,limits):
                for _ in range(target-counts[i]):
                    vals[next(free).bit_length()-1] = i
            assert accepts(rows,vals,q)
            assert sorted(vals.count(i) for i in range(q))==limits
            return dict(prof,status='yes'),tuple(vals)
    assert prof['tried'] == (q**(len(core)-1)-1)//(q-1)+len(constant)
    return dict(prof,status='exhausted'),None


def boundary(snaps,q,n,detail=False):
    """Scan backward only when the projected space changes."""
    out, evidence = {}, {}
    total = 0
    last_no = None
    for j in range(len(snaps)-1,-1,-1):
        clock, rows = snaps[j]
        z, witness = test(rows,q,CAP-total,detail)
        total += z['tried']
        if j==len(snaps)-1:
            out['full'] = z
            evidence[n] = (rows,witness)
        if z['status']=='cap':
            out.update(first='UNKNOWN',tried=total)
            return out,evidence
        if witness is not None:
            out.update(first=last_no,tried=total)
            if last_no is not None:
                out.update(before=z,loss=loss)
                evidence[last_no-1] = (rows,witness)
                evidence[last_no] = (lossrows,None)
            return out,evidence
        last_no,loss,lossrows = clock,z,rows
    raise AssertionError('unconstrained tags must balance')


def screen(y,q,a,b,mode,m=82,detail=False):
    snaps = projections(histories(y,q,a,b,mode,m),q,m,2*m)
    return boundary(snaps,q,max(map(len,y)),detail)
