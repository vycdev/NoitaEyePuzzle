"""Exact disjoint-cover decisions and independently checked inequalities for A."""
from common import core,eyes,FRAMES,save,Counter,request,run,perf_counter,Random,partitions
from origins import scan,members
from functools import lru_cache


def size(x):
    return bin(x).count('1')


def price(legal,n):
    # At baseline two, every g needs at least |g|-2 marked cards.
    need={g:size(g)-2 for g in legal if size(g)>2}
    marked=0
    while need:
        counts=Counter(x for g in need for x in members(g&~marked))
        x=max(counts,key=counts.get)
        marked|=1<<x
        need={g:k-((g>>x)&1) for g,k in need.items() if k>((g>>x)&1)}
    assert all(len([x for x in members(g) if not (marked>>x&1)])<=2 for g in legal)
    return (n-size(marked)+1)//2,size(marked)


def cover(legal,n,q,cap=core.CAP):
    cols=[[] for i in range(n)]
    for g in legal:
        for i in members(g):
            cols[i].append(g)
    calls=0
    class Limit(Exception):
        pass
    @lru_cache(None)
    def search(left,k):
        nonlocal calls
        if calls==cap:
            raise Limit
        calls+=1
        L=size(left)
        if not k:
            return () if not left else None
        if L<k:
            return None
        if k==1:
            return (left,) if left in legal else None
        options={i:[g for g in cols[i] if left&g==g and size(g)<=L-k+1]
                 for i in members(left)}
        x=min(options,key=lambda i:len(options[i]))
        if not options[x]:
            return None
        top=sorted((max(map(size,v),default=0) for v in options.values()),reverse=True)
        if sum(top[:k])<L:
            return None
        # Prefer large pools of hard-to-place cards. Switch to singles
        # when only a few mergers are still needed.
        def order(g):
            return (-min(size(g),(L+k-1)//k+int(L>=3*k)),
                    -sum(1/len(options[i]) for i in members(g)),g)
        for g in sorted(options[x],key=order):
            tail=search(left^g,k-1)
            if tail is not None:
                return tail+(g,)
        return None
    try:
        witness=search((1<<n)-1,q)
    except Limit:
        return None,calls,None
    if witness is not None:
        assert len(witness)==q and sum(size(g) for g in witness)==n
        union=0
        for g in witness:
            assert g in legal and g&union==0
            union|=g
        assert union==(1<<n)-1
    return witness is not None,calls,witness


def construct(legal,n,q,cap=1_000_000):
    rng=Random(734)
    large=sorted(g for g in legal if size(g)>2)
    pairs=[set() for _ in range(n)]
    for g in legal:
        if size(g)==2:
            i,j=members(g)
            pairs[i].add(j)
            pairs[j].add(i)
    assert all(1<<i in legal for i in range(n))
    nodes=0
    # Draw a matching of large pools. Short restarts keep a bad early
    # choice from exhausting the budget on the much easier pair problem.
    def pair(left,k,end):
        nonlocal nodes
        if nodes>=end:
            return None
        nodes+=1
        if len(left)>2*k or len(left)<k:
            return None
        if len(left)==k:
            return [1<<i for i in left]
        adj={i:pairs[i]&left for i in left}
        i=min(left,key=lambda x:len(adj[x]))
        for j in sorted(adj[i],key=lambda x:len(adj[x])):
            tail=pair(left-{i,j},k-1,end)
            if tail is not None:
                return [(1<<i)|(1<<j)]+tail
        if len(left)<2*k:
            tail=pair(left-{i},k-1,end)
            if tail is not None:
                return [1<<i]+tail
        return None

    freq=Counter((size(g),x) for g in large for x in members(g))
    cost={g:sum(freq[size(g),x] for x in members(g)) for g in large}
    while nodes<cap:
        nodes+=1
        left=(1<<n)-1
        chosen=[]
        bias=rng.random()*2
        order=sorted(large,key=lambda g:(-size(g),rng.random()*cost[g]**bias))
        for g in order:
            if size(left)<=2*(q-len(chosen)) or nodes==cap:
                break
            if left&g==g and size(left)-size(g)>=q-len(chosen)-1:
                nodes+=1
                chosen.append(g)
                left^=g
        tail=pair(set(members(left)),q-len(chosen),min(nodes+80,cap))
        if tail is not None:
            out=chosen+tail
            assert len(out)==q and all(g in legal for g in out)
            assert sorted(x for g in out for x in members(g))==list(range(n))
            return True,nodes,out
    return None,nodes,None


def verify(f,groups):
    # Direct nine-panel product intersections on every nonempty panel subset.
    rows,p=f
    pools=list(map(members,groups))
    queries=''.join(request(4,83,([rows[i] for i in members(mask)],p),core.S,groups=pools)
                    for mask in range(1,512))
    raw=iter(run(queries))
    allowed=[[] for g in groups]
    for mask in range(1,512):
        for a in allowed:
            if next(raw).startswith('1 '):
                a.append(mask)
    def minimum(a):
        @lru_cache(None)
        def best(left):
            if not left:
                return 0
            return 1+min(best(left^m) for m in a if m&-left and m&left==m)
        return best(511)
    return [minimum(a) for a in allowed]


def tiny():
    rng=Random(734)
    d=Counter()
    for n in range(2,8):
        parts=[[core.mask(g) for g in part] for part in partitions(n)]
        for trial in range(48):
            legal={i for i in range(1,1<<n) if rng.random()<trial/48}
            floor,_=price(legal,n)
            good={len(p) for p in parts if all(g in legal for g in p)}
            for q in range(1,n+1):
                solution,calls,_=cover(legal,n,q)
                assert solution==(q in good) and (not solution or q>=floor)
                d['yes' if solution else 'no']+=1
            d['partitions']+=len(parts)
            legal.update(1<<i for i in range(n))
            q=rng.randrange(1,n+1)
            result,_,_=construct(legal,n,q,cap=40)
            if result:
                assert cover(legal,n,q)[0] is True
                d['constructive']+=1
    assert cover({1,2,4,8},4,4,cap=1)==(None,1,None)
    return d


def solve(f,legal):
    data={}
    for d in (1,2,3,4):
        z={g for g,b in legal.items() if b<=d}
        floor,marked=price(z,83)
        summary=dict(marked=marked,floor=max(floor,(82+max(map(size,z)))//max(map(size,z))))
        # For a pure singleton menu the count is immediate.
        for q in core.TARGETS:
            if d==4:
                summary[str(q)]=dict(result=None,separate="tight.json and threshold.json")
            elif summary['floor']>q:
                summary[str(q)]=dict(result=False,nodes=0)
            elif any(data[str(t)][str(q)]['result'] for t in range(1,d)):
                summary[str(q)]=dict(result=True,by_inclusion=True)
            else:
                found,nodes,covering=construct(z,83,q)
                a=dict(result=found if found else None,nodes=nodes)
                if found:
                    counts=verify(f,covering)
                    assert counts==[legal[g] for g in covering] and max(counts)<=d
                    a['sizes']=Counter(map(size,covering))
                    a['origins']=Counter(counts)
                    a['projections']=q*511
                summary[str(q)]=a
        print(d,summary,flush=True)
        data[str(d)]=summary
    return data


if __name__=='__main__':
    start=perf_counter()
    d=dict(tiny=tiny())
    rows=eyes()
    sets=[]
    for c in FRAMES:
        f=core.frame(rows,c)
        a,z=scan(0,83,f,4,57)
        b,w=scan(1,83,f,4,57)
        assert not a['capped'] and not b['capped'] and z==w
        sets.append(z)
        d[str(c)]=solve(f,z)
        save('covers',d)
    d['frame_maps_equal']=sets[0]==sets[1]
    d['seconds']=round(perf_counter()-start,6)
    save('covers',d)
