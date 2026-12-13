"""Recheck positions by growing maps. Power by equality-mask filtering."""
from screen import inputs, plants, menu, shuffle, null, OUT, pairs_ok, scan
import time, json
from functools import lru_cache


def prefixes(xs,a,b,h):
    n = 0
    best = (-1,)
    for p,x in enumerate(xs):
        for i in range(1,len(x)-len(a)+1):
            if h:
                options = [(p,i+len(a)-h)] if i+len(a)-h+len(b)<=len(x) else []
            else:
                options = [(q,j) for q,y in enumerate(xs) if q!=p for j in range(1,len(y)-len(b)+1)]
            n += len(options)
            for q,j in options:
                f,r = {},{}
                for k,(c,v) in enumerate(zip(a+b[h:],x[i:i+len(a)]+xs[q][j+h:j+len(b)])):
                    if f.setdefault(c,v)!=v or r.setdefault(v,c)!=c:
                        break
                else:
                    raise AssertionError('unreported full')
                if k>best[0]:
                    best = (k,(p,i,q,j))
    return n,best


def masks(xs):
    # Every start is a bit at stride 160 per panel.
    masks = [0]*25
    for p,x in enumerate(xs):
        prev = {}
        for j,c in enumerate(x):
            for i in prev.setdefault(c,[]):
                if j-i<25:
                    masks[j-i] |= 1<<(160*p+i)
            prev[c].append(j)
    return masks


@lru_cache(None)
def needles(t):
    return [(i,j-i) for j in range(len(t)) for i in range(j) if t[i]==t[j]]


def candidates(xs,m,t):
    v = -1
    for i,d in needles(t):
        v &= m[d]>>i
        if not v:
            return
    assert v>=0
    while v:
        z = v&-v
        v -= z
        p,j = divmod(z.bit_length()-1,160)
        if j and j+len(t)<=len(xs[p]) and pairs_ok(t,xs[p][j:j+len(t)]):
            yield p,j


def score(xs,m,arms):
    hits = []
    for key,a,b,h in arms:
        left = list(candidates(xs,m,a))
        if not left:
            continue
        right = list(candidates(xs,m,b))
        for p,i in left:
            for q,j in right:
                if ((p,i+len(a)-h)==(q,j) if h else p!=q):
                    if pairs_ok(a+b[h:],xs[p][i:i+len(a)]+xs[q][j+h:j+len(b)]):
                        hits.append([key,p,i,q,j])
    return hits


def main():
    start = time.monotonic()
    xs = inputs()
    report = json.loads((OUT/'screen.json').read_text())
    for key,a,b,h in menu():
        r = report['eye'][key]
        n,(k,at) = prefixes(xs,a,b,h)
        assert n==r['eligible'] and [k,list(at)]==r['miss'][:2]
    packets = []
    plants(xs,packets)
    arms = list(menu())
    texts = [list(menu(*shuffle(i))) for i in range(1,1000)]
    rows = []
    for y,(key,at,_) in zip(packets,report['plants']):
        m = masks(y)
        hits = score(y,m,arms)
        assert [key,*at] in hits
        assert sum(scan(y,a,b,h)[-1] for _,a,b,h in arms)==len(hits)
        pts = [len(score(y,m,t)) for t in texts]
        ns = []
        for i in range(1,1000):
            z = null(y,i)
            ns.append(len(score(z,masks(z),arms)))
        rows.append(dict(hits=hits,text=sum(s>=len(hits) for s in pts),N=sum(s>=len(hits) for s in ns),
                         textMax=max(pts),NMax=max(ns)))
    result = dict(elapsed=time.monotonic()-start,rows=rows)
    (OUT/'power.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__ == '__main__':
    main()
