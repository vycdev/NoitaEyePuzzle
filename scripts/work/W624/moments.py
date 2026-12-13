"""Exact M counts for a free suffix by inclusion-exclusion on bonds."""
from fifo import *
from math import comb, prod, sqrt
from functools import lru_cache
from itertools import product
from fractions import Fraction

def words(ns):
    if not sum(ns):
        yield ()
    for i,n in enumerate(ns):
        if n:
            for z in words(ns[:i]+(n-1,)+ns[i+1:]):
                yield (i,)+z

def kind(w,a,b):
    sub = [v for v in w if v in (a,b)]
    if sub[0]==sub[-1]:
        return 2
    if sum(u!=v for u,v in zip(sub,sub[1:]))==1:
        return 0
    return 1

@lru_cache(None)
def projection(ns,head):
    # Marked signs only. Even one contracted block still denotes a
    # recurring sign. For two disjoint comparisons shuffles interleave.
    if not ns:
        return (1,)
    if len(ns)==4:
        a = projection(ns[:2],head if head in (0,1) else -1)[0]
        b = projection(ns[2:],head-2 if head in (2,3) else -1)[0]
        return (a*b*comb(sum(ns),sum(ns[:2])),)
    stats = [0]*4 if len(ns)==2 else [0]
    for w in words(ns):
        t = ((head,)+w) if head>=0 else w
        k = kind(t,0,1)
        s = 1-2*(k==2)
        if len(ns)==2:
            stats[k+1] += 1
        else:
            s *= 1-2*(kind(t,0,2)==2)
        stats[0] += s
    return tuple(stats)

def blocks(n,first):
    for b in range(1,n+1):
        yield b-first,(-1)**(n-b)*comb(n-1,b-1)

@lru_cache(None)
def unmarked(rest):
    counts = {0:1}
    for n,first in rest:
        updated = Counter()
        for r,v in counts.items():
            for b,w in blocks(n,first):
                updated[r+b] += v*w*comb(r+b,b)
        counts = updated
    return counts

def moment(m,left):
    ns = Counter(m)
    signs = [k for k,n in ns.items() if n>=2]
    alltypes = sorted((n,k==left) for k,n in ns.items())
    @lru_cache(None)
    def mark(types):
        rest = alltypes.copy()
        for t in types:
            rest.remove(t)
        result = [0]*(4 if len(types)==2 else 1)
        for fixed in range(1+int(left in ns)):
            head = next((i for i,(_,a) in enumerate(types) if fixed and a),-1)
            other = unmarked(tuple((n,int(fixed and a)) for n,a in rest))
            for z in product(*(blocks(n,int(fixed and a)) for n,a in types)):
                q = tuple(b for b,w in z)
                mult = (-1)**fixed*prod(w for b,w in z)
                scale = mult*sum(v*comb(r+sum(q),r) for r,v in other.items())
                for i,t in enumerate(projection(q,head)):
                    result[i] += t*scale
        return result
    support = mark(())[0]
    edges = list(combinations(signs,2))
    def types(keys):
        return tuple((ns[k],k==left) for k in keys)
    totals = [0]*4
    for pair in edges:
        for i,t in enumerate(mark(types(pair))):
            totals[i] += t
    second = len(edges)*support
    products = Counter()
    for a,b in combinations(edges,2):
        common = set(a)&set(b)
        if common:
            keys = tuple(common)+tuple(sorted(set(a)^set(b)))
        else:
            keys = a+b
        products[types(keys)] += 1
    second += 2*sum(w*mark(t)[0] for t,w in products.items())
    assert sum(totals[1:])==len(edges)*support
    return support,*totals,second

def tiny():
    cases = 0
    for ns in [(2,2),(3,2,1),(4,3,2),(2,2,2,2),(3,2,2,2),(3,3,2,1),(3,2,1,1)]:
        m = [i for i,n in enumerate(ns) for _ in range(n)]
        for head in range(-1,len(ns)):
            brute = [0]*6
            for w in words(ns):
                if w[0]==head or not clean(w):
                    continue
                s,_,d,c,n,_ = enumerate_ends(w)
                for i,t in enumerate([1,s,d,c,n,s*s]):
                    brute[i] += t
            assert tuple(brute)==moment(m,head)
            cases += 1
    return cases

def main():
    start = time.perf_counter()
    x,f,spans = setup()
    out = dict(tiny=tiny())
    for name in ['W2','W3']:
        p = NAMES.index(name)
        assert f[p]==set(range(24))
        a,s,d,c,n,t = moment(x[p][24:],x[p][23])
        out[name] = dict(support=a,score=s/a,disjoint=d/a,overlap=c/a,inversions=n/a,
                         sd=sqrt(Fraction(a*t-s*s,a*a)),sums=[s,d,c,n,t])
        print(name,s/a,out[name]['sd'],flush=True)
    out.update(seconds=time.perf_counter()-start)
    (OUT/'moments.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
