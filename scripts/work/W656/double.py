"""Pack only triangles with at least two measured arcs."""
from collections import Counter
import json
from pack import OUT, verify, rows, save, rng
from minimum import load
from sparse import triangles
from support import color
from time import process_time as cpu


def match(edges,arcs,slack,k,rand):
    rem = set(edges)
    choices = {}
    seen = set()
    blocks = []
    def add(a,b):
        x,y = a
        u,z = b
        assert y==u and z!=x
        assert (z,x) not in seen and (z,x) not in arcs
        blocks.append((x,y,z))
        seen.add((z,x))
        rem.remove(a)
        rem.remove(b)
        slack[y]+=1

    # Center enough paths at every saturated site.
    for y in sorted(range(83),key=lambda y:slack[y]):
        while slack[y]<0:
            ins = [a for a in sorted(rem) if a[1]==y]
            outs = [b for b in sorted(rem) if b[0]==y]
            opts = [(a,b) for a in ins for b in outs if a[0]!=b[1]
                    and (b[1],a[0]) not in arcs and (b[1],a[0]) not in seen]
            if not opts:
                return
            a,b = max(opts,key=lambda p:(min(slack[p[0][0]],slack[p[1][1]]),rand.random()))
            add(a,b)
    # Bipartite roles are not fixed. Use undirected matching with each
    # closing edge a resource of capacity one.
    fixed = len(blocks)
    starts = [[] for _ in range(83)]
    for a in sorted(rem):
        starts[a[0]].append(a)
        choices[a] = []
    for a in sorted(rem):
        for b in starts[a[1]]:
            close = b[1],a[0]
            if b[1]!=a[0] and close not in arcs and close not in seen:
                choices[a].append((b,close))
                choices[b].append((a,close))
    # Repeatedly displace a conflicting pair, including a closing-edge
    # owner if needed. The fixed prefix stays intact.
    mate = {}
    owners = {}
    def drop(a):
        b,c = mate.pop(a)
        mate.pop(b)
        owners.pop(c)
        rem.update((a,b))
    if not all(choices.values()):
        return
    for step in range(4000):
        if not rem:
            assert len(owners)==len(mate)//2
            blocks.extend((x,y,w) for (x,y),((v,w),c) in mate.items() if y==v)
            return blocks
        a = min(sorted(rem),key=lambda e:(len(choices[e]),rand.random()))
        b,c = min(choices[a],key=lambda pair:((pair[0] in mate)+(pair[1] in owners),rand.random()))
        if b in mate:
            drop(b)
        if c in owners:
            drop(owners[c])
        mate[a] = b,c
        mate[b] = a,c
        owners[c] = a
        rem.remove(a)
        rem.remove(b)


def solve(arcs,t,k,cap,T,deadline):
    rand = rng('double%d-%d'%(t,k),cap)
    failures = Counter()
    start = cpu()
    for i in range(256):
        if cpu()>deadline:
            break
        base = rand.sample(T,len(arcs)-2*k*cap)
        rem = arcs-{e for tri in base for e in tri}
        d = Counter(v for a in rem for v in a)
        units = [tuple(x for x,y in g) for g in base]
        d.update(x for g in units for x in g)
        extra = match(rem,arcs,[k-d[i] for i in range(83)],k,rand)
        if not extra:
            failures['match']+=1
            continue
        groups,steps = color(units+extra,k,rand,cap)
        if not groups:
            failures['color']+=1
            continue
        p = rows(groups,83,False)
        verify(p,arcs,83,k,False)
        assert all(len(g)==cap for g in groups)
        assert len({(x,y) for row in p for x,y in enumerate(row) if x!=y})==3*k*cap
        hits = [{(a,b),(b,c),(c,a)}&arcs for g in groups for a,b,c in g]
        assert min(map(len,hits))==2
        e = next(h for h in hits if len(h)==2)
        assert len(e-{min(e)})==1
        save(f'double{t}_{k}_{cap}',dict(triples=groups,steps=steps,fails=failures,cpu=cpu()-start))
        print(t,k,cap,failures,cpu()-start,flush=True)
        return
    print('unresolved',t,k,cap,failures,cpu()-start,flush=True)


if __name__=='__main__':
    for t in (0,1):
        arcs = {(x,y) for b in load() for x,y in zip(b[t:],b[t+1:])}
        tri = triangles(arcs)
        take = json.loads((OUT/f'fold{t}.json').read_text())['take']
        T = [tri[j] for j in take]
        for k in (19,27,30):
            deadline = cpu()+750
            for cap in range((331+k-1)//k,len(arcs)//(2*k)+1):
                solve(arcs,t,k,cap,T,deadline)
