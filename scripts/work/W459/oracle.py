"""Conditional held-out vowel test with supplied classes."""
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from fractions import Fraction
import json
import random
from time import perf_counter
from plants import OUT, L, generate
from screen import FREE, MID, START


def panel(row, free, centers, selected, vowel):
    # A vertex is a flank cell. Each scored center is an edge of length two.
    # Process even and odd vertices separately: components are paths.
    fixed = {i for i in free if row[i] in selected}
    n = len(free)-len(fixed)
    k = sum(row[i] in vowel for i in free if i not in fixed)
    vertices = {i+d for i in centers for d in (-1,1)}
    state = {(0,0,0):1}
    unknown = len(vertices-fixed)
    previous = None
    for i in sorted(vertices,key=lambda p:(p%2,p)):
        options = [int(row[i] in vowel)] if i in fixed else [0,1]
        join = previous==i-2 and i-1 in centers
        nxt = defaultdict(int)
        for (used,hits,last),ways in state.items():
            for bit in options:
                new = used+(bit if i not in fixed else 0)
                if new<=k:
                    nxt[new,hits+int(join and last and bit),bit] += ways
        previous = i
        state = nxt
    dist = Counter()
    for (used,hits,_),ways in state.items():
        dist[hits] += ways*comb(n-unknown,k-used)
    assert sum(dist.values())==comb(n,k)
    return +dist


def check():
    rng = random.Random(45999)
    for n in range(3,14):
        for _ in range(60):
            a = list(range(n))
            free = [i for i in a if rng.random()<.93]
            sel = {i for i in free if rng.random()<.45}
            v = {i for i in a if rng.randrange(2)}
            centers = {i for i in sel if i-1 in free and i+1 in free}
            exact = panel(a,free,centers,sel,v)
            others = set(free)-sel
            def hits(bits):
                return sum(i-1 in bits and i+1 in bits for i in centers)
            ref = Counter(hits(set(x)|(sel&v)) for x in combinations(others,len(others&v)))
            assert ref==exact
    # Longer path, overlapping and fixed neighbors.
    a = list(range(40))
    sel = {1,3,5,7,9,10,11,15,27,29}
    v = set(a[::2])|{9,11}
    d = panel(a,a,sel,sel,v)
    rest = sorted(set(a)-sel)
    draws = Counter()
    for _ in range(30000):
        x = set(rng.sample(rest,len(v-sel)))|(v&sel)
        draws[sum(i-1 in x and i+1 in x for i in sel)] += 1
    err = max(abs(draws[i]/30000-d[i]/sum(d.values())) for i in d.keys()|draws.keys())
    assert err<.015
    return err


def test(rows, res, vowel, geo, known):
    free,mid,starts = geo
    def both(j,i):
        return rows[j][i-1] in vowel and rows[j][i+1] in vowel
    if known:
        sel = set(res)
    else:
        whole = Counter(sum(rows,[]))
        cnt,good = Counter(),Counter()
        for j in range(6):
            for i in mid[j]:
                c = rows[j][i]
                cnt[c] += 1
                good[c] += both(j,i)
        pool = [c for c in cnt if cnt[c]>=4 and whole[c]<=12]
        sel = set(sorted(pool,key=lambda c:(-Fraction(good[c],cnt[c]),-cnt[c],c))[:5])
    dist = Counter({0:1})
    hits = exposure = bad = true = sites = 0
    for j in range(6,9):
        a = rows[j]
        bad += sum(a[i] in sel for i in starts[j])
        centers = {i for i in mid[j] if a[i] in sel}
        exposure += bool(centers)
        sites += len(centers)
        hits += sum(both(j,i) for i in centers)
        true += sum(both(j,i) and a[i] in res for i in centers)
        if centers:
            d = panel(a,free[j],centers,sel,vowel)
            merged = Counter()
            for u,nu in dist.items():
                for v,nv in d.items():
                    merged[u+v] += nu*nv
            dist = merged
    num = sum(n for x,n in dist.items() if x>=hits)
    den = sum(dist.values())
    assert num>0
    sig = num*20<=den
    call = sig and exposure>=2 and bad==0
    return dict(selected=len(sel),correct=len(sel&set(res)), exposure=int(exposure>=2),
                starts=bad,sites=sites,hits=hits, true_hits=true, any_pos=int(sig),
                two=int(sig and exposure>=2),call=int(call),attributed=int(call and true>0))


if __name__ == '__main__':
    begin = perf_counter()
    report = dict(sim_error=check())
    meta,data = generate(45903,96)
    report['complete'] = len(data)
    report['caps'] = {lang:[j for j,t in enumerate(s['trials']) if 'keys' not in t]
                      for lang,s in meta.items()}
    full = ([range(n) for n in L],[range(1,n-1) for n in L],[range(25,n,26) for n in L])
    for mask,geo in [('mask',(FREE,MID,START)),('full',full)]:
        for known in [True,False]:
            label = mask+('_supplied' if known else '_selected')
            summary = defaultdict(Counter)
            for name,panels in data.items():
                lang = name[:2]
                rec = meta[lang]['trials'][int(name[2:])]
                vowels = 'aeiou'+('yäö' if lang=='FI' else '')
                for arm,rows,key in zip('DOA',panels,rec['keys']):
                    vowel = {x for c,p in key.items() if c in vowels for x in p}
                    result = test(rows,rec['reserved'],vowel,geo,known)
                    summary[lang+arm].update(result)
            report[label] = summary
            print(label,[(k,c['call'],c['two'],c['any_pos'],c['attributed']) for k,c in summary.items()])
    (OUT/'oracle.json').write_text(json.dumps(report))
    print(report['caps'],perf_counter()-begin)
