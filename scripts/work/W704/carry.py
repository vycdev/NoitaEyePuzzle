"""Finite reference and continuous-stream controls for follow-up E."""
from random import Random
from itertools import combinations
from collections import Counter
import subprocess
from time import perf_counter
from core import POLICIES,P,save,packet,frame,to_slots,decks,draws
from controls import plants
from recheck import compile_local,feed


def task(n,rows,prior,state,offset,skip,lo,hi,limit=20_000_000):
    header=(n,len(rows),-1 if prior is None else prior,state,int(offset),int(skip),lo,hi,limit)
    return ' '.join(map(str,header))+'\n'+feed(rows)


def run(exe,tests):
    raw=subprocess.check_output(exe if isinstance(exe,list) else [exe],input=''.join(tests),text=True)
    records=[]
    for line in raw.splitlines():
        k,limited,calls,total=map(int,line.split())
        records.append((k,bool(limited),calls,total))
    return records


def oracle(group,rows,prev,state,offset,skip):
    draw=draws(state,min(group) if offset else 0)
    for row in rows:
        last=prev
        for x in row:
            if x in group:
                remaining=[i for i in group if i!=last]
                if not remaining:
                    return False
                rank=0 if skip and len(remaining)==1 else draw(len(remaining))
                if remaining[rank]!=x:
                    return False
            last=x
    return True


def continuous(b,state,off,skip,groups,sources,prev):
    streams=[draws(state,min(g) if off else 0) for g in groups]
    rows=[]
    for line in sources:
        prevwire=prev
        out=[]
        for i in line:
            candidates=[b[j] for j in groups[i] if b[j]!=prevwire]
            rank=0 if skip and len(candidates)==1 else streams[i](len(candidates))
            prevwire=candidates[rank]
            out.append(prevwire)
        rows.append(out)
    return to_slots((rows,prev),b)


def tests(exe):
    rng=Random(704)
    small=[]
    refs=[]
    checks=0
    for _ in range(160):
        n=rng.randrange(2,11)
        p=rng.choice([None,rng.randrange(n)])
        state=rng.randrange(1,P)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(15))]
              for _ in range(rng.randrange(1,6))]
        for off,skip in POLICIES:
            small.append(task(n,rows,p,state,off,skip,1,n))
            for k in range(1,n+1):
                refs.append((k,sum(oracle(g,rows,p,state,off,skip) for g in combinations(range(n),k))))
            checks+=(1<<n)-1
    cand=run(exe,small)
    assert len(cand)==len(refs)
    for (k,capped,calls,count),ref in zip(cand,refs):
        assert not capped and (k,count)==ref
    assert run(exe,[task(7,[[0,1,2]],None,1,0,0,2,2,1)])[0][1]
    full=[]
    planted=[]
    changed=0
    for b,state,c,off,skip,mixed,groups,sources,prev,lang,stop in plants(rng):
        rows,p=continuous(b,state,off,skip,groups,sources,prev)
        full.append(task(83,rows,p,state,off,skip,2,4))
        for g in groups:
            assert oracle(g,rows,p,state,off,skip)
        changed+=any(not oracle(g,[r],p,state,off,skip) for g in groups for r in rows)
        planted.extend(Counter(map(len,groups))[k] for k in (2,3,4))
    cand=run(exe,full)
    assert len(cand)==len(planted)
    for (k,capped,calls,count),minimum in zip(cand,planted):
        assert not capped and count>=minimum
    return dict(packets=len(small),tiny_subsets=checks,finite_totals=len(refs),
                full_size=len(full),planted=sum(planted),reset_changes=changed)


def menu():
    wire=packet()
    for stop,(b,state) in decks().items():
        for c in (1,3):
            rows,p=to_slots(frame(wire,c),b)
            for off,skip in POLICIES:
                hi=2 if skip else 57
                yield [stop,c,int(off),int(skip)],task(83,rows,p,state,off,skip,2,hi)


if __name__=='__main__':
    exe=compile_local('carry')
    start=perf_counter()
    res={'tests':tests(exe),'cases':[]}
    print(res,perf_counter()-start,flush=True)
    for key,req in menu():
        rec=run(exe,[req])
        print(key,[(k,calls,v) for k,cap,calls,v in rec if cap or v],
              sum(calls for k,cap,calls,v in rec),perf_counter()-start,flush=True)
        res['cases'].append(dict(key=key,nodes=[r[2] for r in rec],
                                 unknown=[k for k,cap,_,v in rec if cap],
                                 eligible={k:v for k,cap,_,v in rec if v and not cap}))
        res['seconds']=perf_counter()-start
        save('carry.json',res)
