"""Injective affine binary word codes. A necessary divisor from a seven-column determinant."""
import json
from time import perf_counter
from collections import Counter
from itertools import permutations, product
from binary import deg, gcd, rem, quotient, mul, odd, solve, factors, divisors, clock
from packet import load,rng
from run import OUT,plant
from orders import masked
from replay import reduce_column,step_bits


def matrix(rows,k):
    n = list(map(len,rows))
    a,b = next((i,j) for i in range(len(n)) for j in range(len(n)) if n[i]-n[j]==1)
    mat = []
    for i in range(len(n)):
        if i in (a,b):
            continue
        row = []
        for j in range(k):
            def col(t):
                return int(''.join(str(x>>j&1) for x in rows[t]),2)
            v = ((col(i)^col(b))<<n[b])^mul(col(a)^col(b),quotient((1<<n[i])^(1<<n[b]),3))
            assert v%(1<<min(n))==0
            row.append(v>>min(n))
        mat.append(row)
    assert len(mat)==k
    return mat


def det(mat):
    # Subset DP for the permanent, equal to the determinant in characteristic 2.
    k = len(mat)
    dp = {0:1}
    for row in mat:
        nxt = Counter()
        for ix,t in dp.items():
            for j,a in enumerate(row):
                if not ix>>j&1:
                    nxt[ix|1<<j] ^= mul(t,a)
        dp = nxt
    return dp[(1<<k)-1]


def bareiss(mat):
    a = [row.copy() for row in mat]
    d = 1
    for i in range(len(a)-1):
        pivot = next((j for j in range(i,len(a)) if a[j][i]),None)
        if pivot is None:
            return 0
        a[i],a[pivot] = a[pivot],a[i]
        for j in range(i+1,len(a)):
            for h in range(i+1,len(a)):
                a[j][h] = quotient(mul(a[i][i],a[j][h])^mul(a[j][i],a[i][h]),d)
        d = a[i][i]
    return a[-1][-1]


def expand(v,w):
    return int(('0'*(w-1)).join(bin(v)[2:]),2)


def small_factors(a,bound):
    """Distinct-degree splitting. Remove full powers as soon as a prime appears."""
    assert a and a&1
    fs = Counter()
    z = 2
    for i in range(1,bound+1):
        if a==1:
            break
        z = rem(expand(z,2),a)
        part = gcd(a,z^2)
        if part==1:
            continue
        for p in factors(part):
            assert deg(p)==i
            while not rem(a,p):
                a = quotient(a,p)
                fs[p]+=1
        z = rem(z,a)
    return fs,a


def unpack(v,w,k):
    return [(v>>(j*w))&((1<<w)-1) for j in range(k)]


def inject(cols):
    span = {}
    for c in cols:
        while c and deg(c) in span:
            c ^= span[deg(c)]
        if not c:
            return False
        span[deg(c)] = c
    return True


def combine(vec,ix):
    v = 0
    while ix:
        bit = ix&-ix
        v ^= vec[deg(bit)]
        ix ^= bit
    return v


def lift(c,w,g):
    extra = iter(g<<i for i in range(w-deg(g)))
    cols = []
    for x in c:
        if not inject(cols+[x]):
            v = next(extra,None)
            if v is None:
                return None
            x ^= v
        cols.append(x)
    assert inject(cols)
    return cols


def find_code(mat,w,g):
    k = len(mat)
    d = deg(g)
    width = min(w,d)
    images = []
    for j in range(k):
        v = [rem(row[j],g) for row in mat]
        for i in range(width):
            images.append(sum(x<<(h*d) for h,x in enumerate(v)))
            v = [rem(x<<1,g) for x in v]
    _,basis = solve(images,0)
    vec = [unpack(x,width,k) for x in basis]
    span = []
    for c in vec:
        for x in c:
            if inject(span+[x]):
                span.append(x)
        solution = lift(c,w,g)
        if solution is not None:
            return solution,len(basis)
    if len(span)+w-width<k:
        return None,len(basis)
    R = rng('code'+str(w),g)
    for _ in range(256):
        c = unpack(combine(basis,R.getrandbits(len(basis))),width,k)
        solution = lift(c,w,g)
        if solution is not None:
            return solution,len(basis)
    if len(basis)>20:
        raise RuntimeError(('undecided',w,g,len(basis)))
    for i in range(1<<len(basis)):
        c = unpack(combine(basis,i),width,k)
        solution = lift(c,w,g)
        if solution is not None:
            return solution,len(basis)
    return None,len(basis)


