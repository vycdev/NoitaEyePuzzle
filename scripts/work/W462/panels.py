"""Small unions with one order pair per panel and shared pupil numbering."""
from collections import Counter
import json
from itertools import product
from time import perf_counter
from extend import A, G, V, load, OUT
from windows import PUBLIC, pattern, same

PAIRS = list(product(range(6),repeat=2))
B = [1<<i for i in range(125)]


def mask(seq):
    return sum(B[i] for i in set(seq))


def subsets(sets,order,depth=0,union=0):
    if depth==len(order):
        yield (),union
        return
    i = order[depth]
    for k,s in enumerate(sets[i]):
        if i==0 and k>=6:
            break
        new = union|s
        if bin(new).count('1')<=85:
            for tail,m in subsets(sets,order,depth+1,new):
                yield (k,)+tail,m


def contained(sets):
    counts = Counter()
    for i in range(0,len(G),6):
        for size in (83,85):
            target = mask([x for x,v in enumerate(A[i]) if v<size])
            ways = Counter({0:1})
            for row in sets:
                valid = [s for s in row if s&target==s]
                if not valid:
                    ways = {}
                    break
                new = Counter()
                for sofar,n in ways.items():
                    for s in valid:
                        new[s|sofar] += n
                ways = new
            if ways:
                counts[size] += ways[target]
    return counts


def canonical(keys):
    return tuple(pattern([x for p in keys for x in p]))


def main(data,b):
    rows = [[[A[pair[s]][x] for s,x in panel[b:]] for pair in PAIRS]
            for panel in data.values()]
    sets = [[mask(seq) for seq in row] for row in rows]
    natural = list(range(9))
    other = [0,7,4,5,6,8,2,1,3]
    fast = dict(subsets(sets,natural))
    assert fast=={tuple(k[other.index(i)] for i in natural):m for k,m in subsets(sets,other)}
    counts = Counter()
    hist = Counter()
    zero = Counter()
    c0 = canonical([r[0] for r in rows])
    parts = set()
    windows = json.loads(PUBLIC.read_text())["windows"]
    targets = Counter(mask([x for x,v in enumerate(a) if v<n]) for a in A for n in (83,85))
    examples = {}
    for k,m in fast.items():
        seqs = [row[idx] for row,idx in zip(rows,k)]
        part = canonical(seqs)
        size = len(set(x for seq in seqs for x in seq))
        assert size==bin(m).count("1")
        parts.add(part)
        clean = all(a!=c for seq in seqs for a,c in zip(seq,seq[1:]))
        wpass = True
        for w in windows:
            start,end = w['start']+1-b,w['other_start']+1-b
            x = seqs[w["i"]][start:start+w["length"]]
            y = seqs[w["j"]][end:end+w["length"]]
            assert same(x,y)==(pattern(x)==pattern(y))
            if not same(x,y):
                wpass=False
                break
        flags = f"size={size},clean={int(clean)},windows={int(wpass)},same={int(c0==part)}"
        hist[size] += 720
        counts[flags] += 720
        if targets[m]:
            zero[flags] += targets[m]
            if flags not in examples:
                a = next(i for i,arr in enumerate(A) if mask([x for x,v in enumerate(arr) if v<size])==m)
                p,v = G[a]
                examples[flags] = dict(digits=p,orders=[
                    ["".join(str(1+V[j][i]) for i in v) for j in PAIRS[idx]] for idx in k])
                assert {A[a][x] for seq in seqs for x in seq}==set(range(size))
    direct = contained(sets)
    for n in (83,85):
        assert direct[n]==sum(v for k,v in zero.items() if k.startswith(f"size={n},"))
    print(b,len(fast),len(parts),hist,counts,zero)
    return dict(by_size=hist,partitions=len(parts),all_counts=counts,
                zero_83_or_85=zero,examples=examples)


if __name__=="__main__":
    start = perf_counter()
    data = load()
    result = {f:main(data,b) for b,f in enumerate(("raw","body"))}
    (OUT/"panels.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("seconds",perf_counter()-start)
