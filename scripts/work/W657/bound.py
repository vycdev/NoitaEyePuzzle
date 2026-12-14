"""Neyman-Pearson envelope for the uniform compulsory-subset mixtures."""
from bisect import bisect_left,bisect_right
from collections import Counter
from fractions import Fraction
from itertools import accumulate
import json
from math import comb,lcm,prod
from time import monotonic
from required import composition,subsets
from screen657 import OUT,Test


def likelihood(sizes,mass,by_type,k,obs):
    count = comb(sum(sizes),k)
    total = sum(mass.values())
    types = {s:sum(h.values()) for s,h in by_type.items() if sum(s)==k}
    # Each type denominator aggregates all subsets of that type.
    coeff = {s:Fraction(total*prod(comb(a,b) for a,b in zip(sizes,s)),count*n)
             for s,n in types.items()}
    den = lcm(*(v.denominator for v in coeff.values()))
    scores = {}
    hist = Counter()
    for seen,n in mass.items():
        v = sum(int(c*den)*prod(comb(a,b) for a,b in zip(seen,s)) for s,c in coeff.items())
        scores[seen] = v
        hist[v] += n
    assert sum(i*n for i,n in hist.items())==total*den
    return hist,den,scores[obs]


def multiply(hists):
    out = Counter({1:1})
    for hist in hists:
        row = Counter()
        for a,x in out.items():
            for b,y in hist.items():
                row[a*b] += x*y
        out = row
    return out


def envelope(a,b,den,observed):
    # Rows are sorted products i*j with i fixed. Find the weighted 95th
    # percentile by a weighted median of active row midpoints.
    keys = sorted(b)
    prefix = list(accumulate((b[v] for v in keys),initial=0))
    alt = list(accumulate((v*b[v] for v in keys),initial=0))
    total = sum(a.values())*sum(b.values())
    assert sum(i*w for i,w in a.items())*alt[-1]==total*den
    active = {i:(0,len(keys)) for i in a if i}
    assert 20*(total-a[0]*prefix[-1])>total
    steps = 0
    while True:
        steps += 1
        mids = sorted((i*keys[(lo+hi)//2],hi-lo) for i,(lo,hi) in active.items())
        weight = sum(w for _,w in mids)
        assert weight
        for pivot,w in mids:
            weight -= 2*w
            if weight<=0:
                break
        ge = gt = 0
        bounds = {}
        for i,n in a.items():
            if i:
                low = bisect_left(keys,(pivot+i-1)//i)
                high = bisect_right(keys,pivot//i)
                ge += n*(prefix[-1]-prefix[low])
                gt += n*(prefix[-1]-prefix[high])
                bounds[i] = low,high
        if 20*gt<=total<=20*ge:
            break
        new = {}
        for i,(lo,hi) in active.items():
            l,r = bounds[i]
            if 20*gt>total:
                lo = max(lo,r)
            else:
                hi = min(hi,l)
            if lo<hi:
                new[i] = lo,hi
        active = new
    q = Fraction(total-20*gt,20*(ge-gt))
    assert 0<=q<=1 and (gt+q*(ge-gt))*20==total
    gain = sum(i*n*(alt[-1]-alt[bounds[i][1]]) for i,n in a.items() if i)
    power = (gain+q*pivot*(ge-gt))/(den*total)

    # Reversed sweep, keep a growing set of strictly larger products.
    left = sorted(a.items())
    n = v = excess = 0
    for j,m in sorted(b.items()):
        while left and left[-1][0]*j>pivot:
            i,f = left.pop()
            n += f
            v += i*f
        excess += m*(j*v-pivot*n)
    assert power==Fraction(total*pivot+20*excess,20*den*total)
    return dict(bound=float(power),cutoff=pivot/den,observed=observed/den,
                randomize=float(q),strict=gt/total,ties=(ge-gt)/total,
                width=[len(a),len(b)],steps=steps,
                certificate=dict(total=total,den=den,pivot=pivot,excess=excess))


def main():
    start = monotonic()
    t = Test()
    models = {1:{},2:{}}
    out = {}
    for p in t.active:
        x = t.body[p]
        runs = t.runs[p]
        widths = [b-a for a,b in runs]
        seams = [(x[a-1],x[b] if b<len(x) else None) for a,b in runs]
        pool = Counter(x[i] for i in t.free[p])
        groups,sizes,mass = composition(pool,widths,seams)
        by_type,counts,mix,base = subsets(sizes,mass)
        common = set.intersection(*(set(x[a:b]) for a,b in runs if b-a>=5))
        obs = tuple(len(common&set(g)) for g in groups)
        for k,m in models.items():
            m[p] = likelihood(sizes,mass,by_type,k,obs)
    for k,m in models.items():
        left = {'E3','W4'}
        a = multiply(v[0] for p,v in m.items() if p in left)
        b = multiply(v[0] for p,v in m.items() if p not in left)
        den = prod(v[1] for v in m.values())
        observed = prod(v[2] for v in m.values())
        out[k] = envelope(a,b,den,observed)
        out[k]['panel_ratio'] = {p:v[2]/v[1] for p,v in m.items()}
        print(k,{i:j for i,j in out[k].items() if i!='certificate'})
    out['seconds'] = monotonic()-start
    (OUT/'bound.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    main()
