"""Fresh synthetic-only status versus harmony ablation."""
from statistics import median
from time import perf_counter
import json
import numpy as np
from screen import ABC, FEATURE, OUT, R, Screen, perms, plant
from replay import edges, draw, code


def audit(wires, graph, tables, binary=False):
    f = np.bincount(sum([w[1:] for w in wires],[]))
    c = code(ABC)[tables[:,R%29]]
    if binary:
        c = c==4
    def misses(k):
        a,b = np.array(graph[k]).T
        w = f[a]*f[b]
        return ((c[:,a]!=c[:,b])*w).sum(axis=1),w.sum()
    u,near = misses(0)
    v,far = misses(2)
    return v*near-u*far


def main():
    start = perf_counter()
    graph = edges({i: str(i//25)+str(i//5%5)+str(i%5) for i in range(83)})
    cases = []
    for case in range(24,48):
        w = plant(66,case)
        assert draw(case)==w
        sc = Screen(list(range(83)),w)
        whole = perms(256,"tables",case,29)
        restricted = np.tile(whole[0],(256,1))
        vv = np.flatnonzero(FEATURE[whole[0]]!=3)
        restricted[1:,vv] = whole[0,vv][perms(255,"harmony",case,8)]
        assert np.all((FEATURE[restricted]==3)==(FEATURE[whole[0]]==3))
        assert np.all(np.sort(restricted,axis=1)==np.arange(29))
        result = {}
        for arm,p in [("first",whole[:1]),("baseline",whole),("status",whole),("harmony-pos",restricted)]:
            colors = FEATURE[p[:,R%29]]
            d = sc.scores(colors==3 if arm=="status" else colors)
            assert np.array_equal(d,audit(w,graph,p,arm=="status"))
            i = int(np.argmax(d))
            result[arm] = dict(index=i,**sc.test(p[i],arm,case,199))
        cases.append(result)
    summary = {k:dict(calls=sum(c[k]["call"] for c in cases),
                      overlap=sum(c[k]["call"] and c["baseline"]["call"] for c in cases),
                      median_lift=median(c[k]["D"]-c["first"]["D"] for c in cases),
                      median_D=median(c[k]["D"] for c in cases))
               for k in cases[0]}
    result = dict(summary=summary,cases=cases,seconds=perf_counter()-start)
    print(summary,result["seconds"])
    (OUT/"power.json").write_text(json.dumps(result,indent=1,ensure_ascii=False)+"\n")


if __name__=="__main__":
    main()
