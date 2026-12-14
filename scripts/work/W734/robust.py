"""Robustness of common first proposals. Structural costs only."""
from common import core,eyes,save,FRAMES,perf_counter,Random,partitions,Counter
from certificate import order
from origins import members
from itertools import permutations,combinations
from functools import lru_cache


def costs(rows,n):
    # Score every adjacency by direct first-event order. Mark all unused
    # symbols as later than every observed one.
    a=[[0]*n for _ in range(n)]
    for r in rows:
        unseen=set(range(n))
        for x in r:
            if x not in unseen:
                continue
            unseen.remove(x)
            for y in unseen:
                a[y][x]+=1
    for i in range(n):
        a[i][i]=10000
    return a


def hungarian(cost,q):
    # Add q dummy rows and columns. Forbid dummy-dummy and real self edges.
    n=len(cost)
    a=[r+[0]*q for r in cost]+[[0]*n+[10000]*q for _ in range(q)]
    N=n+q
    u=[0]*(N+1)
    v=u[:]
    p=u[:]
    for i in range(1,N+1):
        p[0]=i
        j=0
        dist=[10**9]*(N+1)
        prev=[0]*(N+1)
        used=set()
        while p[j]:
            used.add(j)
            x=p[j]
            for k in range(1,N+1):
                if k in used:
                    continue
                z=a[x-1][k-1]-u[x]-v[k]
                if z<dist[k]:
                    dist[k]=z
                    prev[k]=j
            delta,y=min((dist[k],k) for k in range(1,N+1) if k not in used)
            for k in range(N+1):
                if k in used:
                    u[p[k]]+=delta
                    v[k]-=delta
                else:
                    dist[k]-=delta
            j=y
        while j:
            p[j]=p[prev[j]]
            j=prev[j]
    assert sorted(p[1:])==list(range(1,N+1))
    value=sum(a[p[j]-1][j-1] for j in range(1,N+1))
    assert value<10000 and sum(p[j]<=n for j in range(1,n+1))==n-q
    assert sum(u[1:])+sum(v[1:])==value
    assert all(u[i+1]+v[j+1]<=a[i][j] for i in range(N) for j in range(N))
    return value


def augment(cost,need):
    # Rectangular cardinality matching, no dummy links and no potentials.
    n=len(cost)
    l,r={},{}
    inf=10**7
    value=0
    for _ in range(need):
        dl=[inf if i in l else 0 for i in range(n)]
        dr=[inf]*n
        src={}
        for step in range(n+1):
            changed=False
            for i in range(n):
                if dl[i]==inf:
                    continue
                for j in range(n):
                    if i!=j and dl[i]+cost[i][j]<dr[j]:
                        dr[j]=dl[i]+cost[i][j]
                        src[j]=i
            for j,i in r.items():
                z=dr[j]-cost[i][j]
                if z<dl[i]:
                    dl[i]=z
                    changed=True
            if not changed:
                break
        assert not changed
        d,j=min((dr[j],j) for j in range(n) if j not in r)
        value+=d
        while True:
            i=src[j]
            old=l.get(i)
            l[i]=j
            r[j]=i
            if old is None:
                break
            j=old
        assert value==sum(cost[i][j] for i,j in l.items())
    return value


def tiny():
    rng=Random(734)
    d=Counter()
    for trial in range(60):
        n=2+trial%5
        rows=[[rng.randrange(n) for _ in range(rng.randrange(9))] for j in range(4)]
        cost=costs(rows,n)
        for q in range(1,n+1):
            bound=hungarian(cost,q)
            exact=min(sum(cost[i][j] for i,j in zip(ls,rs))
                      for ls in combinations(range(n),n-q)
                      for rs in permutations(range(n),n-q))
            assert bound==exact==augment(cost,n-q)
            d['matchings']+=1
        # Independently enumerate orders for a single pool. A proposal
        # bypasses an unseen x when any later card was observed before x.
        for pi in permutations(range(n)):
            bypass=0
            for r in rows:
                first=list(dict.fromkeys(r))
                seen=set()
                for x in first:
                    for y in pi[:pi.index(x)]:
                        if y not in seen:
                            bypass+=1
                            seen.add(y)
                    seen.add(x)
            assert bypass>=sum(cost[i][j] for i,j in zip(pi,pi[1:]))
            d['orders']+=1
    return d


def pack_bounds(widths,q,k):
    score={s:max(0,(w-q+k-1)//k) for s,w in widths.items()}
    @lru_cache(None)
    def best(s):
        if not s:
            return 0
        h=s&-s
        t=s^h
        ans=score[s]
        while t:
            ans=max(ans,score[t]+best(s^t))
            t=(t-1)&(s^h)
        return ans
    a=best(511)
    b=max(sum(score[core.mask(g)] for g in part) for part in partitions(9))
    assert a==b
    return a


def frame(rows):
    widths={}
    for s in range(1,512):
        group=[rows[i] for i in members(s)]
        widths[s]=order(group)[0]
    cost=costs(rows,83)
    stats={}
    for q in core.TARGETS:
        b=hungarian(cost,q)
        assert b==augment(cost,83-q)
        stats[str(q)]=dict(match=b,subset_exception=pack_bounds(widths,q,1),
            subset_edits=pack_bounds(widths,q,2),excluded=Counter(
                len(members(s)) for s,w in widths.items() if w>q))
    return dict(range={m:[min(bucket),max(bucket)] for m in range(1,10)
                       for bucket in [[w for s,w in widths.items() if len(members(s))==m]]},
                limits=stats)


if __name__=='__main__':
    start=perf_counter()
    d=dict(tiny=tiny())
    print(d,flush=True)
    for c in FRAMES:
        a=frame([r[c-int(c==3):] for r in eyes()])
        print(c,a,flush=True)
        d[str(c)]=a
        d['seconds']=round(perf_counter()-start,6)
        save('robust',d)
