"""Complete joint inventory mass functions. Keep D and S, integrate sign noise."""
import itertools
from collections import defaultdict, Counter
from functools import lru_cache
from math import prod, comb, fsum
from law import counts, histogram, ratios

STRIDE = 128


@lru_cache(None)
def component(k,runs):
    # Base-128 exponent addition is exact since packet panels use <=83 signs.
    return tuple((d*STRIDE+s,n) for (d,s),n in counts(k,runs).items())


def joint(word,bank,check=False):
    runs = defaultdict(list)
    for c,group in itertools.groupby(word):
        runs[c].append(len(list(group)))
    factors = sorted((component(bank[c],tuple(sorted(sizes))) for c,sizes in runs.items()),key=len)
    h = {0:1}
    for terms in factors:
        if len(terms)==1:
            (i,a), = terms
            h = {j+i:a*b for j,b in h.items()}
        else:
            layer = defaultdict(int)
            for i,a in terms:
                for j,b in h.items():
                    layer[i+j] += a*b
            h = layer
    if check:
        out = defaultdict(lambda:[0,0,0])
        for key,n in h.items():
            d,s = divmod(key,STRIDE)
            v = out[d]
            v[0] += n
            v[1] += n*s
            v[2] += n*s*s
        assert out==histogram(word,bank)
        assert all(1<=d<=83 for d in out)
    return h


def addhist(mass,h):
    total = sum(h.values())
    sizes = defaultdict(int)
    for code,n in h.items():
        mass[code] += n/total
        sizes[code//STRIDE] += n
    # Probability that a particular j-set of nonhead names is missed.
    pj = [0.]*(84-min(sizes))
    for d,n in sizes.items():
        p = n/total
        for j,r in enumerate(ratios(83,d)):
            pj[j] += p*r
    return pj


def cover(miss):
    z = fsum((-1)**j*comb(82,j)*prod(col) for j,col in enumerate(zip(*miss)))
    assert 0<z<1.00000000001
    return z


def brute():
    """Enumerate all allowed words with up to 3 signs per letter."""
    tested = 0
    for n in range(1,7):
        for letters in itertools.product('AB',repeat=n):
            w = ''.join(letters)
            for a,b in itertools.product(range(1,4),repeat=2):
                bank = dict(A=a,B=b)
                if (a==1 and 'AA' in w) or (b==1 and 'BB' in w):
                    continue
                draws = [range(a) if c=='A' else range(a,a+b) for c in w]
                empirical = Counter()
                for seq in itertools.product(*draws):
                    if all(i!=j for i,j in zip(seq,seq[1:])):
                        empirical[len(set(seq))*STRIDE+list(Counter(seq).values()).count(1)] += 1
                assert empirical==joint(w,bank,True)
                tested += 1
    return tested
