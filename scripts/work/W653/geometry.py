from routes import *

def compatible(arcs,s,q):
    # State: each stack forbids a set of future arcs. Queue state is last
    # closing position. Reject if even the forced queue subsequence fails.
    from bisect import bisect_left
    n=len(arcs)
    ends=[b for a,b in arcs]
    later=[sum(1<<j for j,(c,d) in enumerate(arcs) if a<c<b<d) for a,b in arcs]
    lanes=[0]*s
    tails=[-1]*q
    assigned={}
    nodes=0
    dead=set()
    def dfs(i):
        nonlocal nodes
        nodes+=1
        if i==n:return True
        mask=((1<<n)-1)^((1<<i)-1)
        key=(i,tuple(sorted(v&mask for v in lanes)),tuple(sorted(tails)))
        if key in dead:return False
        forced=mask
        for v in lanes:forced&=v
        u=list(key[2])
        for j in bits(forced):
            k=bisect_left(u,ends[j])-1
            if k<0:return False
            u[k]=ends[j]
        b=ends[i]
        j=max((j for j in range(q) if tails[j]<b),key=tails.__getitem__,default=None)
        if j is not None:
            v=tails[j]
            tails[j]=b
            assigned[i]=j+s
            if dfs(i+1):return True
            tails[j]=v
        seen=set()
        for j,v in enumerate(lanes):
            if (v>>i)&1 or (v&mask) in seen:continue
            seen.add(v&mask)
            lanes[j]=v|later[i]
            assigned[i]=j
            if dfs(i+1):return True
            lanes[j]=v
        if len(dead)<300000:dead.add(key)
        return False
    r=dfs(0)
    return dict(status='SAT' if r else 'UNSAT',nodes=nodes,route=assigned if r else None)

def hit(arcs,s,q):
    # Every (q+1)-chain of strict containments needs at least one stack arc.
    n=len(arcs)
    nested=[sum(1<<j for j,(c,d) in enumerate(arcs) if a<c<d<b) for a,b in arcs]
    cross=[sum(1<<j for j,(c,d) in enumerate(arcs) if a<c<b<d or c<a<d<b) for a,b in arcs]
    full=(1<<n)-1
    chains=[]
    def extend(pool,k,m):
        if not k:
            chains.append(m)
        else:
            for i in bits(pool):extend(pool&nested[i],k-1,m|(1<<i))
    extend(full,q+1,0)
    covers=[0]*n
    for j,m in enumerate(chains):
        for i in bits(m):covers[i]|=1<<j
    route={}
    nodes=0
    def dfs(unhit,allowed):
        nonlocal nodes
        nodes+=1
        if not unhit:return True
        free=0
        for m in allowed:free|=m
        candidates=full
        degree=n+1
        for k in bits(unhit):
            t=chains[k]&free
            if not t:return False
            if size(t)<degree:
                degree=size(t)
                candidates=t
                if degree==1:break
        for i in sorted(bits(candidates),key=lambda j:-size(covers[j]&unhit)):
            seen=set()
            for j,m in enumerate(allowed):
                if not (m>>i)&1 or m in seen:continue
                seen.add(m)
                route[i]=j
                nxt=allowed.copy()
                nxt[j]&=~cross[i]
                if dfs(unhit&~covers[i],nxt):return True
                del route[i]
            allowed=[m&~(1<<i) for m in allowed]
        return False
    r=dfs((1<<len(chains))-1,[full]*s)
    if r:
        for i in range(n):
            if i not in route:
                route[i]=max((route[j]+1 for j in range(i) if route[j]>=s and nested[j]>>i&1),default=s)
                assert route[i]<s+q
    return dict(status='SAT' if r else 'UNSAT',nodes=nodes,route=route if r else None)
