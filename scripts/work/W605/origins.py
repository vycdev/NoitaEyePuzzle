"""Combine incompatible-cell lower bounds for disjoint panels."""
from functools import lru_cache
from itertools import combinations_with_replacement
from trial import A, books, MENU, eyes, save, LENGTHS, replay
import subprocess, time
from collections import Counter


def pairing(cost):
    @lru_cache(None)
    def solve(mask):
        if not mask:
            return 0
        j = mask.bit_length()-1
        return max(cost[i,j]+solve(mask & ~(1<<j) & ~(1<<i))
                   for i in range(j+1) if mask & (1<<i))
    def allpairs(left,total):
        if not left:
            yield total
        else:
            i = left[0]
            for j in left[1:]:
                yield from allpairs([k for k in left[1:] if k!=j],total+cost[i,j])
    # Combining two singleton bounds into a pair never decreases the bound.
    assert all(v>=cost[i,i]+cost[j,j] for (i,j),v in cost.items() if i!=j)
    check = max(v for i in range(9) for v in allpairs([k for k in range(9) if k!=i],cost[i,i]))
    assert solve(511)==check
    return check


def run(packet,n):
    raw = subprocess.check_output(['generated/work_W605/origins'],
           input='\n'.join([str(n)]+[' '.join(map(str,[len(p),*p])) for p in packet]),text=True)
    records = []
    for line in raw.splitlines():
        counts = list(map(int,line.split()))
        assert len(counts)==135
        records.append([pairing(dict(zip(combinations_with_replacement(range(9),2),counts[j::3])))
                        for j in range(3)])
    assert len(records)==n
    return records


def main():
    start = time.perf_counter()
    for lang,texts in books():
        for m in MENU:
            rows = [[(v+17*b)%83 for v in replay.forward(m,[A.index(c) for c in s[:n-1]])]
                    for b,(s,n) in enumerate(zip(texts,LENGTHS))]
            assert run(rows,1)[0][int(m[0][0]=='P')]==0
    results = run(eyes()[2],82)
    counts = [sorted(Counter(y).values(),reverse=True) for y in eyes()[2]]
    zero = [sum(sum(c[w:]) for c in counts) for w in (54,49,55)]
    print('zero',zero)
    save('origins.json',[zero]+results)
    print(results[0],list(map(min,zip(*results))),time.perf_counter()-start)


if __name__=='__main__':
    main()
