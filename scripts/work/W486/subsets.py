"""Minimum number of route classes, with no route reconstruction."""
from collections import Counter
import json
from time import monotonic

from geometry import Routes,propagate
import audit
import trial as t


def minimum(mask_counts,m):
    # Minimum partitions, requiring the first available bit in the next part.
    costs = [0]
    for mask in range(1,1<<m):
        best = m
        subset = mask
        while subset:
            if subset & (mask & -mask) and mask_counts[subset]:
                best = min(best,1+costs[mask^subset])
            subset = (subset-1)&mask
        costs.append(best)
    reached = {0}
    feasible = [s for s,x in enumerate(mask_counts) if x]
    for n in range(1,m+1):
        reached = {a|b for a in reached for b in feasible}
        if (1<<m)-1 in reached:
            assert n == costs[-1]
            return n
    raise AssertionError('no cover')


def main():
    before = monotonic()
    base,_ = audit.read()
    previous = json.loads((t.OUT/'geometry.json').read_text())
    results = []
    for group in previous['groups']:
        j,n,m = (group[k] for k in ['index','length','panels'])
        if m==1:
            continue
        indices = [i for i,p in enumerate(base) if len(p)>j and len(p[j])==n]
        rows = [base[i][j] for i in indices]
        assert len(rows)==m
        dag = Routes()
        roots = [dag.build(row) for row in rows]
        assert [dag.count[r] for r in roots]==group['individual']
        ids = [0]
        counts = [0]
        feasible = Counter()
        for subset in range(1,1<<m):
            high = subset.bit_length()-1
            rest = subset ^ (1<<high)
            idx = dag.combine(roots[high],ids[rest],True) if rest else roots[high]
            ids.append(idx)
            counts.append(dag.count[idx])
            selected = [row for i,row in enumerate(rows) if subset & (1<<i)]
            if rest:
                assert propagate(selected)[0]==counts[-1]
            if counts[-1]:
                feasible[len(selected)]+=1
        assert counts[-1]==group['count']
        east = sum(1<<i for i,k in enumerate(indices) if k%2==0)
        west = (1<<m)-1-east
        record = dict(index=j,panels=m,total=len(counts)-1,feasible=feasible,
                      minimum=minimum(counts,m),east=counts[east],west=counts[west])
        results.append(record)
        print(record,flush=True)
    result = dict(groups=results,seconds=monotonic()-before)
    print(result['seconds'])
    (t.OUT/'subsets.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__ == '__main__':
    main()
