"""Minimum fixed-alignment erasures. No binding table is retained."""
import json
import time
from collections import Counter,defaultdict
from itertools import combinations
from .replay import source,tokens,physical,windows,pattern
from .screen import OUT,rng


def assignment(s,w,cap):
    # Assign every glyph to one column, padding with zero-benefit columns.
    table = defaultdict(Counter)
    for t,c in zip(s,w):
        table[c][t]+=1
    if cap>=len(w):
        return len(w)-sum(max(v.values()) for v in table.values())
    cols = list(set(s))*cap
    n,m = len(table),max(len(cols),len(table))
    cost = [[0]+[-v[t] for t in cols]+[0]*(m-len(cols)) for v in table.values()]
    # Rectangular Hungarian algorithm, minimum cost = -v[0].
    u,v,owner = [0]*(n+1),[0]*(m+1),[0]*(m+1)
    for i in range(1,n+1):
        owner[0] = i
        j = 0
        dist,via = [10**6]*(m+1),[0]*(m+1)
        used = set()
        while owner[j]:
            used.add(j)
            a = owner[j]
            row = cost[a-1]
            step = 10**6
            for k in range(1,m+1):
                if k in used:
                    continue
                z = row[k]-u[a]-v[k]
                if z<dist[k]:
                    dist[k],via[k] = z,j
                if dist[k]<step:
                    step,b = dist[k],k
            for k in range(m+1):
                if k in used:
                    u[owner[k]]+=step
                    v[k]-=step
                else:
                    dist[k]-=step
            j = b
        while j:
            owner[j] = owner[via[j]]
            j = via[j]
    return len(w)-v[0]


def conflicts(s,w,cap):
    bad = []
    for c in set(w):
        for i,j in combinations([i for i,y in enumerate(w) if y==c],2):
            if s[i]!=s[j]:
                bad.append((1<<i)|(1<<j))
    for t in set(s):
        for ix in combinations([i for i,z in enumerate(s) if z==t],cap+1):
            if len({w[i] for i in ix})>cap:
                bad.append(sum(1<<i for i in ix))
    return bad


def possible(bad,k):
    if k<0:
        return False
    if not bad:
        return True
    # Greedy packing is a certified lower bound, then branch on a conflict.
    used = need = 0
    for b in bad:
        if not b&used:
            used |= b
            need += 1
            if need>k:
                return False
    b = bad[0]
    while b:
        v = b&-b
        if possible([x for x in bad if not x&v],k-1):
            return True
        b ^= v
    return False


def controls():
    for i in range(100):
        r = rng('distance',i)
        s,w = r.choices(range(3),k=8),r.choices(range(5),k=8)
        for cap in (1,3,8):
            def valid(ix):
                pairs = {(s[j],w[j]) for j in ix}
                return (len(pairs)==len({w[j] for j in ix})
                        and all(z<=cap for z in Counter(t for t,c in pairs).values()))
            d = next(8-n for n in range(8,-1,-1) if any(valid(ix) for ix in combinations(range(8),n)))
            assert d==assignment(s,w,cap)
            bad = conflicts(s,w,cap)
            assert possible(bad,d) and not possible(bad,d-1)
    s = tokens(' '.join(source()),'L')[0]
    x = pattern(s)
    assert assignment(s,x,1)==0
    x[8]=82
    assert assignment(s,x,1)==1 and assignment('AAAA',[1,2,3,4],3)==1


def main():
    controls()
    bodies,cuts = physical()
    out = {}
    for d in (1,-1):
        text = ' '.join(source()[::d])
        for k,cap in [('L',1),('R',1),('free',3),('unlimited',35)]:
            s = tokens(text,k)[0] if cap==1 else text.replace(' ','')
            rows = []
            for (name,a,step),w in windows(bodies,35):
                anchor = d==1 and step==1 and (a==1 or a in cuts[name])
                rows.append((assignment(s,w,cap),anchor,w))
            for subset in ([False,True] if d==1 else [False]):
                pool = [(c,w) for c,h,w in rows if h or not subset]
                low = min(c for c,w in pool)
                for c,w in pool:
                    bad = conflicts(s,w,cap)
                    assert not possible(bad,low-1)
                    if c==low:
                        assert possible(bad,low)
                key = str(d)+k+('_anchors' if subset else '')
                out[key] = [len(pool),low,sum(c==low for c,w in pool)]
                print(key,out[key],flush=True)
    (OUT/'distance.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    start = time.perf_counter()
    main()
    print(time.perf_counter()-start)
