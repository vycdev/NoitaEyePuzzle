"""Full relative-action isomorphism masks, independent of adjacency."""
from collections import Counter
from itertools import combinations
import json
from time import perf_counter
from corners import T, V, P, wide_masks, mapping, OUT, load
from windows import extract, evaluate, pattern, A

N = 120**3
ALL = (1<<N)-1


def pair(a,b,v,m):
    (s,x),(t,y) = a,b
    if s==t:
        return ALL if x==y else 0
    if s:
        x,y = y,x
    return (m[0,T[x][v[0]],T[y][0]] & m[1,T[x][v[1]],T[y][1]]
            & m[2,T[x][v[2]],T[y][2]])


def clause(left,right,v,m):
    result = ALL
    for i,j in combinations(range(len(left)),2):
        a,b = left[i],left[j]
        c,d = right[i],right[j]
        if a[0]==b[0] and c[0]==d[0]:
            assert (a==b)==(c==d)
        else:
            result &= ~(pair(a,b,v,m)^pair(c,d,v,m))
    return result


def indices(mask):
    for i,b in enumerate(mask.to_bytes((mask.bit_length()+7)//8,"little")):
        if b:
            for j in range(8):
                if (b>>j)&1:
                    yield i*8+j


def decode(i):
    vi,w = divmod(i,N)
    p,w = divmod(w,120**2)
    q,r = divmod(w,120)
    return vi,p,q,r


def intersect(masks,subset):
    z = (1<<(N*6))-1
    for i in subset:
        z &= masks[i]
        if z==1:
            break
    return z


def minimal(masks,full):
    # Reuse running intersections. Check smaller cardinalities in order.
    def walk(start,remaining,z,chosen):
        if not remaining:
            if z==full:
                yield chosen
            return
        for i in range(start,len(masks)-remaining+1):
            yield from walk(i+1,remaining-1,z&masks[i],chosen+[i])
    for n in range(1,len(masks)+1):
        solutions = list(walk(0,n,(1<<(6*N))-1,[]))
        if solutions:
            return dict(size=n,count=len(solutions),first=solutions[0])


def main():
    data = load()
    spans = extract(data)
    ref = [pattern([x for s,x in a]) for a,b in spans]
    m = wide_masks()
    masks = [0]*18
    clean = [0,0]
    for i,v in enumerate(V):
        for k,(a,b) in enumerate(spans):
            mask = clause(a,b,v,m)
            assert mask or i!=0
            masks[k] |= mask<<(i*N)
        for start in range(2):
            z = ALL
            for panel in data.values():
                for a,b in zip(panel[start:],panel[start+1:]):
                    z &= ~pair(a,b,v,m)
            clean[start] |= z<<(i*N)
    full = intersect(masks,range(18))
    assert full&1
    prior = json.loads((OUT/"windows.json").read_text())
    for name,c in zip(("raw","body"),clean):
        hist = Counter()
        # Access individual bits via bytes, avoiding repeated large shifts.
        cols = [a.to_bytes(6*N//8,"little") for a in masks]
        for x in indices(c):
            pos,shift = divmod(x,8)
            hist[sum((a[pos]>>shift)&1 for a in cols)] += 1
        assert {str(k):n for k,n in hist.items()}==prior[name]["passing_windows"]
    survivors,stable = Counter(),0
    first_other = None
    for x in indices(full):
        h = decode(x)
        up = mapping(h)
        r = evaluate(spans,up,A[0],ref)
        assert len(r["valid"])==18
        stable += len(r["stable"])==18
        sizes = tuple(len({y if s else up[y] for panel in data.values()
                           for s,y in panel[b:]}) for b in (0,1))
        survivors[str(sizes)] += 1
        if x and first_other is None:
            first_other = [V[h[0]],[P[k] for k in h[1:]],sizes]
    result = dict(all_count=sum(survivors.values()),stable=stable,raw_body_sizes=survivors,
                  first_other=first_other,
                  by_clause=[bin(a).count('1') for a in masks],
                  leave_out=[bin(intersect(masks,subset)).count('1')
                             for subset in reversed(list(combinations(range(18),17)))])
    print(result,flush=True)
    result["minimum"] = minimal(masks,full)
    print(result["minimum"])
    (OUT/"isolate.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    start = perf_counter()
    main()
    print("seconds",perf_counter()-start)
