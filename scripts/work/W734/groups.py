"""Price certificates per partition and constructive checks for the next depth."""
from shared import (scan,core,eyes,save,perf_counter,splits,verify_split,construct,
                    members,price,size,Counter,line,run)
from math import ceil
from common import digest
from functools import lru_cache


@lru_cache(None)
def variables(g):
    return line([size(g),*members(g)])


def lower(items,target):
    # Simpler integer prices first. Pair count after removing a hitting set,
    # then fractional dual certificates for any cases still in contention.
    records={}
    pending=[]
    for k,z in items:
        floor,marked=price(z,83)
        possible=set(x for g in z if size(g)>1 for x in members(g))
        floor=max(floor,83-len(possible)+bool(possible))
        if floor>target:
            records[k]=(floor,None)
        else:
            pending.append((k,z))
    for j in range(0,len(pending),256):
        block=pending[j:j+256]
        raw=[]
        for k,z in block:
            gs=[1<<i for i in range(83)]+sorted(g for g in z if g&(g-1))
            raw.append(line([83,len(gs)])+''.join(variables(g) for g in gs))
        replies=iter(run(''.join(raw),'price'))
        for k,z in block:
            piv=int(next(replies))
            assert piv<5000
            den=10**6
            prices=[max(0,ceil(float(x)*den-1e-6)) for x in next(replies).split()]
            next(replies)
            assert len(prices)==83
            for g in z:
                slack=sum(prices[i] for i in members(g))-den*(size(g)-1)
                if slack<0:
                    prices[members(g)[0]]-=slack
            assert all(sum(prices[i] for i in members(g))>=den*(size(g)-1) for g in z)
            records[k]=(83-sum(prices)//den,prices)
    return records


def verify(f,parts,z,q,which):
    t=perf_counter()
    attempts=0
    best=None
    for key in which:
        calls,witness=construct(z[key],q,cap=min(1000,2_000_000-attempts))
        attempts+=calls
        if witness is not None:
            assert len(witness)==q
            assert sorted(x for g in witness for x in members(g))==list(range(83))
            for c in (1,3):
                assert all(verify_split(core.frame(eyes(),c),parts[key],witness))
            best=dict(sizes=Counter(map(size,witness)),block_sizes=sorted(map(len,parts[key])))
            break
        if attempts>=2_000_000:
            break
    return dict(calls=attempts,seconds=round(perf_counter()-t,6),witness_stats=best)


def summarize(z,parts,depth,targets):
    keys=[key for key,part in parts.items() if len(part)==depth]
    certs=lower([(key,z[key]) for key in keys],max(targets))
    bounds=Counter(floor for floor,_ in certs.values())
    data=dict(splits=len(keys),min_bound=min(bounds),
              passed={q:sum(b for a,b in bounds.items() if a<=q) for q in targets},
              prices=sum(item[1] is not None for item in certs.values()))
    print(depth,data,flush=True)
    return data,certs


def main():
    start=perf_counter()
    f=core.frame(eyes(),3)
    d={}
    stats,z=scan(83,f,3,5,57)
    assert not stats['capped']
    parts=splits(9,3,5)
    for t in (3,4,5):
        targets=[37] if t==3 else [30,37] if t==4 else [27,30,37]
        data,certs=summarize(z,parts,t,targets)
        data['bounds_digest']=digest([certs[k][0] for k in sorted(certs)])
        d[str(t)]=data
        save('groups',d)
        for q in targets:
            keys=sorted((k for k,(b,y) in certs.items() if b<=q),
                        key=lambda k:(certs[k][0],-len(z[k]),k))
            if keys:
                a=verify(f,parts,z,q,keys)
                print(t,q,a,flush=True)
                data[str(q)]=a
                save('groups',d)
    d['seconds']=round(perf_counter()-start,6)
    save('groups',d)


if __name__=='__main__':
    main()
