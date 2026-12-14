"""Independent prefix certificate by rational sweeps inside the 2-row cells.

First follow all threshold lines over the 696-lag arrangement. Reconstruct only
cells supporting two viable rows by upper and lower envelopes. Then apply a
vertical slab sweep to the later lines inside each such cell.
"""
from functools import lru_cache
from fractions import Fraction as F
import json

from base import A, P, S, OUT, Budget, save
from geometry import sweep
from verify import Local

H1,H2 = 696,2400


@lru_cache(None)
def convert(j,choices):
    return sum(1<<(83*v+u) for v in range(83) for u in range(83)
               if choices >> ((u+v*j)%83)&1)


def envelope(lines):
    # Max of c+m*a, sorted slopes. Retain the active lines on (0,1).
    hull = []
    for m,c in sorted(lines):
        while hull:
            old,q,n,d = hull[-1]
            assert m>old
            if (q-c)*d > n*(m-old):
                break
            hull.pop()
        if not hull:
            hull.append((m,c,0,1))
        elif q-c < m-old:
            hull.append((m,c,q-c,m-old))
    return [(m,c) for m,c,n,d in hull]


def polygon(lines,word):
    low = [(0,0)]
    high = [(P,-P)]
    for i,(m,c) in enumerate(lines):
        if word>>i&1:
            low.append((m,c))
        else:
            high.append((-m,-c))
    low = envelope(low)
    high = [(-m,-c) for m,c in envelope(high)]
    vertices = set()
    for a in (F(0),F(1)):
        lo = max(c+m*a for m,c in low)
        hi = min(c+m*a for m,c in high)
        if lo<=hi:
            vertices.update([(a,lo),(a,hi)])
    for i,(m,c) in enumerate(low+high):
        for t,h in (low+high)[:i]:
            a = F(c-h,t-m)
            z = c+m*a
            if 0<a<1 and max(q+r*a for r,q in low)<=z<=min(q+r*a for r,q in high):
                vertices.add((a,z))
    assert len(vertices)>=3
    return low,high,vertices


def vertical(fixed,lines,budget):
    """z=p*b. Use W681's vertical bands and exact concurrent cuts."""
    lo,hi,vertices = polygon(lines[:H1+1],fixed)
    simple = [(a.numerator,a.denominator,int(z*a.denominator)) for a,z in vertices]
    assert all((z*a.denominator).denominator==1 for a,z in vertices)
    cuts = {a for a,z in vertices}
    var = []
    for j in range(H1+1,len(lines)):
        m,c = lines[j]
        signs = [z-m*v-c*w for v,w,z in simple]
        if min(signs)>=0:
            fixed |= 1<<j
        elif max(signs)>0:
            var.append((m,c,1<<j))
    edges = lo+hi
    def band(a):
        return max(c+m*a for m,c in lo),min(c+m*a for m,c in hi)
    for m,c,bit in var:
        for t,h in edges:
            a = F(h-c,m-t)
            if 0<a<1:
                l,u = band(a)
                if l<=c+m*a<=u:
                    cuts.add(a)
        edges.append((m,c))
    cuts = sorted(cuts)
    seen = set()
    for a,b in zip(cuts,cuts[1:]):
        mid = (a+b)/2
        l,u = band(mid)
        assert l<u
        code = fixed
        inside = []
        for m,c,bit in var:
            z = c+m*mid
            if z<=l:
                code |= bit
            elif z<u:
                inside.append((z,bit))
        seen.add(code)
        for z,bit in sorted(inside):
            code |= bit
            seen.add(code)
    budget.check(len(seen))
    return seen,vertices


def run():
    b = Budget()
    ref = json.loads((OUT/'affine.json').read_text())
    xs = [S*pow(A,-i,P)%P for i in range(H2+1)]
    lines = [(-x,P-82*x%P) for x in xs]
    masks = [0]*5
    totals = [set() for _ in masks]
    cache = {}
    bound = [0]*5
    def advance(prev,j,code):
        out = {}
        for e,existing in prev.items():
            if e not in cache:
                cache[e] = Local(xs[e:(H1 if j<=2 else H2)+1],83,P,('held_force',))
            peak,options = cache[e].get(code>>e)
            for d,valid in options.items():
                bits = existing & convert(j-1,valid['held_force'])
                if bits:
                    out[e+d] = out.get(e+d,0)|bits
                    masks[j] |= bits
                    bound[j] = max(bound[j],d)
        totals[j].update(out)
        return out
    base = good = probes = 0
    for word in sweep(xs[:H1+1],83,b):
        base += 1
        after1 = advance({0:-1},1,word)
        after2 = advance(after1,2,word)
        if not after2:
            continue
        good += 1
        cells,_ = vertical(word,lines,b)
        probes += len(cells)
        for code in cells:
            after3 = advance(after2,3,code)
            if after3:
                advance(after3,4,code)
    assert list(map(hex,masks[1:])) == ref['masks'][1:5]
    summary = dict(prefix_cells=base,positive=good,refined=probes,
                   horizons=[H1,H2],max_lengths=bound[1:],depths=list(map(len,totals[1:])),
                   masks=list(map(hex,masks[1:])),counts=[bin(m).count('1') for m in masks[1:]],
                   resources=b.report())
    print({k:v for k,v in summary.items() if k!='masks'})
    save('limits',summary)


if __name__ == '__main__':
    run()
