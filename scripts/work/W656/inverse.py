from time import process_time as cpu
from itertools import permutations, combinations
from pack import save, rows, verify, rng
from minimum import load


def pack(edges,n,k,rand=None):
    adj = [set() for _ in range(n)]
    for x,y in edges:
        adj[x].add(y)
        adj[y].add(x)
    free = [set(range(k)) for _ in range(n)]
    groups = [[] for _ in range(k)]
    while any(adj):
        slack = [2*len(f)-len(a) for f,a in zip(free,adj)]
        if min(slack)<0:
            return
        x,y = min(((x,y) for x in range(n) for y in adj[x] if x<y),
                  key=lambda p:(len(free[p[0]]&free[p[1]]),min(slack[v] for v in p),
                                slack[p[0]]+slack[p[1]],p))
        common = free[x]&free[y]
        options = []
        for z in range(n):
            if z in (x,y) or not common&free[z]:
                continue
            gain = (z in adj[x])+(z in adj[y])
            if (not slack[x] and z not in adj[x] or not slack[y] and z not in adj[y]
                or slack[z]+gain<2):
                continue
            options.append((-gain,slack[z] if gain==2 else -slack[z],rand.random() if rand else z,z))
        if not options:
            return
        z = min(options)[-1]
        r = min(common&free[z],key=lambda r:(len(groups[r]),rand.random() if rand else r))
        groups[r].append((x,y,z))
        for a,b in ((x,y),(y,z),(z,x)):
            free[a].remove(r)
            adj[a].discard(b)
            adj[b].discard(a)
    return groups


def tiny():
    counts = []
    for n in range(3,6):
        edges = list(combinations(range(n),2))
        masks = {sum(1<<j for j,(x,y) in enumerate(edges) if p[x]==y or p[y]==x)
                 for p in permutations(range(n)) if all(p[p[p[x]]]==x for x in range(n))}
        full = {0:0}
        layer = {0}
        while layer:
            layer = {a|b for a in layer for b in masks}-full.keys()
            full.update(dict.fromkeys(layer,max(full.values())+1))
        good = 0
        for mask in range(1<<len(edges)):
            target = [e for j,e in enumerate(edges) if mask>>j&1]
            opt = min(cost for m,cost in full.items() if m&mask==mask)
            assert max(sum(x in e for e in target) for x in range(n))<=2*opt
            proof = pack(target,n,opt)
            if proof is not None:
                good+=1
                bank = rows(proof,n,True)
                verify(bank+[[p.index(i) for i in range(n)] for p in bank],target,n,2*opt,True)
            assert not opt or pack(target,n,opt-1) is None
        counts.append([good,1<<len(edges)])
    return counts


def main():
    start = cpu()
    small = tiny()
    print(small,flush=True)
    arcs = {(x,y) for b in load() for x,y in zip(b,b[1:])}
    edges = {tuple(sorted(a)) for a in arcs}
    for i in range(256):
        if cpu()-start>880:
            break
        proof = pack(edges,83,16,rng('inverse',i))
        if proof:
            for f in (False,True):
                bank = rows(proof,83,f)
                verify(bank+[[p.index(i) for i in range(83)] for p in bank],arcs,83,32,f)
            save('inverse',dict(triples=proof,tiny=small,attempt=i,cpu=cpu()-start))
            print(i,cpu()-start)
            return
    print('unresolved',cpu()-start)


if __name__=='__main__':
    main()
