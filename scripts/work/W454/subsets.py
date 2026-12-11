"""All smaller disjoint training subsets, balanced evaluation on both sides."""
import csv
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from math import comb
from time import perf_counter
from screen import E, OUT, SPLITS, common, read, fixture
from replay import reconstruct

SIZES=list(product(range(1,5),range(1,4)))


def signature(x,s):
    return tuple(sorted((sum(x[i]==v for i in s),sum(x[i]==v for i in range(9) if i not in s)) for v in set(x)))


def literal(sig):
    e=[j for j,(a,b) in enumerate(sig) for _ in range(a)]
    w=[j for j,(a,b) in enumerate(sig) for _ in range(b)]
    out={}
    for a,b in SIZES:
        counts=[0]*6
        for left in combinations(range(5),a):
            la={e[i] for i in left}
            for right in combinations(range(4),b):
                rb={w[i] for i in right}
                if la&rb:
                    continue
                for j,v in enumerate(e):
                    if j not in left:
                        counts[0 if v in la else 1 if v in rb else 2]+=1
                for j,v in enumerate(w):
                    if j not in right:
                        counts[3 if v in rb else 4 if v in la else 5]+=1
        out[a,b]=counts
    return out


@lru_cache(None)
def counts(sig):
    # For each pupil choose no training donors, some East or some West.
    # No fourth case survives disjointness.
    out={size:[0]*6 for size in SIZES}
    def add(j,a,b,weight,eh,em,wh,wm):
        if a>=5 or b>=4:
            return
        if j==len(sig):
            if a and b:
                totals=out[a,b]
                for i,n in enumerate([eh,em,5-a-eh-em,wh,wm,4-b-wh-wm]):
                    totals[i]+=weight*n
            return
        m,n=sig[j]
        add(j+1,a,b,weight,eh,em,wh,wm)
        for k in range(1,m+1):
            add(j+1,a+k,b,weight*comb(m,k),eh+m-k,em,wh,wm+n)
        for k in range(1,n+1):
            add(j+1,a,b+k,weight*comb(n,k),eh,em+m,wh+n-k,wm)
    add(0,0,0,1,0,0,0,0)
    assert out==literal(sig)
    return out


def panel(cells,s):
    hist=Counter(signature(x,s) for x in cells.values())
    results={}
    for a,b in SIZES:
        raw=[sum(n*counts(sig)[a,b][i] for sig,n in hist.items()) for i in range(6)]
        eh,em,eu,wh,wm,wu=raw
        assert (eh+em+eu)*(4-b)==(wh+wm+wu)*(5-a)
        results[a,b]=raw+[(4-b)*(eh-em)+(5-a)*(wh-wm)]
    return results


def check_direct(cells):
    # No grouping by label counts on the physical split.
    for a,b in SIZES:
        totals=[0]*6
        for left in combinations(E,a):
            for right in combinations((1,3,5,7),b):
                for x in cells.values():
                    la={x[i] for i in left}
                    rb={x[i] for i in right}
                    if la.isdisjoint(rb):
                        for i,v in enumerate(x):
                            if i not in left and i not in right:
                                if i%2:
                                    totals[3 if v in rb else 4 if v in la else 5]+=1
                                else:
                                    totals[0 if v in la else 1 if v in rb else 2]+=1
        yield (a,b),totals


def main():
    start=perf_counter()
    boards=read()
    report={}
    with (OUT/'subsets.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['data','east','train_e','train_w','e_hit','e_error','e_unseen','w_hit','w_error','w_unseen','score'])
        for tag,bs in [('physical',boards),('shared',fixture(boards,False)),('separate',fixture(boards,True))]:
            cells=common(bs)
            outcomes={s:panel(cells,s) for s in SPLITS}
            for s,row in outcomes.items():
                for (a,b),v in row.items():
                    writer.writerow([tag,' '.join(map(str,s)),a,b,*v])
            physical=outcomes[E]
            for k,raw in check_direct(common(reconstruct()) if tag=='physical' else cells):
                assert raw==physical[k][:6]
            ranks={k:sum(row[k][-1]>=physical[k][-1] for row in outcomes.values()) for k in SIZES}
            adj=0
            d={}
            for i,k in enumerate(sorted(SIZES,key=ranks.get)):
                adj=min(126,max(adj,(12-i)*ranks[k]))
                eh,em,eu,wh,wm,wu,score=physical[k]
                d[str(k)]=dict(counts=physical[k],rank=ranks[k],holm_over_126=adj,
                               passed=eh>em and wh>wm and adj<=6)
            report[tag]=d
            print(tag,ranks,sum(v['passed'] for v in d.values()),flush=True)
    report.update(elapsed=perf_counter()-start,signatures=counts.cache_info().currsize)
    print(report['elapsed'])
    (OUT/'subsets.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main()
