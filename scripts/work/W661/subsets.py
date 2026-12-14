"""Subset certificates for every degree. See WORK_W661 follow-up 1."""
from collections import Counter
from itertools import combinations
import json
from time import perf_counter
from binary import deg, rem, gcd, odd, factors, mul, quotient, eliminant, states, clock
from replay import reduce_column, compatible, step_bits
from packet import load, menu, rng
from run import OUT, plant, flip


def maximum(d,u,r):
    # gcd(g,d)|u. Remove excess powers without factoring r.
    if not d:
        return odd(gcd(u,r))
    if not r:
        return 0
    a = gcd(r,d)
    while True:
        bad = quotient(a,gcd(a,u))
        if bad==1:
            return r
        r = quotient(r,bad)
        a = gcd(r,d)


def least(g):
    if deg(g)<40:
        return min(factors(g))
    # Frobenius gcd finds first occupied degree. Split only that block.
    f = 2
    for i in range(1,deg(g)//2+1):
        sq = int('0'.join(bin(f)[2:]),2)
        f = rem(sq,g)
        a = gcd(f^2,g)
        if a!=1:
            return a if deg(a)==i else min(factors(a))
    return g


def analyze(bits):
    d,u,r,step = reduce_column(bits)
    rec = [(len(b),int(b,2)) for b in bits]
    h = eliminant(rec)
    assert h==((r<<step)^r)
    if not d:
        assert r==odd_gcd_differences(rec) and not u
    m = maximum(d,u,r)
    if m==1:
        return m,None
    if not m:
        p = 3
        while not compatible(d,u,r,p) or factors(p)!=Counter({p:1}):
            p += 2
    else:
        p = least(m)
        assert not rem(m,p)
    assert compatible(d,u,r,p)
    return m,p


def odd_gcd_differences(rec):
    v = 0
    for _,x in rec:
        v = gcd(v,x^rec[0][1])
    return odd(v)


def replay(bits,g):
    s,t,_ = states([(len(b),int(b,2)) for b in bits],g)
    assert all(clock(b,g,s)==step_bits(b,g,s)==t for b in bits)
    return [hex(g),hex(s),hex(t)]


def test():
    count = 0
    for i in range(40):
        R = rng('subset',i)
        g = (1<<(2+i%8))|1
        lens = [[13]*4,[12,15,21,24],[12,16,19,23]][i%3]
        _,_,b = plant(R,g,lens)
        for bits in (b,flip(b,1,1)):
            m,p = analyze(bits)
            rec = [(len(t),int(t,2)) for t in bits]
            for a in range(3,256,2):
                count += 1
                assert (states(rec,a) is not None)==(not rem(m,a) if m else compatible(*reduce_column(bits)[:3],a))
            if p:
                replay(bits,p)
            if m and m!=1:
                replay(bits,m)
    return count


def main():
    start = perf_counter()
    checks = test()
    _,rows = load()
    arms = {}
    seen = {}
    for name,bits in menu(rows):
        # Common leading word can be absorbed into S, common trailing word
        # can be undone because X is invertible. Report payload representatives.
        if name[0]=='B' or tuple(bits) in seen:
            continue
        seen[tuple(bits)] = name
        entries = []
        best = {}
        for k in range(9,2,-1):
            counts = Counter()
            leasts = {}
            for ix in combinations(range(9),k):
                b = [bits[i] for i in ix]
                m,p = analyze(b)
                counts['tested']+=1
                if m==1:
                    continue
                tag = ''.join(str(i+1) for i in ix)
                leasts[tag] = hex(p)
                counts['positive']+=1
                if 'positive' not in best:
                    best['positive'] = [tag,replay(b,p)]
                if not m or deg(m)>=8:
                    counts['wide']+=1
                    if 'wide' not in best:
                        g = m
                        if not g:
                            g = p
                            while deg(g)<8:
                                g = mul(g,p)
                        best['wide'] = [tag,replay(b,g)]
            entries.append([k,counts,leasts])
        arms[name] = dict(best=best,entries=entries)
        print(name,[(k,dict(c)) for k,c,_ in entries],perf_counter()-start,flush=True)
    (OUT/'subsets.json').write_text(json.dumps(dict(arms=arms,checks=checks,
        seconds=perf_counter()-start),indent=2)+'\n')


if __name__=='__main__':
    main()
