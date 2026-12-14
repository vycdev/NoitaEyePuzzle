"""Independent length-column reduction. No import of binary.py."""
from math import gcd


def reduce_column(bits, return_rows=False):
    # Anchor last, reduce binomials by simultaneous shift/XOR row additions.
    b = [int(x,2) for x in bits]
    n = [len(x) for x in bits]
    rows = [((1<<k)^(1<<n[-1]),x^b[-1]) for k,x in zip(n[:-1],b)]
    d,u = 0,0
    rest = []
    for a,v in rows:
        while a:
            if a.bit_length()>d.bit_length():
                d,u,a,v = a,v,d,u
                if not a:
                    break
            shift = d.bit_length()-a.bit_length()
            d ^= a<<shift
            u ^= v<<shift
        rest.append(v)
    if return_rows:
        return rest
    # Binary gcd, discarding X factors since only odd moduli matter.
    r = 0
    for v in rest:
        while v:
            v >>= (v&-v).bit_length()-1
            if not r:
                r = v
                break
            if v<r:
                v,r = r,v
            v ^= r
    step = 0
    for k in n:
        step = gcd(step,abs(k-n[-1]))
    assert d==(((1<<step)^1)<<min(n))
    return d,u,r,step


def residue(a,g):
    v = 0
    for c in bin(a)[2:]:
        v = (v<<1) | (c=='1')
        if v.bit_length()>=g.bit_length():
            v ^= g
    return v


def compatible(d,u,r,g):
    if residue(r,g):
        return False
    a,b = g,residue(d,g)
    while b:
        a,b = b,residue(a,b)
    return residue(u,a)==0


def step_bits(bits,g,s):
    for c in bits:
        s = 2*s+int(c)
        if s.bit_length()==g.bit_length():
            s ^= g
    return s


def brute(bits,hi):
    tab = {}
    for g in range(3,1<<(hi+1),2):
        for s in range(1<<(g.bit_length()-1)):
            ends = {step_bits(x,g,s) for x in bits}
            if len(ends)==1:
                tab.setdefault(g,set()).add((s,ends.pop()))
    return tab
