"""Uniform legal block sampler for high-multiplicity controls."""
from collections import Counter
from itertools import permutations, product
from math import prod


def setup(x,g):
    vals = [x[i] for i in g]
    counts = Counter(vals)
    ds = [len(g)-k if k and g[k-1]+1==i else 0 for k,i in enumerate(g)]
    used = list(filter(bool,ds))
    rs = sorted(r for c in counts.values() for r in range(c))
    bound = prod(d-r for d,r in zip(used,rs[:len(used)][::-1]))
    assert bound>0
    return vals,dict(counts),ds,bound


def draw(info,rand):
    vals,counts,ds,bound = info
    while True:
        bag = vals.copy()
        remaining = counts.copy()
        acc,prev = 1,None
        z = []
        for d in ds:
            if d:
                good = d-remaining[prev]
                if not good:
                    break
                acc *= good
            j = rand.randrange(len(bag))
            while d and bag[j]==prev:
                j = rand.randrange(d)
            prev = bag[j]
            remaining[prev] -= 1
            bag[j] = bag[-1]
            bag.pop()
            z.append(prev)
        else:
            assert acc<=bound
            if rand.randrange(bound)<acc:
                return z


def sampler(packet,groups):
    panels = [[(g,setup(x,g)) for g in gs] for x,gs in zip(packet,groups)]
    def sample(rand):
        out = []
        for x,info in zip(packet,panels):
            y = list(x)
            while True:
                for g,s in info:
                    for i,v in zip(g,draw(s,rand)):
                        y[i] = v
                if all(a!=b for a,b in zip(y,y[1:])):
                    break
            out.append(tuple(y))
        return out
    return sample


def check():
    from fractions import Fraction
    n = 0
    for word in ('aabbbcc','aaabbc','aaaabc','aabbcd','abcde'):
        for gaps in product((1,2),repeat=len(word)-1):
            g = [0]
            for gap in gaps:
                g.append(g[-1]+gap)
            x = dict(zip(g,word))
            paths = [z for z in set(permutations(word))
                     if all(t==2 or i!=j for t,i,j in zip(gaps,z,z[1:]))]
            if not paths:
                continue
            vals,counts,ds,bound = setup(x,g)
            probs = set()
            for z in paths:
                c = counts.copy()
                p = Fraction(1)
                a = 1
                for k,v in enumerate(z):
                    available = sum(c.values())
                    if ds[k]:
                        available -= c[z[k-1]]
                        a *= available
                    p *= Fraction(c[v],available)
                    c[v] -= 1
                assert 0<a<=bound,(z,g,ds,a,bound)
                probs.add(p*Fraction(a,bound))
                n += 1
            assert len(probs)==1
    print(n,'uniform paths')


if __name__=='__main__':
    check()
