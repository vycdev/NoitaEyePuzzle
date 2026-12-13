"""Sharp minimum bank size for a free start and independent per-tick exchange quota."""
from collections import Counter
import itertools
import json
from time import monotonic

from sun import OUT, load, rng


def threshold(rows,b):
    # For each left endpoint, once d*b >= n the interval cannot win.
    n = len(set(itertools.chain.from_iterable(rows)))
    k = 0
    arg = None
    for i in range(len(rows)):
        seen = set()
        for j in range(i,len(rows)):
            if n-b*(j-i)<=k:
                break
            seen.update(rows[j])
            v = len(seen)-b*(j-i)
            if v>k:
                k,arg = v,(i,j)
    return k,arg


def greedy(rows,b,k):
    # Deadlines for the next appearance of each active label.
    uses = {}
    for t in range(len(rows)-1,-1,-1):
        for c in set(rows[t]):
            uses.setdefault(c,[]).append(t)
    def deadline(c):
        return (uses[c][-1] if uses[c] else len(rows),c)
    active = set(sorted(uses,key=deadline)[:k])
    if len(active)!=k:
        return False
    for t,row in enumerate(rows):
        if not active.issuperset(row):
            return False
        for c in set(row):
            assert uses[c].pop()==t
        prev = active.copy()
        incoming = sorted(uses.keys()-active,key=deadline)[:b]
        outgoing = sorted(active,key=deadline,reverse=True)[:b]
        for x,y in zip(incoming,outgoing):
            if deadline(x)<deadline(y):
                active.remove(y)
                active.add(x)
        assert len(active)==k and len(active-prev)<=b
    return True


def brute(rows,b):
    allcards = set().union(*rows)
    for k in range(len(allcards)+1):
        banks = list(map(set,itertools.combinations(allcards,k)))
        possible = banks
        for q in rows:
            possible = [s for s in banks if s>=set(q) and any(len(s-p)<=b for p in possible)]
        if possible:
            return k


def control():
    cases = 0
    # All four-tick demands on three symbols, including empty requests.
    for tape in itertools.product(range(8),repeat=4):
        rows = [[c for c in range(3) if v>>c&1] for v in tape]
        for b in (0,1,2):
            k,_ = threshold(rows,b)
            assert k==brute(rows,b) and greedy(rows,b,k)
            cases += 1
    r = rng('threshold',0)
    for _ in range(250):
        rows = [r.sample(range(8),r.randrange(6)) for j in range(10)]
        for b in range(1,5):
            k,_ = threshold(rows,b)
            assert k==brute(rows,b) and greedy(rows,b,k)
            cases += 1
    return cases


def main():
    start = monotonic()
    tested = control()
    v = load()
    results = {}
    for count in range(1,10):
        for subset in itertools.combinations(v,count):
            seq = [v[p][1:] for p in subset]
            rows = [[r[t] for r in seq if t<len(r)] for t in range(max(map(len,seq)))]
            key = ' '.join(subset)
            stats = []
            for b in range(1,10):
                k,(i,j) = threshold(rows,b)
                assert len(set(c for r in seq for c in r[i:j+1]))-b*(j-i)==k
                assert greedy(rows,b,k)
                stats.append([k,i,j])
                if b>=4 and (count<9 or k<=30):
                    break
            results[key] = stats
        curr = [s for k,s in results.items() if len(k.split())==count]
        print(count,[(min(z),max(z),sum(x<=30 for x in z)) for b in range(4)
                    for z in [[s[b][0] for s in curr]]])
    assert stats[0][0]==json.loads((OUT/'capacity.json').read_text())['minimum']
    out = dict(seconds=monotonic()-start,tiny=tested,subsets=results)
    (OUT/'threshold.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(stats,tested,out['seconds'])


if __name__=='__main__':
    main()
