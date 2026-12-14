"""Simultaneous phase test for G. Direct panel-mask evaluation for pairs."""
import sys
import subprocess
from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter
from core import frame,from_csv,packet,save,TEMP
from phases import known
from relax import query
from recheck import compile_local


def run(cmd,requests):
    raw=subprocess.check_output(cmd,input=''.join(requests),text=True)
    records=[]
    for line in raw.splitlines():
        stop,nodes,mass,covered,*sizes=map(int,line.split())
        records.append(dict(capped=bool(stop),nodes=nodes,represented=str(mass),
                            touched=covered,sizes={k:v for k,v in enumerate(sizes) if v}))
    assert len(records)==len(requests)
    return records


def pairs(rows,p,adjacent=None):
    # Enumerate assignments on direct pair traces, with and without forced
    # visits. Deleted outputs in pairs are automatic on no-double packets.
    assert all(all(x!=y for x,y in zip(row,[p]+row)) for row in rows)
    splits=[(a,511^a) for a in range(0,512,2)]
    def feasible(pair,skip):
        traces=[[None if last in pair else x for x,last in zip(row,[p]+row)
                 if x in pair and (not skip or last not in pair)] for row in rows]
        masks=[]
        for t in range(max(map(len,traces))):
            a,b=(sum(1<<j for j,line in enumerate(traces) if t<len(line) and line[t]==x)
                 for x in pair)
            if a and b:
                masks.append((a,b))
        return any(all(not (u&a and u&b or v&a and v&b) for a,b in masks) for u,v in splits)
    freq=Counter()
    for pair in (combinations(range(83),2) if adjacent is None else adjacent):
        a,b=feasible(pair,False),feasible(pair,True)
        freq[int(a)+2*int(b)]+=1
    return dict(consume=freq[1]+freq[3],skip=freq[2]+freq[3],both=freq[3],
                union=sum(freq.values())-freq[0])


def tests(cmd):
    rng=Random(704)
    req=[]
    refs=[]
    num=0
    for _ in range(128):
        n=rng.randrange(2,9)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(10))]
              for _ in range(rng.randrange(2,7))]
        p=rng.choice([None,rng.randrange(n)])
        req.append(query(n,rows,p))
        ref=Counter()
        for k in range(n+1):
            for g in combinations(range(n),k):
                ref[k]+=known(g,rows,p,False)
                num+=1
        refs.append(+ref)
    for result,ref in zip(run(cmd,req),refs):
        assert not result['capped'] and result['sizes']==ref
    return dict(packets=len(req),subsets=num)


if __name__=='__main__':
    mode=sys.argv[1]
    assert mode in ('live','parity')
    cmd=[compile_local('two')] if mode=='live' else [TEMP/'two','parity']
    t=perf_counter()
    res={'tests':tests(cmd)}
    print(res,flush=True)
    for c in (1,3):
        rows,p=frame(from_csv() if mode=='live' else packet(),c)
        if mode=='parity':
            rows=rows[::-1]
        combos=pairs(rows,p)
        r=run(cmd,[query(83,rows,p,2_000_000_000)])[0]
        if not r['capped']:
            assert r['sizes'].get(2,0)==combos['consume']
            r['savings']=combos['union']+sum((k-1)*v for k,v in r['sizes'].items() if k>=3)
        r['pairs']=combos
        print(c,r,perf_counter()-t,flush=True)
        res[c]=r
        res['seconds']=perf_counter()-t
        save(mode+'.json',res)
