"""Cross-check two edits without the partition index or the edit-script generator."""
from edits import grid
from screen import *


def banks(rows,masks,w):
    edges={(a,b):1<<j for j,(a,b) in enumerate(combinations(range(w),2))}
    incident=[sum(v for e,v in edges.items() if i in e) for i in range(w)]
    paths=defaultdict(list)
    for n,path in sorted(grid(w)):
        unknown=0
        mapping={}
        for i,j in enumerate(path):
            if j<0:
                unknown|=incident[i]
            else:
                mapping[j]=i
        paths[n].append((mapping,unknown,5-w+len(mapping)))
    sets=[set() for _ in rows]
    for i,(row,m) in enumerate(zip(rows,masks)):
        for s in range(24,len(row)):
            for n,maps in paths.items():
                if s+n>len(row) or m.intersection(range(s,s+n)):
                    continue
                x=row[s:s+n]
                pairs=[(a,b) for a,b in combinations(range(n),2) if x[a]==x[b]]
                if len({b for a,b in pairs})<3:
                    continue
                for d,unk,need in maps:
                    kept=[(d[a],d[b]) for a,b in pairs if a in d and b in d]
                    if len({b for a,b in kept})>=need:
                        sets[i].add((sum(edges[e] for e in kept),unk))
    return sets


def agree(p,q):
    return not ((p[0]^q[0]) & ~(p[1]|q[1]))


def invert(bank):
    postings=defaultdict(list)
    for p in bank:
        bits=p[0]
        while bits:
            bit=bits&-bits
            postings[bit].append(p)
            bits-=bit
    return postings


def neighbors(p,index):
    bits=p[0]
    hits=set()
    while bits:
        bit=bits&-bits
        for q in index.get(bit,()):
            if agree(p,q):
                hits.add(q)
        bits-=bit
    return hits


def walk(groups):
    if not groups:
        return True
    if not all(groups):
        return False
    return any(walk([[q for q in g if agree(p,q)] for g in groups[1:]]) for p in groups[0])


def main():
    start=time.perf_counter()
    rows,_,masks=inputs()
    data={}
    for w in range(6,35):
        sets=banks(rows,masks[1],w)
        ids=sorted((i for i in range(9) if sets[i]),key=lambda i:len(sets[i]))
        chains=0
        if len(ids)>=4:
            idx={i:invert(sets[i]) for i in ids[1:]}
            for j,i in enumerate(ids[:-3]):
                for p in sets[i]:
                    groups=[]
                    for k in range(j+1,len(ids)):
                        g=neighbors(p,idx[ids[k]])
                        if g:
                            groups.append(g)
                        if len(groups)+len(ids)-k-1<3:
                            break
                    if len(groups)>=3:
                        chains+=1
                        assert not any(walk(triple) for triple in combinations(groups,3))
        data[w]=dict(counts=list(map(len,sets)),potential=chains)
        print(w,chains,flush=True)
    ref=json.loads((OUT/'edits.json').read_text())
    for w,d in data.items():
        assert all(ref[str(w)][k]==v for k,v in d.items())
    data['seconds']=time.perf_counter()-start
    print(data['seconds'])
    (OUT/'matrix.json').write_text(json.dumps(data,indent=1)+'\n')


if __name__=='__main__':
    main()
