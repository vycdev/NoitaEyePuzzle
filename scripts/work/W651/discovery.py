"""First-use certificates, no selection or decoding of repeated letters."""
from physical import reconstruct
from run import gate,write,OUT,utc
import random
import time
from itertools import groupby
from collections import Counter


def direct(row):
    unused = list(range(82))
    tick = 0
    trace = []
    for p,c in zip(row,row[1:]):
        tick = (tick+17)%82
        pool = list(range(83))
        pool.remove(p)
        z = (pool.index(c)-tick)%82
        i = z-(82-len(unused))
        trace.append((z,unused.pop(i) if i>=0 else None))
    return trace


def reverse(row):
    # Undo each earlier deletion in reverse order, restoring its index gap.
    gaps = []
    trace = []
    for t in range(1,len(row)):
        z = (row[t]-int(row[t]>row[t-1])-17*t)%82
        index = z-len(gaps)
        if index<0:
            trace.append((z,None))
        else:
            slot = index
            for g in reversed(gaps):
                slot += slot>=g
            gaps.append(index)
            trace.append((z,slot))
    return trace


def forced(trace,n):
    blocked = []
    available = False
    for i,(_,v) in enumerate(trace,1):
        if v is not None:
            allowed = any((v-a)%82<n for a in range(1,9))
            available |= allowed
            if not allowed:
                blocked.append(i)
        elif not available:
            blocked.append(i)
    return blocked


def controls():
    gen = random.Random(651)
    total = internal = 0
    for a,b in gate.running.PAIRS:
        for xs in [list(range(82))*2,[81]*135,
                   [gen.randrange(82) for _ in range(135)],
                   [gen.randrange(29) for _ in range(115)]]:
            row = gate.running.emit([[0]+xs],(a,b,0))[0]
            seen = set()
            tr = direct(row)
            assert tr==reverse(row)
            for x,(_,v) in zip(xs,tr):
                assert v==(None if x in seen else (x+a)%82)
                seen.add(x)
            for n in (29,30):
                assert all(xs[t-1]>=n for t in forced(tr,n))
            total+=len(xs)
            internal+=row[1:].count(66)
    assert internal
    return dict(cells=total,internal66=internal)


def analyze():
    start = time.process_time()
    checks = controls()
    hits = Counter()
    panels = []
    for row in reconstruct():
        tr = direct(row)
        assert tr==reverse(row)
        slots = [v for _,v in tr if v is not None]
        assert len(slots)==len(set(slots))
        hits.update(slots)
        rec = dict(first=row[:4],trace=tr[:3],distinct=len(slots))
        for n in (29,30):
            blocked = forced(tr,n)
            assert any(i<=3 for i in blocked)
            edges = [0]+blocked+[len(row)]
            longest = max(j-i-1 for i,j in zip(edges,edges[1:]))
            assert longest==max((len(list(g)) for ok,g in groupby(range(1,len(row)),lambda i:i not in blocked) if ok),default=0)
            rec[str(n)] = dict(cells=blocked,count=len(blocked),longest=longest)
        panels.append(rec)
        print(row[:4],tr[:3],len(slots),[(rec[n]['count'],rec[n]['longest']) for n in ('29','30')])
    freqs = sorted((hits[i] for i in range(82)),reverse=True)
    by_body = sum(max(0,p['distinct']-30) for p in panels)
    shared = sum(freqs[30:])
    assert shared>=by_body
    print(checks,sum(freqs),by_body,shared,Counter(freqs))
    write(OUT/'discovery.json',dict(panels=panels,controls=checks,excess=by_body,
        shared=shared,frequencies=freqs,cpu=time.process_time()-start,utc=utc()))


if __name__=='__main__':
    analyze()
