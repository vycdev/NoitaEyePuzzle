"""Panel-specific cut constraints. Operates on independently replayed cut grid."""
import itertools, json, time
from test import OUT, inputs, frame, save
from extend import mtf

def solve(row,bodies,raw):
    p,d,r=[row[k] for k in ('pipeline','drop','reverse')]
    grid=row['grid']
    sets=[{k for k in range(84) if grid[k][i]} for i in range(9)]
    masks=[sum(1<<i for i in range(9) if k in sets[i]) for k in range(84)]
    best={0:0}
    for mask in masks:
        for u,n in list(best.items()):
            best[u|mask]=min(best.get(u|mask,10),n+1)
    target=511
    if target in best:
        # Enumerate mask subsets independently, dropping redundant masks.
        unique=set(masks)
        maximal=[a for a in unique if not any(a!=b and a|b==b for b in unique)]
        for size in range(1,10):
            if any(all(any(m&(1<<i) for m in subset) for i in range(9))
                   for subset in itertools.combinations(maximal,size)): break
        assert size==best[target]
    else: assert not all(sets)
    assert len(set(raw))==9
    order=sorted(range(9),key=raw.__getitem__)
    reach=[]
    for direction in (1,-1):
        possible=set(range(84))
        greedy=0
        counts=[]
        for i in order[::direction]:
            possible={k for k in sets[i] if any(j<=k for j in possible)}
            greedy=min((k for k in sorted(sets[i]) if k>=greedy),default=84)
            assert greedy==min(possible,default=84)
            counts.append(len(possible))
        reach.append(counts)
    literal=[sum(v+s in t for v,t in zip(raw,sets)) for s in (0,1)]
    absent=[]
    for i,(b,v) in enumerate(zip(bodies,raw)):
        col=mtf(frame(b,(d,r,0)),p)
        if v+1 not in col:
            assert grid[v][i]==grid[v+1][i]
            if v in sets[i]: absent.append(i)
    shared=set.intersection(*(set(itertools.chain(*t)) for t in zip(*grid)))
    assert shared=={g for g in range(137) if all(any(g in grid[k][i] for k in range(84)) for i in range(9))}
    return dict(pdr=[p,d,r],minimum=best.get(target),monotone_counts=reach,
                tagged=literal,untagged_panels=absent,shared=sorted(shared))

if __name__=='__main__':
    t=time.perf_counter()
    bodies,raw,_=inputs()
    rows=json.loads((OUT/'cuts.json').read_text())['rows']
    details=[solve(row,bodies,raw) for row in rows]
    for v in details: print(v['pdr'],v['minimum'],[a[-1] for a in v['monotone_counts']],v['tagged'],v['untagged_panels'],v['shared'])
    save('order.json',dict(rows=details,seconds=time.perf_counter()-t))
