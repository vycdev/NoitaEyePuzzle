"""Large planted projections for all sizes. Does not read the eye transcriptions."""
from random import Random
from collections import Counter
from time import perf_counter
from core import (decks,draws,to_slots,intervals,Projection,boundaries,reverse_check,
                  save,TEMP)
from controls import corpus
from recheck import compile_local
from origins import origins,possible
from mixed import scheduled
from weights import audit,explicit
from carry import oracle,task,run
from relax import direct


def wire(rng,groups,b,state,types,off,skip,sources,p,law):
    init=[(min(g) if off else 0) for g in groups]
    streams=[None]*len(groups)
    rows=[]
    for src in sources:
        for i,g in enumerate(groups):
            if law=='origins':
                if streams[i] is None or rng.randrange(3):
                    streams[i]=draws(rng.choice(sorted(origins(state,g,types))))
            elif (streams[i] is None or law=='reset' or (law=='mixed' and rng.randrange(2))):
                streams[i]=draws(state,init[i])
        last=p
        row=[]
        for t in src:
            if len(groups[t])==1 and last==b[groups[t][0]]:
                t=1-t
            seq=[b[j] for j in groups[t] if b[j]!=last]
            assert seq
            idx=0 if skip and len(seq)==1 else streams[t](len(seq))
            last=seq[idx]
            row.append(last)
        rows.append(row)
    return to_slots((rows,p),b)


def test(exes):
    rng=Random(704)
    series=decks()
    stats=Counter()
    calls=Counter()
    for lang in (0,1):
        alpha,text=corpus(lang)
        for k in range(1,84):
            stop=(9,82)[(k+lang)%2]
            types=1 if stop==9 else 2
            b,state=series[stop]
            p=5 if (k//2+lang)%2 else None
            off=(k//4+lang)%2
            skip=(k//8+lang)%2
            slots=list(range(83))
            scattered=(k+lang)%2==1
            if scattered:
                rng.shuffle(slots)
            groups=[tuple(sorted(slots[:k]))]
            if k<83:
                groups.append(tuple(sorted(slots[k:])))
            sources=[]
            for n in (99,103,118,102,137,124,119,120,114):
                length=n-(1 if p is None else 3)
                a=rng.randrange(len(text)-length)
                sources.append([int(k<83 and x not in 'AEIOUYÅÄÖ') for x in text[a:a+length]])
            for law in ('reset','carry','mixed','origins'):
                rows,prev=wire(rng,groups,b,state,types,off,skip,sources,p,law)
                stats[law]+=1
                stats['unseen']+=83-len(set().union(*map(set,rows)))
                stats['events']+=sum(map(len,rows))
                if law=='reset':
                    q=task(83,rows,prev,state,off,skip,k,k)
                    u,v=[run([exes[name],'reset'],[q])[0] for name in ('carry','origins')]
                    assert not u[1] and not v[1] and u[3]==v[3]>0,(k,u,v)
                    calls['reset']+=u[2]+v[2]
                    proj=Projection(83,(rows,prev),state)
                    for g in groups:
                        assert proj.check(g,off,skip)<0
                        assert direct(g,rows,prev,skip and len(g)==2)
                    if not scattered:
                        allowed=[]
                        for g in intervals(83):
                            if proj.check(g,off,skip)<0:
                                assert all(oracle(g,[r],prev,state,off,skip) for r in rows)
                                allowed.append(g)
                        assert boundaries(83,allowed)>>len(groups)&1
                        assert reverse_check(83,allowed)(83,len(groups))
                        stats['interval_packets']+=1
                elif law=='origins':
                    assert all(possible(g,rows,prev,state,types,skip) for g in groups)
                    q=task(83,rows,prev,state,types,skip,k,k)
                    u,v=[run(exe,[q])[0] for exe in ([exes['carry'],'origins'],exes['origins'])]
                    assert not u[1] and not v[1] and u[3]==v[3]>0,(k,u,v)
                    calls['origins']+=u[2]+v[2]
                else:
                    for g in groups:
                        if law=='carry':
                            assert oracle(g,rows,prev,state,off,skip)
                        else:
                            assert scheduled(g,rows,prev,state,off,skip)
                    q=task(83,rows,prev,state,off,skip,k,k)
                    carry=run(exes['carry'],[q])[0]
                    union=run([exes['carry'],'mixed'],[q])[0]
                    second=run([exes['origins'],'mixed'],[q])[0]
                    assert not second[1] and union[3]==second[3]
                    calls[law]+=second[2]
                    _,cap,visited,fail,hit,raw=audit(exes['weights'],[q])[0]
                    assert not (cap or carry[1] or union[1]),(k,cap,carry,union)
                    assert raw==carry[3] and raw<=union[3]<=hit<=256*union[3]
                    assert (raw if law=='carry' else union[3])>0
                    if k==83:
                        assert hit==explicit(groups[0],rows,prev,state,off,skip)
                    calls[law]+=visited+carry[2]+union[2]
            if k%20==0:
                print(lang,k,stats['events'],flush=True)
    return dict(checks=stats,nodes=calls)


if __name__=='__main__':
    exes={k:compile_local(k) for k in ('carry','origins','weights')}
    start=perf_counter()
    res=test(exes)
    res['seconds']=perf_counter()-start
    print(res)
    save('wide.json',res)
