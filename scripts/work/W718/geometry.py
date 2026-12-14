"""One exact clipping tree and a separate sweep along every bin threshold."""
from fractions import Fraction as F
from functools import lru_cache
from math import gcd

from base import A, P, LIMIT, helpers, center

TRIANGLE = [(0,0,1),(0,1,1),(1,0,1)]


@lru_cache(None)
def splitter(p):
    return helpers('scripts/work/W681/equal_width.py', ('divide',), gcd=gcd, P=p)[0]


def rational(poly):
    return [(F(a,w),F(b,w)) for a,b,w in poly]


def point(poly):
    return center(rational(poly))


def stream(x, count, p=P, mult=A):
    inv = pow(mult,-1,p)
    for _ in range(count):
        yield x
        x = inv*x%p


def gap(x, n, p=P, mult=A):
    # W681/intervals.py's bracket bound, expressed as the lag of a repeat.
    lo, hi = 0,p
    for d,y in enumerate(stream(x,LIMIT+1,p,mult)):
        if not d:
            continue
        if y == x:
            return d
        if y < x:
            lo = max(lo,y)
        else:
            hi = min(hi,y)
        if lo and hi < p and n*(hi-lo) <= p:
            return d
    return LIMIT


def leaves(x,n,budget,poly=TRIANGLE,p=P,mult=A):
    """Take a fresh or inherited region through the first previous terminal.
    A sign prefix is stored low bit first with a sentinel above the last bit.
    """
    divide = splitter(p)
    budget.check(1)
    active = [(poly,None,0)]
    for d,y in enumerate(stream(x,LIMIT+1,p,mult)):
        q,r = divmod((n-1)*y,p)
        assert r
        bit = 1<<d
        nxt = []
        splits = 0
        for parent,terminal,word in active:
            for high,child in divide(parent,y,p-r):
                val = q+high
                code = word | (bit if high else 0)
                if child is not parent:
                    splits += 1
                if val == terminal:
                    yield code | (bit<<1),child
                else:
                    nxt.append((child, val if terminal is None else terminal, code))
        budget.check(splits)
        if not nxt:
            return
        active = nxt
    raise TimeoutError('no repeat in lookback')


def sweep(states,n,budget,p=P):
    """Yield every open cell once by the comparison bit vector.
    Visit both sides of each open line segment between consecutive crossings
    instead of taking redundant vertical probes inside every slab.
    """
    masks = {}
    for d,s in enumerate(states):
        masks[s] = masks.get(s,0) | (1<<d)
    lines = []
    for s,mask in masks.items():
        c = p - (n-1)*s%p
        assert 0 < c < p
        lines.append((c,s,mask))
    lines.sort()
    assert len({c for c,s,_ in lines}) == len(lines)
    seen = set()
    below = 0
    for c,s,mask in lines:
        # z=p*b=c-a*s lies strictly between 0 and p*(1-a).
        ub,den = (c,s) if c < s else (p-c,p-s)
        crossings = {}
        for h,t,other in lines:
            v,w = h-c,t-s
            if w < 0:
                v,w = -v,-w
            if 0 < v and v*den < ub*w:
                cut = F(v,w)
                crossings[cut] = crossings.get(cut,0) | other
        code = below
        for flip in [0]+[crossings[v] for v in sorted(crossings)]:
            code ^= flip
            for key in (code, code|mask):
                if key not in seen:
                    seen.add(key)
                    yield key
        below |= mask
        budget.check()
    budget.check(len(seen))


def sweep_local(x,n,budget,p=P,mult=A):
    # Direct powers, plus bit masks for both possible terminal labels.
    horizon = gap(x,n,p,mult)
    xs = [x*pow(mult,-d,p)%p for d in range(horizon+1)]
    base = [(n-1)*y//p for y in xs]
    masks = [[0,0],[0,0]]
    for d,q in enumerate(base[1:],1):
        for flag in (0,1):
            t = q+flag-base[0]
            if t in (0,1):
                masks[t][flag] |= 1<<d
    paths = set()
    cells = 0
    for word in sweep(xs,n,budget,p):
        cells += 1
        low,high = masks[word&1]
        hits = (~word & low) | (word & high)
        if not hits:
            raise TimeoutError('unresolved repeat at cap')
        stop = (hits & -hits)<<1
        paths.add((word & (stop-1)) | stop)
    return paths,cells,horizon


def values(x,n,word,p=P,mult=A):
    return [((n-1)*y)//p + ((word>>d)&1)
            for d,y in enumerate(stream(x,word.bit_length()-1,p,mult))]


def witness(xs,n,code,p=P):
    """Recover a rational point from a sign vector by eliminating b."""
    low = [(0,0)]
    high = [(p,p)]
    for i,x in enumerate(xs):
        side = low if (code>>i)&1 else high
        side.append((p - (n-1)*x%p,x))
    l,u = F(0),F(1)
    for c,s in low:
        for h,t in high:
            # c-s*a < h-t*a
            if s > t:
                l = max(l,F(c-h,s-t))
            elif s < t:
                u = min(u,F(c-h,s-t))
            else:
                assert c < h
    assert l < u
    a = (l+u)/2
    b0 = max(c-s*a for c,s in low)
    b1 = min(c-s*a for c,s in high)
    assert b0 < b1
    return a,(b0+b1)/(2*p)
