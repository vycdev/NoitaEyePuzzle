"""Schedule-union validation. A schedule is a set of independent segment starts."""
from collections import Counter
import json
from itertools import combinations
from random import Random
from time import perf_counter
from core import POLICIES,P,save,OUT,decks,from_csv,frame,to_slots,draws
from controls import plants
from carry import oracle,task,run
from recheck import compile_local


def scheduled(g,rows,p,s,off,skip):
    # Enumerate schedules literally, with a fresh stream per segment.
    for flags in range(1<<(len(rows)-1)):
        boundaries=[0]+[j for j in range(1,len(rows)) if flags>>(j-1)&1]+[len(rows)]
        if all(oracle(g,rows[i:j],p,s,off,skip) for i,j in zip(boundaries,boundaries[1:])):
            return True
    return False


def positive(rng):
    for b,state,c,off,skip,mixed,groups,sources,prev,lang,stop in plants(rng):
        streams=[draws(state,min(g) if off else 0) for g in groups]
        rows=[]
        for j,src in enumerate(sources):
            if j:
                for i,g in enumerate(groups):
                    if rng.randrange(2):
                        streams[i]=draws(state,min(g) if off else 0)
            last=prev
            out=[]
            for x in src:
                survivors=[b[t] for t in groups[x] if b[t]!=last]
                last=survivors[0 if skip and len(survivors)==1 else streams[x](len(survivors))]
                out.append(last)
            rows.append(out)
        rows,p=to_slots((rows,prev),b)
        yield rows,p,state,off,skip,groups


def validate(exe):
    rng=Random(704)
    small=[]
    refs=[]
    exact=0
    for _ in range(64):
        n=rng.randrange(2,9)
        p=rng.choice([None,rng.randrange(n)])
        state=rng.randrange(1,P)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(12))]
              for _ in range(rng.randrange(1,6))]
        for off,skip in POLICIES:
            small.append(task(n,rows,p,state,off,skip,1,n))
            for k in range(1,n+1):
                cnt=sum(scheduled(g,rows,p,state,off,skip) for g in combinations(range(n),k))
                refs.append((k,cnt))
            exact+=(1<<n)-1
    got=run([exe,'mixed'],small)
    assert len(got)==len(refs)
    for (k,cap,calls,v),ref in zip(got,refs):
        assert not cap and (k,v)==ref
    tests=[]
    minimum=[]
    discriminating=0
    for rows,p,state,off,skip,groups in positive(rng):
        tests.append(task(83,rows,p,state,off,skip,2,4))
        minimum.extend(Counter(map(len,groups))[k] for k in (2,3,4))
        discriminating+=any(not oracle(g,rows,p,state,off,skip)
                            and not all(oracle(g,[r],p,state,off,skip) for r in rows) for g in groups)
    got=run([exe,'mixed'],tests)
    assert len(got)==len(minimum)
    for (_,cap,_,v),bound in zip(got,minimum):
        assert not cap and v>=bound
    return dict(packets=len(small),subsets=exact,plants=len(tests),planted=sum(minimum),
                neither_extreme_suffices=discriminating)


def cases():
    wire=from_csv()
    for stop,(b,state) in decks().items():
        for c in (1,3):
            rows,p=to_slots(frame(wire,c),b)
            for off,skip in POLICIES:
                yield [stop,c,int(off),int(skip)],task(83,rows,p,state,off,skip,2,2 if skip else 83)


if __name__=='__main__':
    exe=compile_local('carry')
    start=perf_counter()
    res={'tests':validate(exe),'cases':[]}
    print(res,perf_counter()-start,flush=True)
    for key,req in cases():
        one=dict(key=key)
        for enabled in (False,True):
            rec=run([exe,'mixed'] if enabled else exe,[req])
            data=dict(nodes=[r[2] for r in rec],unknown=[k for k,cap,_,_ in rec if cap],
                      eligible={k:v for k,cap,_,v in rec if v and not cap})
            if not enabled:
                old=next(v for v in json.loads((OUT/'carry.json').read_text())['cases'] if v['key']==key)
                assert data['nodes'][:len(old['nodes'])]==old['nodes']
            one['mixed' if enabled else 'carry']=data
        print(key,one['mixed']['unknown'],one['mixed']['eligible'],sum(one['mixed']['nodes']),
              perf_counter()-start,flush=True)
        res['cases'].append(one)
        res['seconds']=perf_counter()-start
        save('mixed.json',res)
