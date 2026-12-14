"""Exact thresholds on clipped panel prefixes. Keep covers in memory only."""
from common import (core,eyes,save,FRAMES,perf_counter,Random,pack,line,
                    build,run,CAP,combinations,Counter,partitions)
from origins import scan,members
from covers import cover,price,size
from threshold import construct
from tight import branch
from price import lp
from validate import probes
from functools import lru_cache


def primary(n,f):
    front,wire=pack(*f)
    head,raw=run(line([n]+front+[CAP]+wire),'prefix')
    capped,nodes,prunes,mass,empty,*sizes=map(int,head.split())
    z=set(map(int,raw.split()))
    assert not capped and mass==1<<n and empty==1 and sum(sizes)==len(z)
    return z,nodes


def trial(n,rows,p,labels):
    pos={x:i for i,x in enumerate(labels)}
    reduced=([[pos[x] for x in r] for r in rows],pos.get(p))
    q=len(labels)
    a,z=scan(0,q,reduced,1,q)
    assert not a['capped']
    return set(z),a['nodes']


def tiny():
    rng=Random(734)
    d=Counter()
    for trial_id in range(60):
        n=3+trial_id%5
        choices=rng.sample(range(n),rng.randrange(1,n))
        p=rng.choice([None,rng.randrange(n)])
        rows=[[rng.choice(choices) for _ in range(rng.randrange(6))] for j in range(3)]
        labels=sorted(set(x for r in rows for x in r)|({p} if p is not None else set()))
        if not labels:
            labels=[0]
        legal,_=primary(n,(rows,p))
        minimal,_=trial(n,rows,p,labels)
        for g in range(1,1<<n):
            active=core.mask(i for i,x in enumerate(labels) if g>>x&1)
            assert (g in legal)==(not active or active in minimal)
            d['subsets']+=1
        exact={len(a) for a in partitions(n) if all(core.mask(g) in legal for g in a)}
        sizes={len(a) for a in partitions(len(labels)) if all(core.mask(g) in minimal for g in a)}
        assert exact=={k+j for k in sizes for j in range(n-len(labels)+1)}
        d['packets']+=1
    return d


@lru_cache(None)
def prepare(t):
    # The independent c1 calculation includes 66 even if it is absent
    # after c3. Retain it in c3 as an active but possibly unused slot.
    rows=eyes()
    x=([r[3:3+t] for r in rows],5)
    y=([r[1:3+t] for r in rows],None)
    labels=sorted({x for r in y[0] for x in r})
    n=len(labels)
    z,i=trial(83,*x,labels)
    pos={x:n-1-j for j,x in enumerate(labels)}
    w,j=primary(n,([[pos[x] for x in r] for r in y[0]],None))
    assert z=={core.mask(n-1-b for b in members(g)) for g in w}
    info,slack,v=lp(n,z)
    a=dict(active=n,candidates=len(z),sizes=Counter(map(size,z)),
           nodes=[i,j],dual_bound=info['floor'],dual_value=info['total'])
    print(t,a,flush=True)
    return labels,z,(x,y),a,info,slack


def decide(t,q):
    labels,z,frames,a,info,slack=prepare(t)
    n=len(labels)
    if q==82:
        q_possible=n<83 or any(size(g)>1 for g in z)
        return q_possible,dict(nonsingleton=q_possible)
    if q<info['floor']:
        return False,dict(price=True)
    calls=0
    for target in range(min(q,n),max(info['floor'],q-83+n)-1,-1):
        steps,chosen=construct(z,target,n,cap=300)
        calls+=steps
        if chosen is None:
            allowed=info['total']-(n-target)*info['denom']
            reduced={g for g,v in slack.items() if v<=allowed}
            a1,i,chosen=branch(reduced,slack,allowed,target,n,cap=50000)
            calls+=i
            if not a1:
                a2,j,_=cover(reduced,n,target,cap=50000)
                calls+=j
                assert a1 is False and a2 is False and calls<=core.CAP
                continue
        pools=[tuple(labels[i] for i in members(g)) for g in chosen]
        unused=sorted(set(range(83))-set(labels))
        pad=q-target
        pools[0]=tuple(sorted(pools[0]+tuple(unused[pad:])))
        pools.extend((x,) for x in unused[:pad])
        assert len(pools)==q and sorted(i for g in pools for i in g)==list(range(83))
        for f in frames:
            tests=probes(83,f,core.S,pools)
            assert all(t[0] for t in tests.values())
        assert calls<=core.CAP
        return True,dict(calls=calls,sizes=Counter(map(len,pools)))
    return False,dict(calls=calls)


def main():
    start=perf_counter()
    d=dict(tiny=tiny(),thresholds={},points={})
    print(d,flush=True)
    for q in (27,30,37,82):
        lo,hi=0,134
        while hi-lo>1:
            t=(hi+lo)//2
            yes,details=decide(t,q)
            d['points'].setdefault(str(t),prepare(t)[3])[str(q)]=dict(result=yes,**details)
            if yes:
                lo=t
            else:
                hi=t
        for t in (lo,hi):
            if str(q) not in d['points'].get(str(t),{}):
                yes,details=decide(t,q)
                d['points'].setdefault(str(t),prepare(t)[3])[str(q)]=dict(result=yes,**details)
            assert d['points'][str(t)][str(q)]['result']==(t==lo)
        print('threshold',q,hi,flush=True)
        d['thresholds'][str(q)]=hi
        d['seconds']=round(perf_counter()-start,6)
        save('prefix',d)


if __name__=='__main__':
    build('prefix')
    main()
