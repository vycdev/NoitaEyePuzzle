"""Common subsequences counted by label sequence, not by embedding."""
import json, time
from itertools import permutations, combinations
from functools import lru_cache
from collections import Counter
from screen import OUT, rng, plant, load

def common(rows,n):
    # A greedy prefix leaves at least as much room as any other copy.
    @lru_cache(maxsize=50000)
    def steps(pos):
        first = {}
        for j in range(pos[0],len(rows[0])):
            first.setdefault(rows[0][j],j)
        for v,i in zip(rows[1:],pos[1:]):
            present = set(v[i:])
            first = {x:j for x,j in first.items() if x in present}
        return [(x,(j+1,)+tuple(v.index(x,i)+1 for v,i in zip(rows[1:],pos[1:]))) for x,j in first.items()]
    @lru_cache(maxsize=50000)
    def longest(pos):
        return max((1+longest(q) for x,q in steps(pos)),default=0)
    def visit(pos,a):
        if len(a)==n:
            yield a,pos
        elif len(a)+longest(pos)>=n:
            for x,q in steps(pos):
                if x not in a:
                    yield from visit(q,a+(x,))
    yield from visit((0,)*len(rows),())
    steps.cache_clear()
    longest.cache_clear()

def backwards(rows,n):
    # Append any common last cell. Collapse duplicate embeddings at latest positions.
    @lru_cache(maxsize=50000)
    def build(limits,k):
        if k==0:
            return ((),)
        if min(limits)<k:
            return ()
        prev = []
        for v,m in zip(rows,limits):
            prev.append({v[j]:j for j in range(k-1,m)})
        shared = set.intersection(*(set(t) for t in prev))
        return tuple(prefix+(x,) for x in shared
                     for prefix in build(tuple(t[x] for t in prev),k-1) if x not in prefix)
    result = set(build(tuple(map(len,rows)),n))
    build.cache_clear()
    return result

def returns(a,suffixes):
    # Necessary independent returns. Reserve slots for the unconstrained cells.
    need = [((4,4),),((2,4),(4,6)),((1,4),(2,2),(3,3)),()]
    good = []
    for req in need:
        choices = set()
        for i,v in enumerate(suffixes):
            j = 0
            prev = -1
            for col,k in req:
                try:
                    j = v.index(a[k],j+col-prev-1)+1
                except ValueError:
                    break
                prev = col
            else:
                if len(v)-j>=4-prev:
                    choices.add(i)
        good.append(choices)
    return good

def report(rows,n=11):
    trimmed = [v[:-5] for v in rows]
    fil = dict(common(trimmed,n))
    assert set(fil)==backwards(trimmed,n)
    freq = Counter()
    retained = []
    for a,pos in fil.items():
        tails = [v[i:] for v,i in zip(rows,pos)]
        good = returns(a,tails)
        for order in permutations(range(4)):
            ok = tuple(i for i,p in enumerate(order) if p in good[i])
            freq[''.join(map(str,ok))]+=1
            if len(ok)==4:
                retained.append([a,pos,order])
    return len(fil),freq,retained

def controls(head):
    for i in range(24):
        r = rng('gap',i)
        w,_,d,b,order = plant(head,i)
        rows = []
        for p in order:
            v = w[p][d:d+16+b]
            z = []
            for x in v:
                if r.randrange(2):
                    z.append(next(t for t in r.sample(range(83),83) if t!=x and t!=(z[-1] if z else head)))
                z.append(x)
            rows.append(z)
        a = w[order[0]][d:d+11]
        assert any(t==a and o==(0,1,2,3) for t,_,o in report(rows)[2])
        rows[-1] = [j%10 for j in range(len(rows[-1]))]
        assert report(rows)[0]==0

if __name__=='__main__':
    tic = time.monotonic()
    head,w = load()
    controls(head)
    counts,passing = {},[]
    dist = Counter()
    for ps in combinations(range(9),4):
        n,hits,kept = report([w[p] for p in ps])
        counts[''.join(map(str,ps))] = n
        dist.update(hits)
        if kept:
            print(ps,n,len(kept),flush=True)
            passing.append((ps,kept))
    data = dict(counts=counts,returns=dist,surviving=passing,seconds=time.monotonic()-tic)
    print(sum(counts.values()),Counter(counts.values()).most_common(10),dist,len(passing),data['seconds'])
    encoded = json.dumps(data)
    if len(encoded)<1000000:
        (OUT/'gaps.json').write_text(encoded+'\n')
