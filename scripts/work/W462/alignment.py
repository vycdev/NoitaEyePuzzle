"""Adjacency-only recovery of relative orientation naming."""
from collections import Counter
from itertools import combinations
import json
import random
from time import perf_counter
from extend import A, G, OUT, load, NAMES

def label(i):
    p,v = G[i]
    return ''.join(map(str,p))+'/'+''.join(str(x+1) for x in v)


def scan(panels,i,j):
    counts = []
    for panel in panels:
        seq = [A[(i,j)[side]][x] for side,x in panel]
        counts.append(sum(a==b for a,b in zip(seq,seq[1:])))
    return counts


def intervals(panels):
    sets = [[{a[x] for panel in panels for side,x in panel if side==s}
             for a in A] for s in (0,1)]
    wanted = set(range(85))
    found = []
    for i,u in enumerate(sets[0]):
        for j,d in enumerate(sets[1]):
            if i//6 != j//6 and not (u<=wanted and d<=wanted):
                continue
            union = u|d
            lo,hi = min(union),max(union)
            if (i//6 == j//6 and len(union)==hi-lo+1) or union==wanted:
                found.append(dict(up=label(i),down=label(j),low=lo,high=hi,
                                  overlap=len(u&d),doubles=scan(panels,i,j)))
    assert len(found)==4
    return found


def reshuffle(panels,rng):
    for panel in panels:
        byside = [[x for s,x in panel if s==k] for k in (0,1)]
        while True:
            for a in byside:
                rng.shuffle(a)
            it = list(map(iter,byside))
            trial = [(s,next(it[s])) for s,x in panel]
            if all(a!=b for (_,a),(_,b) in zip(trial,trial[1:])):
                assert Counter(trial)==Counter(panel)
                yield trial
                break


def controls(panels,rng):
    lookup = [[[] for _ in range(125)] for _ in range(125)]
    for i,a in enumerate(A):
        for y,x in enumerate(a):
            lookup[x][y].append(i)
    hist = Counter()
    for k in range(256):
        ps = list(reshuffle(panels,rng))
        totals = [0]*720
        for p in ps:
            for (s,x),(t,y) in zip(p,p[1:]):
                if s!=t:
                    for i in (lookup[x][y] if s==0 else lookup[y][x]):
                        totals[i] += 1
        assert totals[0]==0
        if not k:
            assert totals == [sum(scan(ps,0,j)) for j in range(720)]
        hist[(totals.count(0),min(totals[1:]))] += 1
    return [dict(clean=k,min_wrong=m,count=n) for (k,m),n in sorted(hist.items())]


def main(data,b,rng):
    panels = [data[name][b:] for name in NAMES]
    scans = [scan(panels,0,j) for j in range(720)]
    totals = list(map(sum,scans))
    assert totals[0]==0 and min(totals[1:])>0
    nearest = min(totals[1:])
    masks = [sum((v==0)<<i for i,v in enumerate(c)) for c in scans]
    rows = []
    for n in range(1,10):
        for subset in combinations(range(9),n):
            bits = sum(1<<i for i in subset)
            rows.append((" ".join(NAMES[i] for i in subset),n,
                         sum(bits&m==bits for m in masks)))
    k = min(n for _,n,r in rows if r==1)
    return dict(intervals=intervals(panels),nearest=nearest,
                rivals={label(i):scans[i] for i,t in enumerate(totals) if t==nearest},
                doubles=Counter(totals),
                subsets={n:Counter(r for _,s,r in rows if s==n) for n in range(1,10)},
                smallest=[a for a,n,r in rows if n==k and r==1],
                leave_out={name:sum((m|(1<<i))==511 for m in masks)
                           for i,name in enumerate(NAMES)},
                null=controls(panels,rng))


if __name__=="__main__":
    start = perf_counter()
    rng = random.Random(46202)
    data = load()
    result = {}
    for b,f in enumerate(("raw","body")):
        r = result[f] = main(data,b,rng)
        print(f,r["intervals"],r["nearest"],r["rivals"],r["leave_out"])
        print(len(r["smallest"]),r["smallest"][:3],r["null"])
    (OUT/"alignment.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print("seconds",perf_counter()-start)
