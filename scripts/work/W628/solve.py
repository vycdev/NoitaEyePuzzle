from main import *
from functools import lru_cache

def mis(g):
    # Independent set in complement. If x has <=1 neighbor can take x.
    universe=sum(1<<v for v in g)
    closed={v:universe^g[v] for v in g}
    @lru_cache(None)
    def opt(m):
        best=0
        for v in bits(m):
            d=size(m&closed[v])
            if d<=2:
                return 1+opt(m&g[v])
            if d>best:
                best=d
                pivot=v
        if not m:return 0
        return max(1+opt(m&g[pivot]),opt(m^(1<<pivot)))
    n=opt(universe)
    opt.cache_clear()
    return n

def assign(g,q,k,limit=500000):
    allowed={v:(1<<k)-1 for v in g if v not in q}
    for i,w in enumerate(q):
        for v in bits(g[w]):
            if v in allowed:allowed[v]&=~(1<<i)
    nodes=0
    slots=[[v] for v in q]+[[] for _ in range(k-len(q))]
    def search(a):
        nonlocal nodes
        nodes+=1
        if nodes>limit: raise TimeoutError
        if not a:return True
        v=min(a,key=lambda v:(size(a[v]),-size(g[v])))
        vs=a.pop(v)
        empty=False
        for i in bits(vs):
            if not slots[i]:
                if empty:break
                empty=True
            slots[i].append(v)
            b=a.copy()
            for w in a:
                if g[v]>>w&1:b[w]&=~(1<<i)
            if search(b):return True
            slots[i].pop()
        return False
    return (slots if search(allowed) else None),nodes

def solve(xs):
    g,p=graph(xs)
    q=clique(g)
    assert mis(g)==len(q)>=max(p)[0]
    upper=greedy(g,q,seed('greedy',0))
    counts={}
    for k in range(len(q),len(upper)):
        groups,n=assign(g,q,k)
        counts[k]=n
        if groups:
            upper=groups
            break
    verify(xs,q,upper)
    return dict(peaks=p,edges=sum(map(size,g.values()))//2,clique=q,groups=upper,nodes=counts)

if __name__=='__main__':
    t=time.perf_counter()
    data={}
    for key,xs in cases(inputs()):
        d=data[key]=solve(xs)
        print(key,len(d['clique']),len(d['groups']),d['nodes'],round(time.perf_counter()-t,3),flush=True)
    (OUT/'allocations.json').write_text(json.dumps(data,indent=1)+'\n')
