"""Enumerate set partitions and simultaneous orientation capacity constraints."""
from replay import *
from screen import solve
from itertools import combinations

bodies = sorted({i for i,t in sites})


def partitions(prefix=(0,)):
    if len(prefix)==len(bodies):
        yield prefix
        return
    for j in range(max(prefix)+2):
        yield from partitions(prefix+(j,))


def orient(groups,classes):
    # Each block can use at most 42 labels of either colour. Complete
    # to 83 labels by independently assigning unused ones.
    loads = [[0,0] for _ in range(classes)]
    costs = []
    for group in groups:
        c = Counter((b,x) for b,v,x in group)
        costs.append([(b,c[b,0],c[b,1]) for b in sorted({b for b,v,x in group})])
    order = sorted(range(len(groups)),key=lambda i:-len(groups[i]))
    chosen = [0]*len(groups)
    def search(depth):
        if depth==len(groups):
            return True
        i = order[depth]
        for x in range(2 if depth else 1):
            for b,u,v in costs[i]:
                loads[b][x]+=u
                loads[b][1-x]+=v
            chosen[i] = x
            if all(max(loads[b])<=42 for b,u,v in costs[i]) and search(depth+1):
                return True
            for b,u,v in costs[i]:
                loads[b][x]-=u
                loads[b][1-x]-=v
        return False
    if search(0):
        return {(b,v):x^chosen[i] for i,g in enumerate(groups) for b,v,x in g}
    return None


def trial(prefix):
    group = dict(zip(bodies,prefix))
    node = {p:(group[p[0]],glyph[p]) for p in sites}
    vertices = sorted(set(node.values()))
    index = {v:k for k,v in enumerate(vertices)}
    eq = [(index[node[p]],index[node[q]],(q[1]-p[1])%2,k) for k,(p,q) in enumerate(coords)]
    col,walk = solve(eq,len(vertices))
    # BFS independently in named vertex space.
    graph = defaultdict(list)
    for k,(p,q) in enumerate(coords):
        d = int(rows[k]['offset'])%2
        graph[node[p]].append((node[q],d))
        graph[node[q]].append((node[p],d))
    seen = {}
    groups = []
    good = True
    for v in vertices:
        if v in seen:
            continue
        queue = [v]
        seen[v] = 0
        for a in queue:
            for b,d in graph[a]:
                if b not in seen:
                    seen[b] = seen[a]^d
                    queue.append(b)
                good &= seen[a]^seen[b]==d
        groups.append([(b,v,seen[b,v]) for b,v in queue])
    assert good==bool(not walk)
    if not good:
        return False,False
    coloring = orient(groups,max(prefix)+1)
    if coloring is None:
        # A separately impossible single-block capacity is a sufficient
        # certificate. Fail closed if coupled capacities require more work.
        impossible = False
        for b in set(prefix):
            poly = 1
            total = 0
            for comp in groups:
                n,m = [sum(i==b and z==x for i,v,z in comp) for x in (0,1)]
                poly = (poly<<n)|(poly<<m)
                total+=n+m
            impossible |= not any(poly>>j&1 for j in range(max(0,total-42),43))
        assert impossible
        return True,False
    assert all(coloring[node[p]]^coloring[node[q]]==(p[1]^q[1])%2 for p,q in coords)
    for b in set(prefix):
        zero,one = [sum(i==b and coloring[i,v]==x for i,v in vertices) for x in (0,1)]
        assert max(zero,one)<=42 and min(zero,one)<=41
        assert (42-max(zero,one))+(41-min(zero,one))==83-zero-one
    return True,True


def main():
    report = defaultdict(list)
    counts = defaultdict(Counter)
    ok = []
    for prefix in partitions():
        n = max(prefix)+1
        counts[n]['total']+=1
        sat,bal = trial(prefix)
        counts[n]['sat']+=sat
        counts[n]['balanced']+=bal
        if bal:
            report[n].append(''.join(map(str,prefix)))
            ok.append(prefix)
    assert [counts[i]['total'] for i in range(1,8)]==[1,63,301,350,140,21,1]
    apart = [(bodies[i],bodies[j]) for i,j in combinations(range(7),2) if all(p[i]!=p[j] for p in ok)]
    print(counts,apart,min(report))
    (out/'sharing.json').write_text(json.dumps(dict(bodies=bodies,counts=counts,apart=apart,
                                                      feasible=report),indent=1)+'\n')

if __name__=='__main__':
    main()
