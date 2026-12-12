"""Independent length and span replay by choosing repeated endpoints then singleton sets."""
from gaps import *


def cores(row,lo,hi,key):
    # Work in first-repeat order, each symbol appears twice.
    pairs = [(i,j) for i in range(lo,hi) for j in range(i+1,hi) if row[i]==row[j]]
    targets = [(key.index(v),len(key)-1-key[::-1].index(v)) for v in range(5)]
    def walk(k,used,path):
        if k==5:
            yield tuple(path)
            return
        a,b = targets[k]
        for i,j in pairs:
            if row[i] in used:
                continue
            path[a],path[b]=i,j
            z = [v for v in path if v is not None]
            if z==sorted(z):
                yield from walk(k+1,used|{row[i]},path)
            path[a]=path[b]=None
    return walk(0,set(),[None]*10)


def capacities(items,span):
    table=defaultdict(list)
    for lo,hi,p in items:
        n = min(hi-lo,span)
        for start in range(max(lo,p[-1]+1-n),min(p[0],hi-n)+1):
            gaps = tuple(range(a+1,b) for a,b in zip((start-1,)+p,p+(start+n,)))
            table[tuple(map(len,gaps))].append((p,gaps))
    return table


def profiles(caps,n):
    if not caps:
        if n==0:
            yield ()
        return
    for v in range(max(0,n-sum(caps[1:])),min(caps[0],n)+1):
        for suffix in profiles(caps[1:],n-v):
            yield (v,)+suffix


def possible(row,p,gaps,profile):
    # Enumerate sets explicitly, discarding repeats as soon as possible.
    blocked = {row[j] for j in p}
    def rec(k,taken):
        if k==len(gaps):
            return True
        labels = {row[j] for j in gaps[k]}-taken
        return any(rec(k+1,taken|set(y)) for y in combinations(labels,profile[k]))
    return rec(0,blocked)


def main():
    start = time.perf_counter()
    rows,_,masks = inputs()
    res = json.loads((OUT/'retain.json').read_text())
    key = bytes(json.loads((OUT/'gaps.json').read_text())['four'][0][1])
    ids = [6,4,3,5]
    items = {i:[(a,b,p) for a,b in free_intervals(len(rows[i]),masks[1][i])
                for p in cores(rows[i],a,b,key)] for i in ids}
    assert [len(items[i]) for i in sorted(ids)]==res['embeddings']
    out = {}
    for w,rec in res['results'].items():
        span=rec['maxspan']
        paths = rec['paths']
        assert max(p[-1]-p[0]+1 for p in paths.values())==span
        kernels=[]
        for i in ids:
            p=paths[PANELS[i]]
            assert p==sorted(set(p)) and masks[1][i].isdisjoint(range(p[0],p[-1]+1))
            s=[rows[i][j] for j in p]
            assert len(s)==int(w) and len(s)-len(set(s))>=5
            kernels.append([u==v for u,v in combinations(s,2)])
        assert all(t==kernels[0] for t in kernels)
        banks=[capacities(items[i],span-1) for i in ids]
        cand = set()
        for cap in banks[0]:
            cand.update(profiles(cap,int(w)-10))
        sizes = [len(cand)]
        for i,bank in zip(ids,banks):
            cand = {p for p in cand if any(all(v<=c for v,c in zip(p,cap)) and
                    any(possible(rows[i],loc,g,p) for loc,g in options)
                    for cap,options in bank.items())}
            sizes.append(len(cand))
        assert not cand
        out[w]=sizes
    out['seconds']=time.perf_counter()-start
    print(out)
    (OUT/'replay.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    main()
