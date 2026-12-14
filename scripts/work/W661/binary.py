"""Binary polynomials as integers. Bit j is the coefficient of X**j."""
from collections import Counter
from itertools import combinations


def deg(a):
    return a.bit_length()-1


def rem(a,b):
    assert b
    while a>=b or deg(a)==deg(b):
        a ^= b << (deg(a)-deg(b))
    return a


def quotient(a,b):
    q = 0
    assert b
    while deg(a)>=deg(b):
        k = deg(a)-deg(b)
        q ^= 1<<k
        a ^= b<<k
    assert not a
    return q


def odd(a):
    return a//(a & -a) if a else 0


def gcd(a,b):
    while b:
        a,b = b,rem(a,b)
    return a


def mul(a,b):
    z = 0
    while b:
        bit = b & -b
        z ^= a<<deg(bit)
        b ^= bit
    return z


def solve(columns, target):
    """Echelonize images with domain tags. Return one preimage + null basis."""
    basis = {}
    kernel = []
    for j,c in enumerate(columns):
        v = 1<<j
        while c and deg(c) in basis:
            u,t = basis[deg(c)]
            c ^= u
            v ^= t
        if c:
            basis[deg(c)] = c,v
        else:
            kernel.append(v)
    ans = 0
    while target:
        if deg(target) not in basis:
            return None,kernel
        u,t = basis[deg(target)]
        target ^= u
        ans ^= t
    return ans,kernel


def factors(f):
    """Square splitting then Berlekamp splitting on square-free pieces."""
    assert f&1
    todo = [f]
    out = Counter()
    while todo:
        a = todo.pop()
        if a==1:
            continue
        if deg(a)==1:
            out[a]+=1
            continue
        deriv = (a & int('10'*((deg(a)+2)//2),2))>>1
        if not deriv:
            root = int(bin(a)[2::2],2)
            assert mul(root,root)==a
            todo.extend([root,root])
            continue
        part = gcd(a,deriv)
        if part==1:
            _,ker = solve([rem(1<<(2*j),a)^(1<<j) for j in range(deg(a))],0)
            if len(ker)==1:
                out[a]+=1
                continue
            part = gcd(a,next(t for t in ker if t>1))
        assert 1<part<a
        todo.extend([part,quotient(a,part)])
    check = 1
    for p in out.elements():
        check = mul(check,p)
    assert check==f
    return out


def divisors(fs,lo,hi):
    tab = [1]
    for f,m in sorted(fs.items()):
        more = []
        for v in tab:
            for _ in range(m):
                v = mul(v,f)
                if deg(v)>hi:
                    break
                more.append(v)
        tab.extend(more)
    return sorted(v for v in tab if lo<=deg(v)<=hi)


def eliminant(records):
    n,b = records[0]
    dif = [(k,t^b) for k,t in records[1:]]
    h = 0
    for (i,u),(j,v) in combinations(dif,2):
        h = gcd(h,(u<<j)^(u<<n)^(v<<i)^(v<<n))
    return odd(h)


def states(records,g):
    d = deg(g)
    n0,b0 = records[0]
    cols = [0]*d
    rhs = 0
    for i,(n,b) in enumerate(records[1:]):
        rhs |= rem(b^b0,g)<<(i*d)
        a = rem((1<<n)^(1<<n0),g)
        for j in range(d):
            cols[j] |= a<<(i*d)
            a = rem(a<<1,g)
    s,ker = solve(cols,rhs)
    if s is None:
        return None
    return s,rem((s<<n0)^b0,g),ker


def clock(bits,g,s):
    """Explicit low-to-high cells, feedback from old highest cell."""
    taps = [j for j in range(deg(g)) if g>>j&1]
    cells = [(s>>j)&1 for j in range(deg(g))]
    for b in bits:
        carry = cells.pop()
        cells.insert(0,int(b))
        if carry:
            for j in taps:
                cells[j] ^= 1
    return sum(x<<j for j,x in enumerate(cells))


def scan(bits,lo=8,hi=32,cap=1000000):
    rec = [(len(b),int(b,2)) for b in bits]
    h = eliminant(rec)
    if h:
        cand = divisors(factors(h),lo,hi)
        capped = False
    else:
        start,end = (1<<lo)+1,1<<(hi+1)
        cand = range(start,min(end,start+2*cap),2)
        capped = len(cand)<(end-start+1)//2
    hits = {}
    for g in cand:
        st = states(rec,g)
        if st is not None:
            s,t,ker = st
            assert all(clock(b,g,s)==t for b in bits)
            for k in ker:
                assert len(set(clock(b,g,s^k) for b in bits))==1
            hits[g] = st
    return dict(h=h,candidates=len(cand),capped=capped,hits=hits)
