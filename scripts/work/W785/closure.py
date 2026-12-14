"""Follow-up 1. Check both disconnected lists and genuine forced runs."""
from collections import Counter, defaultdict
from itertools import product, combinations
import time
from inputs import (A, E, L, NAMES, P, RE, SOURCES, W, conflicts, constraints, expand,
                    preflight, runs, save)


def disconnected():
    result = []
    groups = defaultdict(list)
    for p,a,q,b in RE:
        groups[p,q,b-a].append(a)
    for (p,q,d), cells in sorted(groups.items()):
        cells.sort()
        pairs = [(E[p][a],E[q][a+d]) for a in cells]
        bad = [(a,b) for a,b in combinations(cells,2) if
               (E[p][a]==E[p][b]) != (E[q][a+d]==E[q][b+d])]
        assert (not bad) == (len(set(pairs)) == len({x for x,y in pairs}) == len({y for x,y in pairs}))
        result.append(dict(p=NAMES[p],q=NAMES[q],offset=d,n=len(cells),bad=bad,
                           holes=sorted(set(range(min(cells),max(cells)+1))-set(cells))))
    return result


def forced(source,ks):
    # preflight() independently equates every connected-component label with W773.
    W.ATLAS = SOURCES[source]
    uf,_ = W.build_uf(ks,"N" if source=="N" else "P")
    comp = defaultdict(list)
    for p,n in enumerate(L):
        for a in range(1,n+1):
            comp[uf.find(W.node(p,a))].append((p,a))
    closed = {(p,a,q,b) for group in comp.values() for (p,a),(q,b) in combinations(group,2)
              if p!=q and a!=b}
    direct = {e for e in constraints(source,ks)[0] if e[1]!=e[3]}
    assert closed >= direct
    return closed,direct


def analyze(closed,direct):
    runlist = list(runs(closed))
    bad = []
    hist = Counter()
    for r in runlist:
        p,a,q,b,n = r
        hist[n]+=1
        e = conflicts(E,r)
        if e:
            bad.append(dict(p=NAMES[p],q=NAMES[q],a=a,b=b,n=n,conflicts=e))
    return dict(pairs=len(closed),extra=len(closed-direct),reinstated=sorted(closed & (expand(P)-RE)),
                run_lengths=dict(hist),bad=bad,extra_edges=sorted(closed-direct))


if __name__=="__main__":
    start = time.perf_counter()
    preflight()
    data = {"disconnected":disconnected()}
    print(data["disconnected"])
    for s in SOURCES:
        partitions = defaultdict(list)
        for k in product(range(1,5),repeat=3):
            ks = k+(1,)
            closed,direct = forced(s,ks)
            partitions[frozenset(closed)].append(ks)
        data[s]=[]
        for group,settings in partitions.items():
            entry = analyze(group,direct)
            entry["settings"]=settings
            data[s].append(entry)
            print(s,len(settings),entry["pairs"],entry["extra"],len(entry["reinstated"]),entry["run_lengths"],
                  [(r["p"],r["q"],r["a"],r["b"],r["n"]) for r in entry["bad"]])
    W.ATLAS = A
    save("closure.json",data)
    print("seconds",time.perf_counter()-start)
