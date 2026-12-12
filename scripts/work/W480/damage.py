"""Follow-up 2. Deterministic certificates, including the finest local identity."""
from bisect import bisect_left
from itertools import combinations
from short import tables
from screen import OUT, read, windows, trie, json, perf_counter, Counter


def repeats(x):
    first = {}
    collisions = []
    for i,v in enumerate(x):
        if v in first:
            collisions.append((first[v],i))
        else:
            first[v] = i
    assert collisions==[(next(j for j in range(i) if x[j]==v),i)
                        for i,v in enumerate(x) if v in x[:i]]
    return collisions


def deletions(x):
    pile,dp = [],[]
    for i,v in enumerate(x):
        k = bisect_left(pile,v)
        if k==len(pile):
            pile.append(v)
        else:
            pile[k] = v
        dp.append(1+max((dp[j] for j in range(i) if x[j]<v),default=0))
    assert len(pile)==max(dp)
    return len(x)-len(pile)


def swap(x):
    mismatches = [i for i,(a,b) in enumerate(zip(x,sorted(x))) if a!=b]
    possible = len(mismatches)==2 and len(set(x))==len(x)
    solutions = []
    for i,j in combinations(range(len(x)),2):
        x[i],x[j] = x[j],x[i]
        if all(a<b for a,b in zip(x,x[1:])):
            solutions.append([i,j])
        x[i],x[j] = x[j],x[i]
    assert solutions==([mismatches] if possible else [])
    return solutions


def audit(w,table):
    raw = [v for v,o in w]
    phys = [int(table[2,o,v]) for v,o in w]
    fine = w
    return dict(repeats=list(map(repeats,[raw,phys,fine])),
                costs=[deletions(x) for x in (raw,raw[::-1],phys,phys[::-1])],
                swaps=[swap(x) for x in (raw,raw[::-1],phys,phys[::-1])])


def main():
    start = perf_counter()
    assert swap([1,4,3,2])==[[1,3]]
    assert not swap([1,1,3])
    assert deletions([1,3,2,4])==1
    t = read()
    table = tables()
    result = {}
    for key,rows in windows(t,trie(t)):
        if len(next(iter(rows.values())))<12:
            continue
        result[key] = {n:audit(w,table) for n,w in rows.items()}
        if key.startswith('H'):
            result[key+'-12'] = {n:audit(w[:12],table) for n,w in rows.items()}
    for key,rows in result.items():
        if key.startswith('H'):
            print(key,next(iter(rows.values())))
    forks = [rows for k,rows in result.items() if k.startswith('F')]
    for j in range(3):
        print(j,Counter(len(x['repeats'][j]) for r in forks for x in r.values()),
              Counter(max(len(x['repeats'][j]) for x in r.values()) for r in forks))
        print('pass', [k for k,r in result.items() if k.startswith('F')
                       and all(not x['repeats'][j] for x in r.values())])
    print('costs by chart',[(min(min(x['costs'][j:j+2]) for r in forks for x in r.values()),
                            min(min(max(x['costs'][d] for x in r.values())
                                    for d in (j,j+1)) for r in forks)) for j in (0,2)])
    print('swaps',sum(bool(s) for r in result.values() for x in r.values() for s in x['swaps']))
    (OUT/'damage.json').write_text(json.dumps(result)+'\n')
    print(perf_counter()-start)


if __name__=='__main__':
    main()
