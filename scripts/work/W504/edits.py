"""Partial equality partitions induced by independent Levenshtein alignments."""
from screen import *
from itertools import product
from functools import lru_cache


@lru_cache(None)
def align(w):
    # Return latent->observed maps. A hole consumes 0 or 1 observation.
    paths = {}
    base = tuple(range(w))
    for h in range(3):
        for holes in combinations(base,h):
            for consume in product((0,1),repeat=h):
                omit = {k for k,v in zip(holes,consume) if not v}
                for extra in range(3-h):
                    n = w-len(omit)+extra
                    for skip in combinations(range(n),extra):
                        it = iter(j for j in range(n) if j not in skip)
                        path = tuple(-1 if k in omit else next(it) for k in base)
                        path = tuple(-1 if k in holes else j for k,j in enumerate(path))
                        paths[n,path]=h
    return paths


def grid(w):
    out=set()
    def visit(i,j,budget,path):
        if i==w:
            out.add((j,path))
        if i<w:
            visit(i+1,j+1,budget,path+(j,))
        if budget:
            visit(i,j+1,budget-1,path)
            if i<w:
                visit(i+1,j,budget-1,path+(-1,))
                visit(i+1,j+1,budget-1,path+(-1,))
    visit(0,0,2,())
    return out


def sketches(rows,masks,w,minimum=5):
    maps = align(w)
    assert grid(w)==set(maps)
    ops = defaultdict(list)
    for (n,path),h in maps.items():
        inverse = [-1]*n
        for k,j in enumerate(path):
            if j>=0:
                inverse[j]=k
        holes=tuple(i for i,v in enumerate(path) if v<0)
        ops[n].append((path,inverse,holes,minimum-h))
    banks = [dict() for row in rows]
    for n,steps in ops.items():
        for i,s in places(rows,masks,n):
            x = rows[i][s:s+n]
            if n-len(set(x))<minimum-2:
                continue
            pairs = [(a,b) for b,v in enumerate(x) for a in range(b) if x[a]==v]
            for path,inv,holes,need in steps:
                ties = tuple((inv[a],inv[b]) for a,b in pairs if inv[a]>=0 and inv[b]>=0)
                if len(ties)>=need and len({b for a,b in ties})>=need:
                    banks[i].setdefault((holes,ties),(s,n,path))
    return banks


def positions(bits):
    while bits:
        low = bits&-bits
        yield low.bit_length()-1
        bits-=low


