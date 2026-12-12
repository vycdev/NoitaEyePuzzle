"""Prefix capacity for a fixed rank ceiling under any initial deck."""
from itertools import permutations, product
from collections import defaultdict
from trial import MENU, OUT, inputs, json, time

ARMS = [(''.join(w),b,m) for w in permutations('WASD') for b in (False,True)
        for m in (True,False)]+[MENU[-1]]

def step(d,a,t):
    w,b,_ = a
    for op in (w if b else w[t%4]):
        if op=='W': d = d[1:]+d[:1]
        elif op=='S': d = d[-1:]+d[:-1]
        elif op=='A': d = [d[1],d[0]]+d[2:]
        else: d = d[::-1]
    return d

def frames(n,a,T):
    d = list(range(n))
    path = []
    for t in range(T):
        d = step(d,a,t)
        path.append(d[:])
    return path

def traced(n,a,T):
    w,b,_ = a
    # Push individual tokens on their own clocks.
    rows = [[None]*n for _ in range(T)]
    for j in range(n):
        p = j
        for t in range(T):
            for op in (w if b else w[t%len(w)]):
                if op=='W': p = (p+n-1)%n
                elif op=='S': p = (p+1)%n
                elif op=='D': p = n-1-p
                elif p<=1: p ^= 1
            rows[t][p] = j
    return rows

def caps(path,k):
    seen = set()
    for row in path:
        seen.update(row[:k])
        yield len(seen)

def greedy(n,a,T,k):
    d = list(range(n))
    seen = set()
    for t in range(T):
        d = step(d,a,t)
        i = next((i for i in range(k) if d[i] not in seen),0)
        seen.add(d[i])
        if a[2]: d.insert(0,d.pop(i))
        yield len(seen)

def exhaustive(a,k):
    hi = [0]*5
    for p in product(range(k),repeat=5):
        d = list(range(4))
        seen = set()
        for t,i in enumerate(p):
            d = step(d,a,t)
            seen.add(d[i])
            if a[2]: d.insert(0,d.pop(i))
            hi[t] = max(hi[t],len(seen))
    return hi

def demands(rows):
    seen = set()
    out = []
    for t in range(max(map(len,rows))):
        seen.update(r[t] for r in rows if t<len(r))
        out.append(len(seen))
    return out

def solve(a,needs):
    T = len(needs[-1])
    path = frames(83,a,T)
    assert path==traced(83,a,T)
    bounds = [None]*len(needs)
    checks = {}
    for k in range(1,84):
        c = list(caps(path,k))
        g = list(greedy(83,a,T,k))
        assert all(x<=min(t+1,y) for t,(x,y) in enumerate(zip(g,c)))
        for j,req in enumerate(needs):
            if bounds[j] is None and all(x<=y for x,y in zip(req,c)): bounds[j] = k
        if k in (30,45):
            bad = [i for i,(x,y) in enumerate(zip(needs[-1],c)) if x>y]
            checks[k] = [c[-1],([bad[0]+1,needs[-1][bad[0]],c[bad[0]]] if bad else None)]
    return dict(arm=a,k=bounds,checks=checks)

def run():
    start = time.perf_counter()
    loose = suboptimal = 0
    aliases = defaultdict(list)
    for i,a in enumerate(ARMS):
        sig = (a[2],tuple(tuple(step(list(range(83)),a,t)) for t in range(4)))
        aliases[sig].append(i)
        for k in range(1,5):
            c = list(caps(frames(4,a,5),k))
            g = list(greedy(4,a,5,k))
            for t,(x,y,z) in enumerate(zip(g,exhaustive(a,k),c)):
                assert x<=y<=min(t+1,z)
                loose += y<min(t+1,z)
                suboptimal += x<y
    _,_,payload = inputs()
    needs = [demands([r]) for r in payload]+[demands(payload)]
    rows = [solve(a,needs) for a in ARMS]
    print(loose,suboptimal)
    out = dict(loose=loose,suboptimal=suboptimal,groups=list(aliases.values()),rows=rows,distinct=[v[-1] for v in needs],
               seconds=time.perf_counter()-start)
    (OUT/'capacity.json').write_text(json.dumps(out)+'\n')
    print(len(aliases),out['distinct'],out['seconds'])
    for a in MENU: print(rows[ARMS.index(a)])
    from collections import Counter
    print(Counter(r['k'][-1] for r in rows),Counter(max(r['k'][:-1]) for r in rows))

if __name__=='__main__': run()
