"""Integer path counts and independent checks for three parallel chains."""
from collections import Counter
from itertools import product
from math import perm

PART = [(0,1,2), (0,0,1), (0,1,0), (0,1,1), (0,0,0)]
COST = [(0,0),(1,0),(1,0),(1,0),(3,1)]


def canon(xs):
    names = {}
    return tuple(names.setdefault(x,len(names)) for x in xs)


def edges(q, old):
    n = len(set(old))
    counts = Counter()

    def extend(new, k):
        if len(new) == 3:
            counts[PART.index(canon(new))] += perm(q-n,k)
            return
        for x in range(n+k+1):
            if old and x == old[len(new)]:
                continue
            extend(new+(x,), k+(x == n+k))
    extend((),0)
    assert sum(counts.values()) == (q-bool(old))**3
    return counts


def joint(q, runs):
    table = [edges(q, old) for old in PART+[()]]
    dp = {(-1,0,0):1}
    for size in runs:
        for i in range(size):
            nxt = Counter()
            for (prev,p,t), paths in dp.items():
                for state, mult in table[prev if i else -1].items():
                    a,b = COST[state]
                    nxt[state,p+a,t+b] += paths*mult
            dp = nxt
    out = Counter()
    for (_,p,t), v in dp.items():
        out[p,t] += v
    assert sum(out.values()) == q**(3*len(runs))*(q-1)**(3*(sum(runs)-len(runs)))
    return +out


def brute():
    checks = []
    for q in range(3,6):
        for size in range(1,4):
            walks = [w for w in product(range(q),repeat=size)
                     if all(x!=y for x,y in zip(w,w[1:]))]
            dist = Counter()
            for a,b,c in product(walks,repeat=3):
                p = t = 0
                for x,y,z in zip(a,b,c):
                    p += (x==y)+(y==z)+(z==x)
                    t += x==y==z
                dist[p,t] += 1
            assert dist == joint(q,[size]), (q,size,dist,joint(q,[size]))
            checks.append([q,size,sum(dist.values())])
    return checks


def replay(q, runs):
    # Independent inclusion-exclusion. Each new block takes a different name.
    # A subset of the three forbidden coordinate matches pins some blocks.
    def weight(old,new):
        k = len(set(new))
        if not old:
            return perm(q,k)
        w = 0
        for bits in product(range(2),repeat=3):
            pins = {(a,b) for a,b,i in zip(old,new,bits) if i}
            if len(dict(pins)) == len({b for a,b in pins}) == len(pins):
                w += (-1)**sum(bits)*perm(q-len(pins),k-len(pins))
        return w

    out = Counter({(0,0):1})
    transitions = {(a,b):weight(a,b) for a in PART+[()] for b in PART}
    for n in runs:
        d = Counter()
        for seq in product(PART,repeat=n):
            v = 1
            for a,b in zip(((),)+seq,seq):
                v *= transitions[a,b]
            hist = Counter(len(set(s)) for s in seq)
            d[hist[2]+3*hist[1],hist[1]] += v
        c = Counter()
        for (p,t),x in out.items():
            for (r,u),y in d.items():
                c[p+r,t+u] += x*y
        out = c
    return out


if __name__ == '__main__':
    print(brute())
