"""Compare complete sets of order ranks for both shifted intersections."""
from delay import scan,joint,permutations
from common import (core,eyes,save,FRAMES,perf_counter,Random,pack,line,
                    build,run,CAP,combinations,Counter,plants,MASK)
from origins import members
from covers import size


def solve(n,f,detail=False):
    front,wire=pack(*f)
    stats,edges=scan(0,n,f,n if n<83 else 57)
    assert not stats['limited']
    args=[(g,a) for g,a in edges.items() if size(g)>1]
    command=line([n]+front+[len(args),int(detail)]+wire)
    command+=''.join(line([g&MASK,g>>64,*a]) for g,a in args)
    raw=run(command,'overlap')
    tail=raw.pop().split()
    assert tail[0]=='end'
    d=dict(zip(['frontier','pair_nodes','pair_orders','max_savings','max_excess','excess_ge9',
                'max_twice','max_twelfths','max_combined','above_four'],
               map(int,tail[1:])))
    z={}
    fixed=[Counter(),Counter()]
    pairs=Counter()
    for s in raw:
        g,count,asc,desc,*ranks=map(int,s.split())
        z[g]=ranks
        pairs[size(g)]+=count
        if asc:
            fixed[0][size(g)]+=1
        if desc:
            fixed[1][size(g)]+=1
    d.update(pools=Counter(map(size,z)),order_pool_combinations=pairs,forward_reverse=fixed)
    return d,z


def validate():
    rng=Random(734)
    d=Counter()
    for case in range(32):
        m=2+case%4
        n=3+case%3
        p=None if case%2 else rng.randrange(n)
        lines=[]
        for i in range(m):
            r=[]
            for _ in range(rng.randrange(9)):
                x=rng.randrange(n)
                if x==(r[-1] if r else p):
                    x=(x+1)%n
                r.append(x)
            lines.append(r)
        f=lines,p
        _,z=solve(n,f,True)
        for g in range(1,1<<n):
            if size(g)==1:
                continue
            hits=[]
            for rank,order in enumerate(permutations(range(m))):
                if joint(members(g),f,order):
                    hits.append(rank)
                d['checks']+=1
            assert hits==z.get(g,[])
            d['feasible']+=len(hits)
    return d


def union(f,z):
    from price import lp
    from threshold import construct
    from tight import branch
    from covers import cover
    legal=set(z)|{1<<i for i in range(83)}
    info,slack,v=lp(83,legal)
    d=dict(bound=info)
    for q in core.TARGETS:
        if q<info['floor']:
            d[str(q)]=dict(result=False)
            continue
        calls,witness=construct(legal,q)
        if witness is None:
            rem=info['total']-(83-q)*info['denom']
            reduced={g for g in legal if slack[g]<=rem}
            a,i,witness=branch(reduced,slack,rem,q,83,cap=900000)
            b,j,_=cover(reduced,83,q,cap=900000)
            calls+=i+j
            assert a==b
            if witness is None:
                d[str(q)]=dict(result=a,nodes=calls)
                continue
        assert len(witness)==q and sorted(x for g in witness for x in members(g))==list(range(83))
        from itertools import islice
        for g in witness:
            rank=z[g][0] if size(g)>1 else 0
            order=next(islice(permutations(range(9)),rank,rank+1))
            assert joint(members(g),f,order)
        d[str(q)]=dict(result=True,nodes=calls,sizes=Counter(map(size,witness)))
    return d


def main():
    start=perf_counter()
    d=dict(tiny=validate())
    print(d,flush=True)
    for c in FRAMES:
        t=perf_counter()
        a,z=solve(83,core.frame(eyes(),c))
        a['seconds']=round(perf_counter()-t,6)
        d[str(c)]=a
        print(c,a,flush=True)
        a['independent_orders']=union(core.frame(eyes(),c),z)
        print(c,{k:v for k,v in a['independent_orders'].items() if k!='bound'},flush=True)
        d['seconds']=round(perf_counter()-start,6)
        save('overlap',d)


if __name__=='__main__':
    build('overlap')
    main()
