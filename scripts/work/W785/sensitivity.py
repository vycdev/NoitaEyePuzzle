"""One- and two-edge sensitivity of the local reprinted pair witness."""
from collections import Counter
from itertools import combinations
from time import perf_counter
from inputs import E,RE,W,save
from surgery import components,linked


def evidence(a,b):
    # E4 [a,90), [91,b) vs E5 with second index shifted by +1.
    # A range over already required links, with one unrestricted gap.
    if b<95:
        return False,False
    x,y=E[6],E[8]
    assert (x[90],y[91])==(x[94],y[95])
    different=not W.iso(x[a:b],y[a+1:b+1])
    f=dict(zip(x[a:90],y[a+1:91]))
    g=dict(zip(x[91:b],y[92:b+1]))
    changed={z for z in f.keys()&g.keys() if f[z]!=g[z]}
    two=any(len({f[t],g[t],f[u],g[u]})==4 for t,u in combinations(changed,2))
    return different,two


def critical():
    # Minimal vertex bipartitions of each local connected component
    # yield all sets of <=2 edges whose deletion separates that pair.
    labels=components(RE)
    cuts={}
    for c in range(61,96):
        if c==90:
            continue
        x=(6,c)
        y=(8,c+1)
        g=labels[x]
        assert y in g
        rest=sorted(g-{x,y})
        cuts[c]=[]
        for n in range(len(rest)+1):
            for choice in combinations(rest,n):
                side=set(choice)|{x}
                cut={e for e in RE if (e[:2] in side)!=(e[2:] in side)}
                if len(cut)<=2:
                    cuts[c].append(cut)
    return cuts


def main():
    start=perf_counter()
    grid={(a,b):evidence(a,b) for a in range(61,91) for b in range(91,97)}
    short=[]
    for j in (0,1):
        m=min(b-a-1 for (a,b),v in grid.items() if v[j])
        short.append([(a,b) for (a,b),v in grid.items() if v[j] and b-a-1==m])
    print("shortest",short)
    cert=critical()
    report={"shortest":short}
    for n in [1,2]:
        counts=Counter()
        lost,weak=[],[]
        for subset in combinations(sorted(RE),n):
            deleted=set(subset)
            lab=components(RE-deleted)
            unavailable={i for i in cert if not linked(lab,(6,i,8,i+1))}
            assert unavailable=={i for i,opts in cert.items() if any(opt<=deleted for opt in opts)}
            a=max([60]+[i for i in unavailable if i<90])+1
            b=min([96]+[i for i in unavailable if i>90])
            diff,two=grid[a,b]
            assert not two or diff
            counts["both" if two else "return_only" if diff else "lost"]+=1
            if n==1 and not diff:
                lost.extend(subset)
            elif n==1 and not two:
                weak.extend(subset)
        report[str(n)]=dict(counts=counts,lost_singletons=lost,weak_singletons=weak)
        print(n,counts,lost,weak)
    report["seconds"]=perf_counter()-start
    print(report["seconds"])
    save("sensitivity.json",report)


if __name__=="__main__":
    main()
