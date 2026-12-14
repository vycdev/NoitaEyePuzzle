"""Reproduce the streamed-schedule counts with exact weights."""
from itertools import combinations
from math import comb
from random import Random
from time import perf_counter
import json
import subprocess
from carry import oracle,task
from core import POLICIES,OUT,save,P,frame,from_csv,to_slots,decks
from mixed import cases,positive
from recheck import compile_local


def explicit(g,rows,p,s,off,skip):
    # DP on segments of contiguous panels. Count each segmentation once.
    dp=[1]
    for j in range(1,len(rows)+1):
        dp.append(sum(dp[i] for i in range(j) if dp[i] and oracle(g,rows[i:j],p,s,off,skip)))
    return dp[-1]


def audit(exe,tasks):
    raw=subprocess.check_output([exe],input=''.join(tasks),text=True)
    return [tuple(map(int,line.split())) for line in raw.splitlines()]


def check(exe):
    rng=Random(704)
    requests=[]
    refs=[]
    num=0
    for _ in range(64):
        n=rng.randrange(2,9)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(10))]
              for _ in range(rng.randrange(1,7))]
        p=rng.choice([None,rng.randrange(n)])
        state=rng.randrange(1,P)
        for off,skip in POLICIES:
            requests.append(task(n,rows,p,state,off,skip,1,n))
            for k in range(1,n+1):
                valid=carry=0
                for g in combinations(range(n),k):
                    valid+=explicit(g,rows,p,state,off,skip)
                    carry+=oracle(g,rows,p,state,off,skip)
                    num+=1<<(len(rows)-1)
                refs.append((k,valid,carry))
    got=audit(exe,requests)
    assert len(got)==len(refs)
    for (k,cap,calls,fail,hit,carry),ref in zip(got,refs):
        assert not cap and (k,hit,carry)==ref
    plant=[]
    targets=[]
    for rows,p,state,off,skip,groups in positive(rng):
        plant.append(task(83,rows,p,state,off,skip,2,4))
        for k in (2,3,4):
            targets.append(sum(explicit(g,rows,p,state,off,skip) for g in groups if len(g)==k))
    got=audit(exe,plant)
    assert len(got)==len(targets)
    for (_,cap,_,_,hit,_),lower in zip(got,targets):
        assert not cap and hit>=lower
    return dict(packets=len(requests),subset_schedules=num,plants=len(plant),planted_schedules=sum(targets))


if __name__=='__main__':
    exe=compile_local('weights')
    start=perf_counter()
    res={'tests':check(exe),'cases':[]}
    print(res,perf_counter()-start,flush=True)
    main=json.loads((OUT/'mixed.json').read_text())
    for key,req in cases():
        stop,c,off,skip=key
        b,state=decks()[stop]
        rows,p=to_slots(frame(from_csv(),c),b)
        count=total=0
        for g in combinations(range(83),2):
            v=explicit(g,rows,p,state,off,skip)
            count+=bool(v)
            total+=v
        records=audit(exe,[req])
        ref=next(r for r in main['cases'] if r['key']==key)
        summary=dict(key=key,pair_count=count,pair_schedules=total,nodes=0,
                     unknown=[],counts={},represented=0)
        for k,cap,nodes,fail,hit,carry in records:
            summary['nodes']+=nodes
            if cap:
                summary['unknown'].append(k)
                continue
            assert hit+fail==comb(83,k)*256
            assert carry==ref['carry']['eligible'].get(str(k),0)
            if k==2:
                assert hit==total and count==ref['mixed']['eligible'].get('2',0)
            else:
                assert (hit==0)==(str(k) not in ref['mixed']['eligible'])
            if hit:
                summary['counts'][k]=hit
            summary['represented']+=hit+fail
        summary['represented']=str(summary['represented'])
        print(key,summary['unknown'],summary['counts'],summary['nodes'],perf_counter()-start,flush=True)
        res['cases'].append(summary)
        res['seconds']=perf_counter()-start
        save('weights.json',res)
