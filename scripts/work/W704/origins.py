"""Variable local restarts. Endpoint DP independent of both subset searches."""
from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter
from carry import oracle,task,run
from controls import plants
from core import draws,frame,from_csv,decks,save,to_slots,P,G
from recheck import compile_local


def origins(state,g,types):
    return {state*pow(G,start+extra,P)%P for start in {0,min(g)} for extra in range(types)}


def possible(g,rows,p,state,types,skip):
    # A complete run is a partition of the panel list into segments.
    # Within each segment one common initial state must replay every visit.
    starts=origins(state,g,types)
    reach=[True]
    for j in range(1,len(rows)+1):
        reach.append(any(reach[i] and any(oracle(g,rows[i:j],p,s,False,skip) for s in starts)
                         for i in range(j-1,-1,-1)))
    return reach[-1]


def verify(exes):
    rng=Random(704)
    inputs=[]
    refs=[]
    exact=0
    for _ in range(64):
        n=rng.randrange(2,9)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(9))]
              for _ in range(rng.randrange(1,6))]
        p=rng.choice([None,rng.randrange(n)])
        state=rng.randrange(1,P)
        for types in (1,2):
            for skip in (0,1):
                inputs.append(task(n,rows,p,state,types,skip,1,n))
                for k in range(1,n+1):
                    cnt=sum(possible(g,rows,p,state,types,skip) for g in combinations(range(n),k))
                    refs.append((k,cnt))
                exact+=(1<<n)-1
    for exe in exes:
        got=run(exe,inputs)
        assert len(got)==len(refs)
        assert all(not cap and (k,v)==ref for (k,cap,nodes,v),ref in zip(got,refs))
    full=[]
    lower=[]
    for b,state,c,off,skip,mixed,groups,sources,prev,lang,stop in plants(rng):
        types=1 if stop==9 else 2
        if stop==83:
            state=decks()[82][1]
        rows=[]
        streams=[None]*len(groups)
        for src in sources:
            for i,g in enumerate(groups):
                if not streams[i] or rng.randrange(3):
                    streams[i]=draws(rng.choice(sorted(origins(state,g,types))))
            out=[]
            last=prev
            for i in src:
                avail=[b[t] for t in groups[i] if b[t]!=last]
                last=avail[0 if skip and len(avail)==1 else streams[i](len(avail))]
                out.append(last)
            rows.append(out)
        rows,p=to_slots((rows,prev),b)
        assert all(possible(g,rows,p,state,types,skip) for g in groups)
        full.append(task(83,rows,p,state,types,skip,2,4))
        lower.extend(Counter(map(len,groups))[k] for k in (2,3,4))
    a,b=[run(exe,full) for exe in exes]
    assert len(a)==len(b)==len(lower)
    for x,y,minimum in zip(a,b,lower):
        assert not x[1] and not y[1] and x[3]==y[3]>=minimum
    return dict(packets=len(inputs),subsets=exact,plants=len(full),planted_groups=sum(lower))


if __name__=='__main__':
    exes=([compile_local('carry'),'origins'],compile_local('origins'))
    t=perf_counter()
    res={'tests':verify(exes),'cases':[]}
    print(res,perf_counter()-t,flush=True)
    for stop in (9,82):
        b,state=decks()[stop]
        types=1 if stop==9 else 2
        for c in (1,3):
            rows,p=to_slots(frame(from_csv(),c),b)
            for skip in (0,1):
                req=task(83,rows,p,state,types,skip,2,2 if skip else 83)
                a,bis=[run(exe,[req]) for exe in exes]
                assert len(a)==len(bis)==(1 if skip else 82)
                counts={}
                unknown=[]
                for x,y in zip(a,bis):
                    assert x[0]==y[0]
                    if x[1] or y[1]:
                        unknown.append(x[0])
                    else:
                        assert x[3]==y[3]
                        if x[3]:
                            counts[x[0]]=x[3]
                pairs=sum(possible(g,rows,p,state,types,skip) for g in combinations(range(83),2))
                assert 2 in unknown or pairs==counts.get(2,0)
                data=dict(key=[stop,c,skip],counts=counts,unknown=unknown,
                          calls=[sum(rec[2] for rec in group) for group in (a,bis)],
                          maxima=[max(rec[2] for rec in group) for group in (a,bis)],
                          excess=None if skip or unknown else sum((k-2)*v for k,v in counts.items()))
                res['cases'].append(data)
                res['seconds']=perf_counter()-t
                print(data,res['seconds'],flush=True)
                save('origins.json',res)
