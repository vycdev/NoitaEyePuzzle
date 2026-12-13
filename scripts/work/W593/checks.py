"""Independent shift register, tiny exhaustive checks and modular rank test."""
from itertools import product, combinations
from hashlib import sha256
from random import Random
from poly import Field, ONE, X, trim


def rng(arm, i):
    return Random(int.from_bytes(sha256(f'W593|{arm}|{i}'.encode()).digest(), 'big'))


def register(row, f, s, p):
    if len(f)==1: return ()
    z = list(s) + [0]*(len(f)-1-len(s))
    for c in row:
        top = z.pop()
        z.insert(0, c)
        if top:
            for j in range(len(z)):
                z[j] = (z[j]-top*f[j]) % p
    return trim(z)


def polys(p, d):
    for low in product(range(p), repeat=d):
        if low[0]:
            yield low + ONE


def brute(records, p, bound, free):
    hits, total = set(), 0
    for d in range(1, bound+1):
        for f in polys(p, d):
            starts = product(range(p), repeat=d) if free else [()]
            for s in starts:
                total += 1
                r = register(records[0], f, s, p)
                if all(register(t, f, s, p) == r for t in records[1:]):
                    hits.add(f)
    # A compatible composite always has a compatible proper factor.
    primes = {f for f in hits if not any(len(g)<len(f) and not register(f[::-1], g, (), p)
                                          for g in hits)}
    return primes, total, hits


def tiny():
    counts = dict(tests=0, starts=0, intact=[0,0], changed=[0,0], composite=0)
    for i in range(24):
        p = [3,5,7][i%3]
        R, F = rng('tiny', i), Field(p)
        root = R.randrange(1,p)
        f = (root*root%p, (-2*root)%p, 1)
        s, r = (R.randrange(p),R.randrange(1,p)), (R.randrange(p),R.randrange(p))
        rows = []
        for n in [3,3,4,5,6,7,8,9,10]:
            data = [R.randrange(p) for _ in range(n-2)]
            if len(rows) == 1:
                data = [(rows[0][0]+1)%p]
            tail = F.sub(r, F.mod(F.add(tuple([0,0]+data[::-1]), (0,)*n+s), f))
            rows.append(data + list((tail+(0,0))[:2][::-1]))
        assert all(register(t,f,s,p)==trim(r) for t in rows)
        for tag in ['intact','changed']:
            if tag == 'changed':
                rows[-1][-1] = (rows[-1][-1]+1)%p
                assert register(rows[-1],f,s,p)!=trim(r)
            # Same length leading pair differs by a degree-two polynomial.
            for free in [False, True]:
                factors, total, hits = brute(rows,p,2,free)
                result = F.check(rows, free, True)
                assert factors == {q['f'] for q in result['factors'] if q['ok']}
                if free: assert (f in hits) == (tag=='intact')
                for q in result['factors']:
                    assert q['residues']==[register(t,q['f'],q['s'],p) for t in rows]
                counts['tests'] += 1
                counts['starts'] += total
                counts[tag][free] += bool(factors)
                counts['composite'] += len(hits)-len(factors)
    return counts


def audit_factors():
    total = 0
    for p, limit in [(2,9),(3,6),(5,4)]:
        F = Field(p)
        primes = []
        for d in range(1,limit+1):
            for h in polys(p,d):
                fac = [f for f in primes if not register(h[::-1],f,(),p)]
                if not fac:
                    fac = [h]
                    primes.append(h)
                assert sorted(fac)==F.factors(h)
                total += 1
    F = Field(83)
    assert F.check([[1],[1],[1]],False)['infinite']
    assert F.check([[1],[1,1],[1,1,1]],True)['infinite']
    # Proportional rows with unequal lengths, no common original solution at x=1.
    assert not F.check([[1],[1,1],[1,1,1]],False)['count']
    assert F.check([[0],[1,0],[1,1,1]],True)['count']==0
    return total


def combine(*terms):
    out = [0]*max(len(v)+k for _,v,k in terms)
    for sign, v, k in terms:
        for i, c in enumerate(v):
            out[i+k] += sign*c
    return trim([z%83 for z in out])


def certificate(rows, free, result):
    """Rebuild determinants from shifted records and check the ideal in both directions."""
    a = [combine((1,t[::-1],0),(-1,rows[0][::-1],0)) for t in rows[1:]]
    lens = list(map(len,rows))
    if free:
        eq = [combine((1,a[i],lens[j+1]),(-1,a[i],lens[0]),
                      (-1,a[j],lens[i+1]),(1,a[j],lens[0]))
              for i,j in combinations(range(len(a)),2)]
    else:
        eq = a
    h = tuple(result['gcd'])
    acc = [0]*max(len(eq[int(j)])+len(w) for j,w in result['weights'].items())
    for j,w in result['weights'].items():
        for k,c in enumerate(w):
            for l,b in enumerate(eq[int(j)]):
                acc[k+l] += b*c
    assert trim([z%83 for z in acc])==h
    assert all(not register(t[::-1],h,(),83) for t in eq)
    rest = list(h)
    while not rest[0]:
        rest.pop(0)
    for info in result['factors']:
        f = info['f']
        assert len(f)==2  # independent linear-factor check for this packet
        assert info['residues']==[register(t,f,info['s'],83) for t in rows]
        if not info['ok']:
            assert not any(len({register(t,f,(z,),83) for t in rows})==1
                           for z in (range(83) if free else [0]))
        assert not register(rest[::-1],f,(),83)
        while not register(rest[::-1],f,(),83):
            for k in range(len(rest)-1,0,-1):
                rest[k-1] = (rest[k-1]-f[0]*rest[k])%83
            rest.pop(0)
    assert rest==[1]


def rank_replay(records, free):
    # Work modulo a single necessary relation, test the ideal in that finite space.
    base = records[0]
    D = {len(t)-len(base):combine((1,t[::-1],0),(-1,base[::-1],0))
         for t in records[1:]}
    assert len(D)==8 and min(D)==3 and 4 in D
    if free:
        # q=s x^n0 (x-1); D4-xD3 = -q. No division in this step.
        q = combine((1,D[3],1),(-1,D[4],0))
        eq = [combine((1,d,0),*((1,q,k) for k in range(j))) for j,d in D.items()]
    else:
        eq = list(D.values())
    # x is excluded. Multiplying an equation by a unit preserves its solutions.
    eq = [v[next(k for k,c in enumerate(v) if c):] for v in eq if v]
    h = min(eq,key=len)
    m = len(h)-1
    h = tuple(c*pow(h[-1],-1,83)%83 for c in h)
    pivots = {}
    used = 0
    for row in eq:
        if len(pivots)==m:
            break
        w = register(row[::-1],h,(),83)
        if not w:
            continue
        used += 1
        for _ in range(m):
            v = w
            while v and len(v) in pivots:
                v = combine((1,v,0),(-v[-1],pivots[len(v)],0))
            if not v:
                break  # later multiples redundant by closure of previous generator spans
            pivots[len(v)] = tuple(c*pow(v[-1],-1,83)%83 for c in v)
            w = register([0],h,w,83)
    return dict(dimension=m,rank=len(pivots),generators=used)
