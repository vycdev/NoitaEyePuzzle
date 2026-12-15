"""Weighted exact cover with an independent proof-tree verifier."""
from model import *

def solve(groups,w,k,cap=2000000):
    size = len(w)
    initial = (1<<size)-1
    allgroups = set(groups)|{1<<x for x in range(size)}
    by = [[] for _ in range(size)]
    cost = {}
    for g in sorted(allgroups,key=lambda g:(-pop(g),g)):
        cost[g] = sum(w[x] for x in members(g))
        assert cost[g]<=2
        for x in members(g):by[x].append(g)
    log = []
    def visit(left,need,slack):
        if len(log)>=cap:raise TimeoutError
        index = len(log)
        log.append(None)
        if not need or pop(left)<need or slack<0:
            return () if left==need==0 else None
        def options(x):
            return [g for g in by[x] if not g&~left and cost[g]+slack>=2]
        x = min(members(left),key=lambda i:len(options(i)))
        children = []
        log[index]=(x,children)
        for g in options(x):
            children.append((g,len(log)))
            sub = visit(left^g,need-1,slack-2+cost[g])
            if sub is not None:return (g,)+sub
        return None
    def verify(left,k,i):
        # Residual facts and all branches re-derived with sets.
        if log[i] is None:
            assert len(left)<k or k==0 and left or sum(w[x] for x in left)>2*k
            return
        x,children = log[i]
        assert x in left
        required = {g for g in allgroups if g>>x&1 and not g&~mask(left)
                    and sum(w[y] for y in left if not g>>y&1)<=2*(k-1)}
        assert required=={g for g,j in children}
        for g,j in children:verify(left-set(members(g)),k-1,j)
    try:out = visit(initial,k,2*k-sum(w))
    except TimeoutError:return None,dict(cap=True,nodes=len(log))
    if out is None:verify(set(range(size)),k,0)
    else:
        assert len(out)==k and set(out)<=allgroups
        assert sorted(it.chain.from_iterable(map(members,out)))==list(range(size))
    return out,dict(pass_cover=out is not None,nodes=len(log))

def control():
    from main import partitions
    rand = rng('weighted')
    st = Counter()
    for i in range(72):
        n = 4+i%5
        w = [rand.randrange(3) for _ in range(n)]
        legal = {g for g in range(1,1<<n) if pop(g)==1 or
                 rand.random()<0.4 and sum(w[x] for x in members(g))<=2}
        sizes = {len(p) for p in partitions(n) if set(p)<=legal}
        for a in range(1,n+1):
            v,rec = solve(legal,w,a)
            assert rec['pass_cover']==(a in sizes)
            st[str(bool(v))]+=1
    return st
