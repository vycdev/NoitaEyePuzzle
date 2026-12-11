"""Measure selection of legal forced changes after numeric name randomization."""
from collections import Counter
from random import Random
from time import perf_counter

import screen as sc
import reach


def main():
    start = perf_counter()
    v,layouts = sc.inputs()
    tr,te = sc.split(sc.rows(v,layouts['repaired']),True)
    cases = []
    rng = Random(471000)
    pools = [[list(range(83))]]*9
    for triple,entries in reach.enumeration(tr,te):
        if not entries or max(n for n,st in entries)<2:
            continue
        state = min(st for n,st in entries if n==2)
        forced = [(p,x,role) for p,role,x in state]
        c = Counter()
        expected = 0.
        for j in range(256):
            maps = None
            while maps is None:
                maps = reach.complete(v,pools,forced,rng)
            perm = list(range(83))
            rng.shuffle(perm)
            values = {(i,k):perm[x if k<24 else maps[i][x]] for (i,k),x in v.items()}
            rr = sc.rows(values,layouts['repaired'])
            train,test = sc.split(rr,True)
            goal = tuple(perm[:2])
            counts = Counter((r.x,r.y) for r in train if r.x!=r.y)
            assert counts[goal]==2
            assert sc.witness([r for r in test if (r.x,r.y)==goal])
            top = [p for p,n in counts.items() if n==max(counts.values())]
            if goal in top:
                expected += 1/(len({p[0] for p in top})*sum(p[0]==goal[0] for p in top))
            forecast = sc.forecast(rr,True,sc.bins(values),480000+len(cases)*1000+3*j)
            assert tuple(forecast['train']['top'][0][:2])==min(top)
            c.update(dict(maximal=goal in top,selected=goal==min(top),
                          passed=forecast['detected'] and goal==min(top),any_pass=forecast['detected']))
        d = dict(triple=[(r.w,r.k) for r in triple],forced=forced,n=256,expected=expected,counts=dict(c))
        cases.append(d)
        print(d,flush=True)
    assert len(cases)==6
    print(sum(d['expected'] for d in cases))
    sc.save('ties.json',dict(cases=cases),start)


if __name__=='__main__':
    main()