class Index:
    def __init__(self,bank,w):
        self.items=list(bank)
        self.mask=(1<<len(bank))-1
        size=(len(bank)+7)//8
        holes=[bytearray(size) for _ in range(w)]
        edges=defaultdict(lambda:bytearray(size))
        for i,(blank,ties) in enumerate(bank):
            v=1<<(i%8)
            for k in blank:
                holes[k][i//8]|=v
            for edge in ties:
                edges[edge][i//8]|=v
        h=[int.from_bytes(b,'little') for b in holes]
        self.compat={e:int.from_bytes(edges[e],'little')|h[e[0]]|h[e[1]]
                     for e in combinations(range(w),2)}

    def allowed(self,pattern):
        blank,ties=pattern
        valid=self.mask
        for edge in ties:
            valid &= self.compat[edge]
            if not valid:
                return []
        return [self.items[j] for j in positions(valid) if all(
            a in blank or b in blank or (a,b) in ties for a,b in self.items[j][1])]


def compatible(x,y):
    # Every edge on which two restrictions disagree needs a hole.
    return all(a in y[0] or b in y[0] or (a,b) in y[1] for a,b in x[1]) and all(
        a in x[0] or b in x[0] or (a,b) in x[1] for a,b in y[1])


def complete(quad,w,minimum):
    parent=list(range(w))
    for holes,ties in quad:
        for i,j in ties:
            a,b=parent[i],parent[j]
            if a!=b:
                parent=[a if v==b else v for v in parent]
    graph={v:set() for v in parent}
    for holes,ties in quad:
        for i,j in combinations(range(w),2):
            if i in holes or j in holes or (i,j) in ties:
                continue
            a,b=parent[i],parent[j]
            if a==b:
                return None
            graph[a].add(b)
            graph[b].add(a)
    def color(assigned):
        if len(assigned)==len(graph):
            return code(assigned[v] for v in parent)
        v=max(graph.keys()-assigned.keys(),key=lambda x:len(graph[x]))
        blocked={assigned[u] for u in graph[v] if u in assigned}
        for c in range(min(w-minimum,len(set(assigned.values()))+1)):
            if c not in blocked:
                ans=color({**assigned,v:c})
                if ans:
                    return ans
    return color({})


def verify(rows,bankids,banks,quad,key,minimum):
    assert len(key)-len(set(key))>=minimum
    witnesses=[]
    for i,pattern in zip(bankids,quad):
        s,n,path=banks[i][pattern]
        x=rows[i][s:s+n]
        keep=[(key[k],x[j]) for k,j in enumerate(path) if j>=0]
        assert bij(*zip(*keep))
        assert (n,path) in grid(len(key))
        f=dict(keep)
        fresh=iter(sorted(set(range(83))-set(f.values())))
        for k in key:
            if k not in f:
                f[k]=next(fresh)
        prev=list(range(n+1))
        for v in key:
            cur=[prev[0]+1]
            for j,y in enumerate(x):
                cur.append(min(prev[j+1]+1,cur[-1]+1,prev[j]+int(f[v]!=y)))
            prev=cur
        assert prev[-1]<=2
        witnesses.append((i,s,n,path,prev[-1]))
    return dict(shape=list(key),witnesses=witnesses)


def search(rows,masks,w,minimum=5):
    banks=sketches(rows,masks,w,minimum)
    ids=sorted((i for i,b in enumerate(banks) if b),key=lambda i:len(banks[i]))
    rec=dict(counts=list(map(len,banks)),alignments=len(align(w)),anchors=0,
             potential=0,triangles=0,quartets=0)
    if len(ids)<4:
        return rec
    indices={i:Index(banks[i],w) for i in ids[1:]}
    for j,i in enumerate(ids[:-3]):
        for seed in banks[i]:
            rec['anchors']+=1
            near={}
            for t,p in enumerate(ids[j+1:]):
                hits=indices[p].allowed(seed)
                if hits:
                    near[p]=hits
                if len(near)+len(ids)-j-2-t<3:
                    break
            if len(near)<3:
                continue
            rec['potential']+=1
            for a,b,c in combinations(sorted(near,key=lambda p:len(near[p])),3):
                for x in near[a]:
                    choices=[z for z in near[c] if compatible(x,z)]
                    if not choices:
                        continue
                    for y in near[b]:
                        if compatible(x,y):
                            rec['triangles']+=1
                            for z in choices:
                                if compatible(y,z):
                                    rec['quartets']+=1
                                    key=complete((seed,x,y,z),w,minimum)
                                    if key:
                                        rec['example']=verify(rows,[i,a,b,c],banks,
                                                              (seed,x,y,z),key,minimum)
                                        return rec
    return rec


def tests():
    base=bytes(range(8))+bytes(range(5))
    rows=[base,base[:3]+base[4:-1],base[:5]+bytes([8,9])+base[5:],
          bytes([9])+base[1:11]+bytes([8])+base[12:]]
    masks=[set(range(24)) for r in rows]
    packets=[bytes(range(24))+x for x in rows]
    assert 'example' in search(packets,masks,13)
    packets[-1]=bytes(range(37))
    assert 'example' not in search(packets,masks,13)
    # Exhaustive consistent and inconsistent binary partitions on small grids.
    for w in range(3,7):
        patterns={code(x) for x in product(range(w),repeat=w)}
        parts=set()
        for key in patterns:
            for h in range(3):
                for holes in combinations(range(w),h):
                    edges=tuple((a,b) for a,b in combinations(range(w),2)
                                if a not in holes and b not in holes and key[a]==key[b])
                    parts.add((holes,edges))
        idx=Index(parts,w)
        for p in parts:
            assert set(idx.allowed(p))=={q for q in parts if compatible(p,q)}
        r=rng('tiny',w)
        for _ in range(100):
            quad=r.sample(sorted(parts),4)
            want=any(w-len(set(k))>=2 and all(all(
                (k[a]==k[b])==((a,b) in edges) for a,b in combinations(range(w),2)
                if a not in h and b not in h) for h,edges in quad) for k in patterns)
            assert bool(complete(quad,w,2))==want


def main():
    start=time.perf_counter()
    tests()
    rows,_,masks=inputs()
    data={}
    for w in range(6,35):
        rec=search(rows,masks[1],w)
        print(w,rec,flush=True)
        data[w]=rec
    data['seconds']=time.perf_counter()-start
    print(data['seconds'])
    (OUT/'edits.json').write_text(json.dumps(data,indent=1)+'\n')


if __name__=='__main__':
    main()
