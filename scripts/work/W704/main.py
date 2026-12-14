"""Primary trial. Retain only aggregate decisions, counts and rejection checks."""
import hashlib
from collections import Counter
from math import comb
from time import perf_counter

from core import (decks,packet,to_slots,frame,intervals,sets,Projection,POLICIES,
                  boundaries,reverse_check,cover,certificate,TARGETS,save)


def summarize(groups,stats,ngroups):
    reject = sorted((k,v) for k,v in stats.items() if k>=0)
    assert sum(stats.values())==ngroups and stats[-1]==len(groups)
    return dict(eligible=dict(sorted(Counter(map(len,groups)).items())),
                eligible_total=len(groups),checked=ngroups,
                first_rejection=reject[0] if reject else None,
                last_rejection=reject[-1] if reject else None,
                rejection_histogram_sha256=hashlib.sha256(
                    ''.join('%d %d\n'%t for t in reject).encode()).hexdigest())


def trial(proj,interval):
    groups = [[] for _ in POLICIES]
    counts = [Counter() for _ in POLICIES]
    n = 83
    for g in intervals(n) if interval else sets(n):
        for off in (False,True):
            a = proj.check(g,off,False)
            # Pairs alone can have a singleton call *and* a later
            # random selection. Larger pools always have >=2 survivors.
            b = proj.check(g,off,True) if len(g)==2 else a
            for i,j in enumerate((a,b),2*off):
                counts[i][j] += 1
                if j<0:
                    groups[i].append(g)
    total = n*(n+1)//2 if interval else sum(comb(n,k) for k in range(1,5))
    result = []
    for valid,hist in zip(groups,counts):
        row = summarize(valid,hist,total)
        if interval:
            dp = boundaries(n,valid)
            reverse = reverse_check(n,valid)
            assert all(reverse(n,k)==bool(dp>>k&1) for k in range(1,n+1))
            row.update(yes=[bool(dp>>k&1) for k in TARGETS])
        else:
            runs = [cover(n,valid,k) for k in TARGETS]
            row.update(yes=[r[0] for r in runs],nodes=[r[1] for r in runs],
                       **certificate(n,valid))
        result.append(row)
    return result


if __name__=='__main__':
    start = perf_counter()
    rows = packet()
    results = []
    for stop,(b,state) in decks().items():
        for c in (1,3):
            pr = Projection(83,to_slots(frame(rows,c),b),state)
            first = trial(pr,True)
            second = trial(pr,False)
            for i,(off,skip) in enumerate(POLICIES):
                results.append(dict(stop=stop,start=c,offset=off,skip=skip,
                                    interval=first[i],subsets=second[i]))
            print(stop,c,[r['eligible'] for r in first],[r['eligible'] for r in second],
                  perf_counter()-start,flush=True)
    save('primary.json',dict(targets=TARGETS,rows=results,seconds=perf_counter()-start))
