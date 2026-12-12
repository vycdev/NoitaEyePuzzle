"""Minimum aligned exceptions. Pure conflict graphs, no keys."""
from base import *
from free import joined
from replay import windows
from time import perf_counter
from itertools import product
from functools import lru_cache

def graph(x,y):
    # Bits for cells sharing exactly one of the two values.
    a=defaultdict(int)
    b=defaultdict(int)
    for i,(u,v) in enumerate(zip(x,y)):
        a[u]|=1<<i
        b[v]|=1<<i
    return [a[u]^b[v] for u,v in zip(x,y)]

def bits(m):
    while m:
        yield (m&-m).bit_length()-1
        m&=m-1

def cost(adj):
    @lru_cache(None)
    def solve(s):
        if not s:return 0
        # A simplicial vertex may always be kept (at most one member
        # of its closed neighbourhood can be in an independent set).
        vertex=-1
        high=0
        for i in bits(s):
            nb=adj[i]&s
            if not nb:return solve(s^(1<<i))
            deg=bin(nb).count('1')
            if deg==1 or all((adj[j]|(1<<j))&nb==nb for j in bits(nb)):
                return deg+solve(s^nb^(1<<i))
            if deg>high:vertex=i;high=deg
        comp=1<<vertex
        frontier=comp
        while frontier:
            more=0
            for i in bits(frontier):more|=adj[i]
            frontier=more&s&~comp
            comp|=frontier
        if comp!=s:return solve(comp)+solve(s^comp)
        return min(1+solve(s^(1<<vertex)),high+solve(s&~adj[vertex]^(1<<vertex)))
    m=sum(1<<i for i,a in enumerate(adj) if a)
    result=solve(m)
    solve.cache_clear()
    return result

def one(x,y):
    d=defaultdict(Counter)
    for u,v in zip(x,y):d[u][v]+=1
    return len(x)-sum(max(c.values()) for c in d.values())

def decision(x,y,b):
    # Upper bound retained cells by a cover of weighted equality groups.
    # A group can retain copies of only one joint value. If each endpoint
    # supplies a nonnegative integer charge, and each joint count is
    # covered by its two charges, their sum bounds all retained cells.
    # Encode charge levels by a bipartite graph. Compute minimum cost
    # only, by unit flow. For exactness see WORK_W547.
    links=defaultdict(list)
    for (u,v),n in Counter(zip(x,y)).items():
        for i in range(1,n+1):
            links[u,i].append((v,n+1-i))
    flow={}
    def augment(left,visited):
        for right in links[left]:
            if right in visited:continue
            visited.add(right)
            if right not in flow or augment(flow[right],visited):
                flow[right]=left
                return True
        return False
    for node in links:augment(node,set())
    return len(x)-len(flow)<=b

def tiny():
    g=rng('cover',1)
    for _ in range(300):
        n=g.randint(2,10)
        x,y=[[g.randrange(4) for _ in range(n)] for _ in range(2)]
        exact=next(k for k in range(n+1) if any(canon(x[i] for i in ids)==canon(y[i] for i in ids)
                       for ids in combinations(range(n),n-k)))
        assert cost(graph(x,y))==exact and decision(x,y,exact) and not decision(x,y,exact-1)

def main():
    start=perf_counter()
    tiny()
    cases=list(windows())
    stats=defaultdict(Counter)
    audit=Counter()
    for join,src in enumerate([books(),joined()]):
        for l,runs in src.items():
            for shape in sorted({q[2] for q in cases}):
                subset=[q for q in cases if q[2]==shape]
                for k,v in product((1,2),(0,1)):
                    records=[]
                    for r,ends,lines in pack(runs,shape):
                        x=codes([word for line in lines for word in line[::1-2*v]],k)
                        for p,j,_,y in subset:
                            c=cost(graph(x,y))
                            records.append((c,x,y))
                            key=f'{join} {l} {k} {v} {N[p]} {j}'
                            stats[key][c]+=1
                    m=min(t[0] for t in records)
                    for c,x,y in records:
                        lb=max(one(x,y),one(y,x))
                        assert lb<=c
                        audit['all']+=1
                        if lb<m:
                            assert not decision(x,y,m-1)
                            audit['replay_lower']+=1
                        if c==m:
                            assert decision(x,y,m)
                            audit['replay_upper']+=1
            print(join,l,audit,flush=True)
    save('distance.json',dict(stats=stats,audit=audit,seconds=perf_counter()-start))
if __name__=='__main__':main()
