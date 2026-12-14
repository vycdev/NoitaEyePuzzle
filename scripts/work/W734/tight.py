"""Exact integer checks after the independently validated price inequalities."""
from price import (lp,scan,cover,size,members,core,verify,eyes,save,FRAMES,Counter,
                   perf_counter,Random)
from covers import construct
from functools import lru_cache


def branch(legal,slack,budget,q,n,cap=core.CAP):
    # Iterate in reverse bit order, keeping lists of live rows as bitsets.
    groups=sorted(legal,key=lambda g:(slack[g],-size(g),-g))
    incident=[sum(1<<j for j,g in enumerate(groups) if g>>i&1) for i in range(n)]
    conflicts=[sum(1<<i for i,h in enumerate(groups) if g&h) for g in groups]
    tries=0
    class Limit(Exception):
        pass
    @lru_cache(None)
    def search(free,k,remaining,available):
        nonlocal tries
        if tries==cap:
            raise Limit
        tries+=1
        if not free or not k:
            return () if not free and not k and not remaining else None
        col=min((incident[i]&available for i in reversed(members(free))),key=size)
        while col:
            b=col&-col
            col-=b
            j=b.bit_length()-1
            g=groups[j]
            if slack[g]>remaining:
                break
            tail=search(free^g,k-1,remaining-slack[g],available&~conflicts[j])
            if tail is not None:
                return tail+(g,)
        return None
    try:
        witness=search((1<<n)-1,q,budget,(1<<len(groups))-1)
    except Limit:
        return None,tries,None
    return witness is not None,tries,witness


def truth():
    rng=Random(734)
    d=Counter()
    for n in range(2,9):
        for trial in range(32):
            legal={i for i in range(1,1<<n) if rng.random()<trial/64}
            legal.update(1<<i for i in range(n))
            info,slack,v=lp(n,legal)
            for q in range(1,n+1):
                valid=cover(legal,n,q)[0]
                budget=info['total']-(n-q)*info['denom']
                reduced={g for g in legal if slack[g]<=budget}
                if budget>=0:
                    assert valid==branch(reduced,slack,budget,q,n)[0]==cover(reduced,n,q)[0]
                else:
                    assert not valid
                d['yes' if valid else 'no']+=1
    return d


def check(f,z,chosen,q):
    assert q==len(chosen)
    assert sorted(x for g in chosen for x in members(g))==list(range(83))
    trial=verify(f,chosen)
    assert [z[g] for g in chosen]==trial
    return dict(sizes=Counter(map(size,chosen)),origins=Counter(trial),projections=q*511)


def floors():
    start=perf_counter()
    data=dict(tiny=truth())
    for c in FRAMES:
        f=core.frame(eyes(),c)
        r,z=scan(0,83,f,4,83)
        assert not r['capped']
        data[str(c)]=entry={}
        for d in (1,2,3,4):
            legal={g for g,k in z.items() if k<=d}
            info,slack,v=lp(83,legal)
            q=info['floor']
            budget=info['total']-(83-q)*info['denom']
            reduced={g for g in legal if slack[g]<=budget}
            a=dict(q=q,budget=budget,remaining=len(reduced))
            if info['fractional']==0:
                chosen=[g for g,u in v.items() if u>.5]
                a.update(result=True,nodes=[0,0])
            else:
                x,i,chosen=branch(reduced,slack,budget,q,83)
                y,j,_=cover(reduced,83,q)
                assert x==y
                a.update(result=x,nodes=[i,j])
            if a['result']:
                a.update(check(f,z,chosen,q))
            entry[str(d)]=a
            print(c,d,a,flush=True)
        save('tight',data)
    data['seconds']=round(perf_counter()-start,6)
    save('tight',data)


if __name__=='__main__':
    floors()
