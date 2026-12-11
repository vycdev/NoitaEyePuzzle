"""Finite-menu adjustment with identical size search for every assignment."""
from collections import defaultdict
import csv
import json
from time import perf_counter
from screen import E, OUT, SPLITS
from subsets import SIZES


def analyze(rows):
    by=defaultdict(dict)
    for r in rows:
        k=int(r['train_e']),int(r['train_w'])
        s=tuple(map(int,r['east'].split()))
        e=int(r['e_hit'])-int(r['e_error'])
        w=int(r['w_hit'])-int(r['w_error'])
        by[k][s]=((4-k[1])*e+(5-k[0])*w,min(e,w)>0)
        assert by[k][s][0]==int(r['score'])
    ranks={s:{k:sum(v[0]>=by[k][s][0] for v in by[k].values()) for k in SIZES} for s in SPLITS}
    best={s:min(row.values()) for s,row in ranks.items()}
    tails={s:sum(v<=best[s] for v in best.values()) for s in SPLITS}
    def passed(s):
        return tails[s]<=6 and any(by[k][s][1] and ranks[s][k]==best[s] for k in SIZES)
    # A threshold of m includes a score group only when its final position
    # in the decreasing sort is at most m.
    union=set()
    for k in SIZES:
        order=sorted(SPLITS,key=lambda s:by[k][s][0],reverse=True)
        for j,s in enumerate(order,1):
            if j>best[E]:
                break
            if j==126 or by[k][s][0]>by[k][order[j]][0]:
                union.update(order[:j])
    assert union=={s for s in SPLITS if best[s]<=best[E]}
    return dict(best=best[E],sizes=[k for k in SIZES if ranks[E][k]==best[E]],tail=tails[E],
                passed=passed(E),flags_over_126=sum(map(passed,SPLITS)))


if __name__=='__main__':
    start=perf_counter()
    with (OUT/'subsets.csv').open() as f:
        rows=list(csv.DictReader(f))
    out={tag:analyze([r for r in rows if r['data']==tag]) for tag in ('physical','shared','separate')}
    out['elapsed']=perf_counter()-start
    print(out)
    (OUT/'minrank.json').write_text(json.dumps(out,indent=2)+'\n')