def encode(rows,w,c,m=0):
    tab = [format(combine(c,x)^m,f'0{w}b') for x in range(1<<len(c))]
    assert len(set(tab))==len(tab)
    return [''.join(tab[x] for x in t) for t in rows]


def run(rows,k,w,lo,hi,complete=False):
    m = matrix(rows,k)
    delta = det(m)
    assert bareiss(m)==delta and delta
    mat = [[expand(v,w) for v in row] for row in m]
    f = expand(odd(delta),w)
    assert det(mat)==expand(delta,w)
    if complete:
        fs = Counter()
        for p in factors(odd(delta)).elements():
            fs.update(factors(expand(p,w)))
        left = 1
        hi = deg(f)+w-k
    else:
        fs,left = small_factors(f,hi)
    # Include every extra possible common factor, even if it is also in delta.
    for p in range(3,1<<(w-k+1),2):
        if factors(p)==Counter({p:1}):
            fs[p]+=(w-k)//deg(p)
    tried = {}
    hits = {}
    prime = list(sorted(fs))
    def visit(g,start):
        for j in range(start,len(prime)):
            p = prime[j]
            if fs[p]==0 or deg(g)+deg(p)>hi:
                continue
            h = mul(g,p)
            if len(tried)>=1000000:
                raise RuntimeError('cap')
            c,dim = find_code(mat,w,h)
            tried[h] = [dim,c is not None]
            if c is None:
                continue
            if deg(h)>=lo:
                z = masked(encode(rows,w,c),w,h)
                assert z is not None
                s,offset,t = z
                bits = encode(rows,w,c,offset)
                assert all(step_bits(b,h,s)==t==clock(b,h,s) for b in bits)
                hits[h] = [c,z]
            fs[p]-=1
            visit(h,j)
            fs[p]+=1
    visit(1,0)
    return dict(delta=hex(delta),bound_factors=fs,unneeded_degree=deg(left),tested=tried,hits=hits)


def control():
    checks = Counter()
    for i in range(12):
        R = rng('lin',i)
        k,w = (2,2+i%2)
        rows = [[R.randrange(4) for _ in range(n)] for n in [5,6,9,10]]
        if not det(matrix(rows,k)):
            checks['degenerate']+=1
            continue
        a = run(rows,k,w,1,6)
        brute = set()
        for c in permutations(range(1,1<<w),2):
            for m in range(1<<w):
                bits = encode(rows,w,c,m)
                checks['codes']+=1
                D,U,V,_ = reduce_column(bits)
                for g in range(3,128,2):
                    if not rem(V,g) and not rem(U,gcd(D,g)):
                        brute.add(g)
        assert set(a['hits'])==brute
        checks['packets']+=1
        checks['moduli']+=len(brute)
    for i in range(4):
        R = rng('linplant',i)
        g = [0x105,0x1b1,0x231,0x405][i]
        s,t,bits = plant(R,g,[v*7 for v in [9,10,12,16,19,21,24,27,32]])
        cols = [1<<j for j in range(7)]
        for _ in range(100):
            a,b = R.sample(range(7),2)
            cols[a] ^= cols[b]
        off = R.randrange(128)
        rev = {combine(cols,x)^off:x for x in range(128)}
        rows = [[rev[int(b[j:j+7],2)] for j in range(0,len(b),7)] for b in bits]
        assert g in run(rows,7,7,8,32)['hits']
        checks['planted']+=1
    return checks


if __name__=='__main__':
    start = perf_counter()
    out = {'controls':control()}
    print(out,flush=True)
    _,bodies = load()
    rows = [t[1:] for t in bodies]
    for w in [7,8,9]:
        a = run(rows,7,w,8,32)
        out[str(w)] = a
        print(w,a['bound_factors'],len(a['tested']),len(a['hits']),perf_counter()-start,flush=True)
    out['seconds'] = perf_counter()-start
    (OUT/'linear.json').write_text(json.dumps(out,indent=2)+'\n')
