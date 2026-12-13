"""Last-copy law. Coefficients in ascending inversion count."""
from fifo import *
from functools import lru_cache
from itertools import permutations
from math import prod, sqrt

def framing(m,l,h):
    v = visits(m[l:h])
    slots = sorted(q[-1] for q in v.values())
    releases = tuple(bisect_left(slots,q[-2]+2) for q in v.values())
    banned = -1
    if slots and slots[-1]==h-l-1 and h<len(m) and m[h] in v:
        banned = list(v).index(m[h])
    return releases,banned

def law(rel,ban):
    # State lists minimum wait in remaining arrival order plus a ban bit.
    # Choosing index j adds j inversions with later retirements.
    @lru_cache(None)
    def rec(state):
        if rec.cache_info().misses>300000:
            raise OverflowError
        n = len(state)
        if not n:
            return [1]
        a = [0]*(1+n*(n-1)//2)
        down = tuple(max(s%2,s-2) for s in state)
        for j,s in enumerate(state):
            if s>=2 or (n==1 and s==1):
                continue
            b = rec(down[:j]+down[j+1:])
            for k,t in enumerate(b):
                a[k+j] += t
        return a
    poly = rec(tuple(2*r+int(i==ban) for i,r in enumerate(rel)))
    states = rec.cache_info().misses
    rec.cache_clear()
    return poly,states

def volume(rel,ban):
    # Ascending slots, nested sets. Subtract assignments with banned sign last.
    def size(r):
        return prod(max(0,sum(i<=j for i in r)-j) for j in range(len(r)))
    return size(rel)-(size(rel[:ban]+rel[ban+1:]) if ban>=0 else 0)

def convolve(a,b):
    c = [0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                c[i+j] += x*y
    return c

def describe(poly,n):
    total = sum(poly)
    mean = sum(i*t for i,t in enumerate(poly))/total
    return dict(support=total,obs=n,min=next(i for i,t in enumerate(poly) if t),
                max=max(i for i,t in enumerate(poly) if t),mean=mean,
                sd=sqrt(sum(t*(i-mean)**2 for i,t in enumerate(poly))/total),
                tail=sum(poly[:n+1])/total)

def brute(m,l,h):
    v = visits(m[l:h])
    slots = sorted(l+q[-1] for q in v.values())
    a = [0]*(1+len(v)*(len(v)-1)//2)
    for order in permutations(v):
        y = m.copy()
        for i,k in zip(slots,order):
            y[i] = k
        if clean(y) and all(y[l+q[-2]+1:h].count(k)==1 for k,q in v.items()):
            # If a replacement moved before the old penultimate this count is zero.
            a[enumerate_ends(y[l:h])[4]] += 1
    return a

def draw(m,l,h,r):
    v = visits(m[l:h])
    slots = sorted(l+q[-1] for q in v.values())
    while True:
        y = m.copy()
        left = list(v)
        for t in slots:
            a = r.choice([k for k in left if l+v[k][-2]<t-1])
            y[t] = a
            left.remove(a)
        if clean(y):
            return count(y[l:h])[4]

def main():
    start = time.perf_counter()
    x,f,spans = setup()
    polys,obs,rows = [],[],[]
    for p,l,h in spans:
        rel,ban = framing(x[p],l,h)
        poly,states = law(rel,ban)
        assert sum(poly)==volume(rel,ban)
        if len(rel)<=8:
            assert poly==brute(x[p],l,h)
        n = count(x[p][l:h])[4]
        polys.append(poly)
        obs.append(n)
        rows.append(dict(panel=NAMES[p],start=l,end=h,states=states,
                         releases=rel,ban=ban,**describe(poly,n)))
    out = dict(spans=rows)
    for omit in [-1]+list(range(9)):
        a = [1]
        n = 0
        for (p,l,h),b,t in zip(spans,polys,obs):
            if p!=omit:
                a = convolve(a,b)
                n += t
        if omit<0:
            out['coefficients'] = a
        out['all' if omit<0 else 'omit_'+NAMES[omit]] = describe(a,n)
    print(out['all'],flush=True)
    primary = json.loads((OUT/'primary.json').read_text())
    gaps = []
    for case,rec in enumerate(primary['positive']):
        y = sample(x,f,'positive',case)
        best = 0
        for p,l,h in spans:
            rel,ban = framing(y[p],l,h)
            poly,_ = law(rel,ban)
            assert sum(poly)==volume(rel,ban)
            best += next(i for i,t in enumerate(poly) if t)
        gaps.append(rec['observed'][4]-best)
    assert min(gaps)>=0
    out['plant_gaps'] = gaps
    mc = []
    for case in range(9999):
        r = rng('last',case)
        mc.append(sum(draw(x[p],l,h,r) for p,l,h in spans if len(visits(x[p][l:h]))>1))
    out.update(mc=summary(mc),le=sum(i<=sum(obs) for i in mc),seconds=time.perf_counter()-start)
    (OUT/'conditional.json').write_text(json.dumps(out,indent=2)+'\n')
    print(gaps,out['mc'],out['le'],out['seconds'])

if __name__=='__main__':
    main()
