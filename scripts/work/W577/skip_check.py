"""Verification and full endpoint counts for projected subsequences."""
import json
from itertools import combinations
from collections import Counter
from time import perf_counter
from scan import WORDS,OUT,PANELS,MODES,code,tokens,rng
from replay import raw,spelling,pairset
from skip import eligible,blocks,forward


def complete(t,x,projections):
    positions = eligible(t)
    endpoints = Counter()
    for seq in projections:
        if len(set(x[i] for i in seq))!=len(set(t[i] for i in positions)):
            continue
        fixed = dict(zip(positions,seq))
        forbidden = set(x[i] for i in seq)
        single = [i for i in range(len(t)) if i not in fixed]
        # Enumerate permitted singleton positions between fixed occurrences.
        limits = {}
        for i in single:
            lo = max([i]+[j+i-k for k,j in fixed.items() if k<i])
            hi = min([i+len(x)-len(t)]+[j+i-k for k,j in fixed.items() if k>i])
            limits[i] = [j for j in range(lo,hi+1) if x[j] not in forbidden]
        def extend(k):
            if k==len(single):
                endpoints[fixed[0],fixed[len(t)-1]] += 1
                return
            i = single[k]
            for j in limits[i]:
                if x[j] in forbidden or (i>0 and fixed[i-1]>=j):
                    continue
                fixed[i] = j
                forbidden.add(x[j])
                extend(k+1)
                forbidden.remove(x[j])
                del fixed[i]
        extend(0)
    return endpoints


def controls():
    gen = rng('subsequence',0)
    for r in range(500):
        n = gen.randrange(4,13)
        k = gen.randrange(1,min(8,n)+1)
        x = bytes(gen.randrange(5) for _ in range(n))
        t = [gen.randrange(4) for _ in range(k)]
        slots = eligible(t)
        checks = set(pairset(t))
        good = set()
        ends = Counter()
        for idx in combinations(range(n),k):
            pairs = set(pairset([x[j] for j in idx]))
            if checks<=pairs:
                good.add(tuple(idx[i] for i in slots))
            if checks==pairs:
                ends[idx[0],idx[-1]] += 1
        assert sorted(good)==sorted(blocks(t,x))==sorted(forward(t,x))
        assert complete(t,x,good)==ends
    for m,s in MODES:
        t = tokens(WORDS,m,s)
        pattern = code(t)
        for rep in range(6):
            pos = sorted(gen.sample(range(48),len(t)))
            x = bytearray(range(24,72))
            for j,v in zip(pos,pattern):
                x[j] = v
            if rep%2:
                x.reverse()
                t = t[::-1]
                pattern = pattern[::-1]
                pos = [47-i for i in pos[::-1]]
            z = tuple(pos[i] for i in eligible(t))
            assert list(blocks(t,x))==list(forward(t,x))==[z]
            assert complete(t,x,[z])[pos[0],pos[-1]]>0
            x[pos[pairset(t)[0][1]]] = 81
            assert not list(blocks(t,x)) and not list(forward(t,x))


def main():
    start = perf_counter()
    controls()
    table = {}
    ranges = {}
    for m,s in MODES:
        t = tokens(WORDS,m,s)
        u = spelling(WORDS,m,s)
        for j,v in enumerate(raw()):
            x = v[1:]
            a = sorted(blocks(t,x))
            b = sorted(forward(u,x))
            assert a==b
            p = eligible(t)
            c = [z for z in a if len(set(x[i] for i in z))==len(set(t[i] for i in p))]
            ends = complete(t,x,c)
            rev = sorted(blocks(t[::-1],x[::-1]))
            re = complete(t[::-1],x[::-1],rev)
            assert ends==Counter({(len(x)-1-r,len(x)-1-l):k for (l,r),k in re.items()})
            ranges[m,s,j] = ends
            table[f'{m}{s}-{PANELS[j]}'] = [
                len(a),len(c),sum(ends.values()),len(ends),
                max((i+1 for i,k in ends),default=None),
                min((k+1 for i,k in ends),default=None),
                min((k-i+1 for i,k in ends),default=None)]
    counts = Counter()
    for (m,a,j),left in ranges.items():
        for (f,b,h),right in ranges.items():
            if m!=f:
                continue
            if j==h:
                value = sum(v*w for (i,k),v in left.items() for (l,r),w in right.items() if k<l)
            else:
                value = sum(left.values())*sum(right.values())
            counts[m,a,b,'same' if j==h else 'next' if h==j+1 else 'other'] += value
    receipt = dict(table=table,counts=[[*k,v] for k,v in counts.items()],seconds=perf_counter()-start)
    print({k:v for k,v in table.items() if v[0]},[(k,v) for k,v in counts.items() if v],receipt['seconds'])
    (OUT/'skip.json').write_text(json.dumps(receipt,indent=1)+'\n')

if __name__=='__main__':
    main()
