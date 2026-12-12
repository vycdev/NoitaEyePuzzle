"""Count and sample flanks conditional on every observed literal prefix length."""
from collections import Counter, defaultdict
from functools import lru_cache
from fractions import Fraction
from itertools import product, permutations, combinations_with_replacement, chain
from math import comb, prod
import json
import time
import header as h


@lru_cache(None)
def first_count(n, rest):
    # Glue chosen links of each color's occurrence chain. Reserve the first
    # block for the specified color. Interleave all remaining blocks.
    p = {b-1: (-1)**(n-b)*comb(n-1, b-1) for b in range(1, n+1)}
    for m in rest:
        q = defaultdict(int)
        for b in range(1, m+1):
            c = (-1)**(m-b)*comb(m-1, b-1)
            for k, v in p.items():
                q[k+b] += v*c*comb(k+b, b)
        p = q
    return sum(p.values())


def weights(tail, last):
    counts = Counter(tail)
    return {x: first_count(n, tuple(sorted(v for y, v in counts.items() if y != x)))
            for x, n in counts.items() if x != last}


def tests():
    ntest = 0
    for n in range(1, 9):
        for r in combinations_with_replacement(range(3), n):
            direct = Counter(t[0] for t in set(permutations(r)) if all(x != y for x, y in zip(t, t[1:])))
            for last in range(4):
                assert +Counter(weights(r, last)) == Counter({x:v for x,v in direct.items() if x != last})
                ntest += 1
    return ntest


def distances(rows):
    return [[next((k for k,(a,b) in enumerate(zip(r,s)) if a != b), len(r))
             for s in rows] for r in rows]


def law(rows, lengths, hist, force):
    pooled = sum(hist, Counter())
    groups = defaultdict(list)
    choices = []
    for j,(r,k) in enumerate(zip(rows,lengths)):
        groups[r[:k]].append(j)
        blocked = {s[k] for s,t in zip(rows,lengths) if t > k and s[:k] == r[:k]}
        choices.append([(x, w, int(hist[j][x]==1), -hist[j][x], -pooled[x])
                        for x,w in weights(r[k:],r[k-1]).items() if w and x not in blocked
                        and (j >= force or hist[j][x]==1)])
    assert min(pooled.values()) > 1
    factors = []
    for group in groups.values():
        f = Counter()
        for seq in product(*(choices[j] for j in group)):
            if len(set(t[0] for t in seq)) != len(seq):
                continue
            key = tuple(sum(t[c] for t in seq) for c in (2,3,4))
            f[key] += prod(t[1] for t in seq)
        factors.append(f)
    dist = {(0,0,0):1}
    for f in sorted(factors,key=len,reverse=True):
        d = defaultdict(int)
        for (a,b,c),w in dist.items():
            for (x,y,z),v in f.items():
                d[a+x,b+y,c+z] += w*v
        dist = d
    return dist, list(groups.values())


def moments(dist):
    total = sum(dist.values())
    tables = []
    ordered = [(Fraction(0),0)]
    for i in range(3):
        m = sum(k[i]*w for k,w in dist.items())
        v = total*sum(k[i]**2*w for k,w in dist.items()) - m*m
        tables.append({x:(total*x-m)/total/(v/(total*total))**.5 if v else 0 for x in set(k[i] for k in dist)})
        # Certify that using numeric z for display and lookups preserves
        # all ties and inequalities in the exact signed-square ordering.
        for x,z in tables[-1].items():
            delta = total*x-m
            ordered.append((Fraction(delta*abs(delta),v) if v else Fraction(0),z))
    ordered.sort()
    for (a,x),(b,y) in zip(ordered,ordered[1:]):
        assert (a == b and x == y) or (a < b and x < y)
    return tables


def score(key, tables):
    return max(0, *(t[x] for x,t in zip(key,tables)))


def sampled(rows, lengths, target, tables, observed):
    fixed = [set(range(k)) for k in lengths]
    alphabet = sorted(set(chain.from_iterable(rows)))
    proposals = hits = 0
    joint = [0]*3
    summary = Counter()
    for i in range(9999):
        g = h.rng('tree',i)
        while True:
            proposals += 1
            q = h.shuffled(rows,g,fixed)
            if distances(q) == target:
                break
        assert list(map(max,h.heads(q))) == lengths
        found = h.search(q,alphabet)[0]
        joint = [a+b for a,b in zip(joint,found)]
        a,zero,b,c = h.flanks(q,lengths)
        assert not zero
        summary[a,b,c] += 1
        hits += score((a,b,c),tables) >= observed
    return dict(n=9999,proposals=proposals,hits=hits,tail=(hits+1)/10000,
                partner_totals=joint,means=[sum(k[i]*w for k,w in summary.items())/9999 for i in range(3)])


def main():
    start = time.perf_counter()
    ntest = tests()
    rows,_,_ = h.inputs()
    lengths = list(map(max,h.heads(rows)))
    target = distances(rows)
    hist = list(map(Counter,rows))
    dist,groups = law(rows,lengths,hist,0)
    total = sum(dist.values())
    tables = moments(dist)
    a,zero,b,c = h.flanks(rows,lengths)
    eye = (a,b,c)
    z = score(eye,tables)
    mass = Counter()
    for k,w in dist.items():
        mass[score(k,tables)] += w
    cumulative = {}
    t = 0
    for x in sorted(mass,reverse=True):
        t += mass[x]
        cumulative[x] = t
    control = {}
    for forced in (0,3,9):
        alt = dist if not forced else law(rows,lengths,hist,forced)[0]
        den = sum(alt.values())
        control[forced] = dict(mass=den/total,flag=sum(w for k,w in alt.items()
            if 20*cumulative[score(k,tables)] <= total)/den if den else None)
    stats = dict(tiny=ntest,groups=groups,states=len(dist),legal_suffixes=total,
                 eye=eye,z=z,tail=cumulative[z]/total,tail_numerator=cumulative[z],controls=control,
                 means=[sum(k[i]*w for k,w in dist.items())/total for i in range(3)],
                 marginal=[sum(w for k,w in dist.items() if k[i]>=eye[i])/total for i in range(3)],
                 adjusted=[sum(w for k,w in dist.items() if score(k,tables)>=tables[i][eye[i]])/total for i in range(3)])
    print({k:v for k,v in stats.items() if k not in ('tail_numerator','legal_suffixes')},flush=True)
    stats['sample'] = sampled(rows,lengths,target,tables,z)
    stats['seconds'] = time.perf_counter()-start
    print(stats['sample'],stats['seconds'])
    (h.OUT/'tree.json').write_text(json.dumps(stats,indent=2)+'\n')
    assert abs(stats['sample']['tail']-stats['tail']) < .025


if __name__ == '__main__':
    main()
