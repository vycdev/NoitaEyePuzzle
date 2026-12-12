"""One-sided exact finite-population certificates for FI true-class spacing."""
from audit import separate
from source import MASK,L,OUT,top
from collections import Counter
import math, json, decimal, time, sys
from fractions import Fraction

BITS = 11
GRID = 1<<BITS
DEN = 1<<64

def floor_bin(a,b):
    # floor(log2(a/b)*GRID), with the final rounding determined exactly.
    x,y = a**GRID,b**GRID
    k = x.bit_length()-y.bit_length()
    if (x<<max(-k,0)) < (y<<max(k,0)):
        k-=1
    assert (x<<max(-k,0)) >= (y<<max(k,0))
    j=k+1
    assert (x<<max(-j,0)) < (y<<max(j,0))
    return k

def table():
    # 2^(j/GRID) times DEN rounded down, by fixing each bit.
    vals = []
    with decimal.localcontext() as c:
        c.prec = 40
        for j in range(GRID):
            k = int(decimal.Decimal(2)**(decimal.Decimal(j)/GRID)*DEN)
            target = 1<<(64*GRID+j)
            assert k**GRID<=target<(k+1)**GRID
            vals.append(k)
    return vals

def coefficients(a,b):
    # libmpdec multiplication is exact for large enough integral precision.
    # No carry crosses the fixed-width digit assigned to each coefficient.
    width = len(str(sum(a.values())*sum(b.values())))
    def encode(tab):
        s = ''.join(str(tab.get(i,0)).zfill(width) for i in range(max(tab),min(tab)-1,-1))
        return decimal.Decimal(s)
    n = max(a)+max(b)-min(a)-min(b)+1
    with decimal.localcontext() as c:
        c.prec = n*width
        c.Emax = decimal.MAX_EMAX
        c.traps[decimal.Inexact]=True
        c.traps[decimal.Rounded]=True
        s = str(encode(a)*encode(b)).zfill(c.prec)
        assert s.isdigit() and len(s)==c.prec
    out = {}
    high = max(a)+max(b)
    for i in range(n):
        v = int(s[width*i:width*(i+1)])
        if v:
            out[high-i] = v
    assert sum(out.values())==sum(a.values())*sum(b.values())
    return out

def merge(polys):
    while len(polys)>1:
        polys.sort(key=lambda t:max(t)-min(t))
        a,b = polys[:2]
        polys = polys[2:]+[coefficients(a,b)]
    return polys[0]

def certify(tab,roots):
    # Round each likelihood ratio lower still to an integer times 2^-64.
    total = sum(tab.values())
    accepted = spent = 0
    for j in sorted(tab):
        q,r = divmod(j,GRID)
        ratio = (roots[r]<<q) if q>=0 else (roots[r]>>-q)
        if 12*(spent+tab[j]*ratio)>total*DEN:
            # Add the exact fraction of this bin affordable.
            rate = Fraction(accepted,total)+Fraction(total*DEN-spent*12,12*ratio*total)
            return dict(numerator=rate.numerator,denominator=rate.denominator,upper=float(rate),
                        below=rate<Fraction(3,4),threshold_bin=j,states=len(tab),total=total)
        spent+=tab[j]*ratio
        accepted+=tab[j]
    return dict(upper=1,below=False,total=total)

def signatures(seq,n,runs):
    # Sequential word consumption, no token indices or offsets from source.py.
    starts = len(seq)-max(L)+1
    counts = Counter()
    for i in range(starts):
        hit = []
        j = 0
        while j<n:
            if seq[i]==0:
                hit.append(j)
            j+=seq[i] or 1
            i+=1
        key = []
        for l,r in runs:
            sites = [x for x in hit if l<=x<r]
            key.append((len(sites),tuple(y-x for x,y in zip(sites,sites[1:]))))
        counts[len(hit),tuple(key)]+=1
    return counts

def panel(seq,n,runs):
    counts = signatures(seq,n,runs)
    freq = Counter()
    for (m,key),p in counts.items():
        freq[m]+=p
    bins = Counter()
    free = sum(r-l for l,r in runs)
    qmass = Fraction()
    for (m,key),p in counts.items():
        ways = math.comb(n-free,m-sum(k for k,g in key))
        for (k,g),(l,r) in zip(key,runs):
            if k:
                ways*=r-l-sum(g)
        d = math.comb(n,m)
        qmass+=Fraction(freq[m]*ways,d)
        bins[floor_bin(freq[m]*ways,p*d)]+=p
    assert qmass<=sum(freq.values())
    return bins

def main():
    t = time.perf_counter()
    if hasattr(sys,'set_int_max_str_digits'):
        sys.set_int_max_str_digits(0)
    dev,test = separate('FI')
    codes = top(dev)
    seq = [0 if w in codes else len(w) for w in test]
    roots = table()
    a,b = {-4:120,3:22,6:1},{-2:3,2:4,3:1}
    check = Counter()
    for x,p in a.items():
        for y,q in b.items():
            check[x+y]+=p*q
    assert coefficients(a,b)==check
    res = dict(grid=GRID)
    for name,runs,start in [('held',MASK,4),('full',[[(0,n)] for n in L],0)]:
        polys = [panel(seq,n,m) for n,m in list(zip(L,runs))[start:]]
        print(name,[(len(z),min(z),max(z)) for z in polys],flush=True)
        res[name] = certify(merge(polys),roots)
        assert res[name]['total']==(len(seq)-max(L)+1)**(9-start)
        print(name,res[name],flush=True)
    (OUT/'certificate.json').write_text(json.dumps(res,indent=2)+'\n')
    print(time.perf_counter()-t)

if __name__=='__main__':
    main()
