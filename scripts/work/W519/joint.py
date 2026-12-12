"""Necessary counts under simultaneous alphabet and shift relaxation."""
from itertools import combinations, product, combinations_with_replacement
from collections import Counter
import json
from time import perf_counter

from trial import OUT, read, MENU, book, SIZES, route
from replay import positions


def hist(rows,period,suffix):
    groups = [[] for _ in range(period)]
    alt = [[] for _ in range(period)]
    for row in rows:
        n = len(row)
        for i,v in zip(route(n,suffix),row):
            groups[i%period].append(v)
        for i,(j,_) in enumerate(positions(n,suffix)):
            alt[i%period].append(row[j])
    assert list(map(Counter,groups))==list(map(Counter,alt))
    return groups


def level_mass(counts,k):
    # A bin of height h contributes to h superlevel sets.
    freq = Counter(counts)
    acc = live = 0
    for level in range(max(freq,default=0),0,-1):
        live += freq[level]
        acc += min(k,live)
    return acc


def bounds(groups,k=30,m=83,audit=True):
    size = sum(map(len,groups))
    n = len(groups)
    freqs = [Counter(g) for g in groups]
    bins = [[f[i] for i in range(m)] for f in freqs]
    sq = sum(x*x for h in bins for x in h)
    losses = 0
    overlaps = 0
    for i,j in combinations(range(n),2):
        u,v = bins[i],bins[j]
        joint = len(groups[i])+len(groups[j])
        min_loss = joint
        peak = 0
        if audit:
            diffs = Counter((b-a)%m for a in groups[i] for b in groups[j])
        for off in range(m):
            h = [x+y for x,y in zip(u,v[off:]+v[:off])]
            fit = sum(sorted(h,reverse=True)[:k])
            corr = sum(a*b for a,b in zip(u,v[off:]+v[:off]))
            if audit:
                second = freqs[i]+Counter((b-off)%m for b in groups[j])
                assert fit==level_mass(second.values(),k) and corr==diffs[off]
            min_loss = min(min_loss,joint-fit)
            peak = max(peak,corr)
        overlaps += peak
        losses += min_loss
    sq += 2*overlaps
    lower = next(d for d in range(size+1) if (size-d)**2*(m-k)+d*d*k<=sq*k*(m-k))
    pair = (losses+n-2)//(n-1)
    return dict(pair=pair,energy=lower,total_pair_loss=losses,energy_ceiling=sq)


def controls():
    tested = 0
    for groups in combinations_with_replacement(list(combinations_with_replacement(range(5),2)),3):
        res = bounds(groups,2,5)
        true = min(sum(min(sum((x-i)%5 not in s for x in g) for i in range(5)) for g in groups)
                   for s in combinations(range(5),2))
        assert max(res['pair'],res['energy'])<=true
        tested += 1
    uniform = bounds([list(range(83))]*30,audit=False)
    assert uniform['pair']==uniform['energy']==30*53
    for lang in ['EN','FI']:
        s = book(lang)
        rows = []
        for n in SIZES:
            p,s = s[:n],s[n:]
            rows.append([(17*x+12+(i%30)**2)%83 for i,x in enumerate(p)])
        for a in MENU:
            packets = [[row[i] for i in route(len(row),a)] for row in rows]
            assert list(map(Counter,hist(packets,30,a)))==list(map(Counter,hist(rows,30,'')))
        z = bounds(hist(rows,30,''))
        assert z['energy']==z['pair']==0
    return tested


def main():
    start = perf_counter()
    out = dict(tiny=controls(),arms={})
    packet = read()[2]
    for a in MENU+['']:
        b = bounds(hist(packet,30,a))
        out['arms'][a or 'wire'] = b
        print(a,b,flush=True)
    out['seconds'] = perf_counter()-start
    print(out['seconds'])
    (OUT/'joint.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
