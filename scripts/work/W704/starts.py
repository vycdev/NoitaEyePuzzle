"""Domain intersection check, original bounded menus and cardinality controls."""
import subprocess
from collections import Counter
from itertools import combinations
from math import comb
from random import Random
from time import perf_counter
from core import TEMP,from_csv,frame,save
from differences import bare
from relax import query
from recheck import compile_local


def make(n,rows,p,bound,rev=0,limit=1_000_000_000):
    head,rest=query(n,rows,p,limit).split('\n',1)
    return head+' '+str(bound)+' '+str(rev)+'\n'+rest


def run(exe,tasks):
    raw=subprocess.check_output([exe],input=''.join(tasks),text=True)
    records=[]
    for line in raw.splitlines():
        caps,nodes,forced,prunes,mass,*freq=map(int,line.split())
        records.append(dict(capped=bool(caps),nodes=nodes,forced=forced,prunes=prunes,
                            represented=str(mass),sizes={j:v for j,v in enumerate(freq) if v}))
    assert len(records)==len(tasks)
    return records


def small(exe):
    rng=Random(704)
    tests=[]
    refs=[]
    count=0
    for _ in range(512):
        n=rng.randrange(2,13)
        p=rng.choice([None,rng.randrange(n)])
        rows=[[rng.randrange(n) for _ in range(rng.randrange(15))]
              for _ in range(rng.randrange(1,10))]
        k=rng.randrange(n+1)
        ref=Counter()
        for d in range(k+1):
            for g in combinations(range(n),d):
                ref[d]+=bare(g,rows,p)
                count+=1
        for rev in (0,1):
            tests.append(make(n,rows,p,k,rev))
            refs.append(+ref)
    for result,ref in zip(run(exe,tests),refs):
        assert not result['capped'] and result['sizes']==ref
    # Eight observed labels and 75 unconstrained slots give exact
    # nonzero combinatorial totals through the actual boundary.
    rows=[[0,1,3,7,5,4,0],[0,2,4,6,0],[2,1,3,5,7,4]]
    for p in (None,5):
        fixed=Counter()
        for d in range(9):
            fixed[d]=sum(bare(g,rows,p) for g in combinations(range(8),d))
        for bound in (56,57,58):
            expected={k:sum(fixed[d]*comb(75,k-d) for d in range(min(k,8)+1))
                      for k in range(bound+1)}
            got=run(exe,[make(83,rows,p,bound)])[0]
            assert not got['capped'] and got['sizes']==expected
    return dict(packets=len(tests)//2,subsets=count,boundary_packets=6)


if __name__=='__main__':
    exe=compile_local('starts')
    start=perf_counter()
    res={'tests':small(exe)}
    print(res,flush=True)
    for c in (1,3):
        rows,p=frame(from_csv(),c)
        r=run(exe,[make(83,rows,p,57)])[0]
        if not r['capped']:
            assert int(r['represented'])==sum(comb(83,k) for k in range(58))
        print(c,r,perf_counter()-start,flush=True)
        res[c]=r
        res['seconds']=perf_counter()-start
        save('starts.json',res)
