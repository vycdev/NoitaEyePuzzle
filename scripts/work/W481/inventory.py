"""Minimum leakage for a specified coverage, and its dual."""
import itertools, json, time
from collections import Counter
import screen as sc
import replay


def frontier(pairs):
    # For each attainable exact tail coverage retain minimum outside mass.
    states = {0:0}
    for hits,cost in pairs:
        nxt = states.copy()
        for k,v in states.items():
            nxt[k+hits] = min(nxt.get(k+hits,10**9),v+cost)
        states = nxt
    return [min(v for k,v in states.items() if k>=t) for t in range(max(states)+1)]


def dual(pairs):
    # Maximum coverage by outside budget, unselectable fractional labels excluded.
    reach = [0]*(1+sum(c for h,c in pairs))
    for h,c in pairs:
        for i in range(len(reach)-1,c-1,-1):
            reach[i] = max(reach[i],reach[i-c]+h)
    return [next(i for i,v in enumerate(reach) if v>=t) for t in range(reach[-1]+1)]


def verify():
    r = sc.rng('tiny')
    for _ in range(256):
        pairs = [(r.randrange(5),r.randrange(6)) for _ in range(8)]
        pts = [(sum(h*z for (h,c),z in zip(pairs,bits)),sum(c*z for (h,c),z in zip(pairs,bits)))
               for bits in itertools.product((0,1),repeat=8)]
        assert frontier(pairs)==dual(pairs)==[min(c for h,c in pts if h>=t)
                                              for t in range(max(pts)[0]+1)]


def counts(X,sets,cut,both):
    tails,allowed,other = Counter(),Counter(),Counter()
    for x,g in zip(X,sets):
        heads,ends,_ = sc.roles(g)
        tails.update(x[j] for j in ends)
        sites = set(ends+heads if both else ends)
        allowed.update(x[j] for j in sites)
        other.update(x[j] for j in range(cut,len(x)) if j not in sites)
    return tails,allowed,other


def check_reverse(X,groups,cut,both):
    out = [Counter() for _ in range(3)]
    for x,g in zip(X,groups):
        for j,v in enumerate(reversed(x[cut:])):
            end = any(len(x)-b==j for a,b in g)
            head = any(len(x)-1-a==j for a,b in g)
            if end:
                out[0][v]+=1
            out[1 if end or (both and head) else 2][v]+=1
    return tuple(out)


def main():
    start = time.perf_counter()
    verify()
    X,sets,chart = sc.load()
    Y,alt,_ = replay.inputs()
    sets.append([a+b for a,b in zip(*sets)])
    alt.append([a+b for a,b in zip(*alt)])
    data = []
    for f,G,H in zip(('row','atlas','union'),sets,alt):
        Z = [x[:] for x in X]
        for x,g in zip(Z,G):
            for j in sc.roles(g)[1]:
                x[j] = 83
        for cut,both in itertools.product((0,24),(False,True)):
            t,a,o = counts(X,G,cut,both)
            assert (t,a,o)==check_reverse(Y,H,cut,both)
            n = sum(t.values())
            reserved,ok,miss = counts(Z,G,cut,both)
            assert reserved[83]==ok[83]==n and not miss[83]
            assert frontier([(reserved[83],miss[83])])==[0]*(n+1)
            exclusive = sorted(a.keys()-o.keys())
            cost = frontier([(t[v],o[v]) for v in t])
            assert cost==dual([(t[v],o[v]) for v in reversed(list(t))])
            print(f,cut,both,n,sum(a.values()),len(a),len(exclusive),
                  sum(t[v] for v in exclusive),cost[(n+1)//2],cost[-1])
            data.append(dict(family=f,start=cut,heads=both,tails=n,eligible=sum(a.values()),
                             exclusive=[chart[v] for v in exclusive],min_outside=cost,
                             counts={chart[v]:[t[v],a[v],o[v]] for v in sorted(a)}))
    sec = time.perf_counter()-start
    print(sec)
    (sc.OUT/'inventory.json').write_text(json.dumps(dict(rows=data,seconds=sec))+'\n')

if __name__=='__main__':
    main()
