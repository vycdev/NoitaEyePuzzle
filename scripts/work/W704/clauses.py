"""Audit static forbidden equations against direct projected sequences."""
from collections import Counter
import json
from itertools import combinations
from random import Random
import subprocess
from time import perf_counter
from coeff import make
from core import OUT,frame,from_csv,save
from recheck import compile_local
from controls import plants,encode
from differences import bare
from relax import direct


def solve(exe,tests):
    data=subprocess.check_output([exe],input=''.join(tests),text=True)
    assert len(data.splitlines())==len(tests)
    for line in data.splitlines():
        stop,nodes,count,tests,mass,*freq=map(int,line.split())
        yield dict(capped=bool(stop),nodes=nodes,constraints=count,checks=tests,
                   represented=str(mass),sizes={j:v for j,v in enumerate(freq) if v})


def check(exe):
    rng=Random(704)
    tests=[]
    refs=[]
    visited=0
    for _ in range(256):
        n=rng.randrange(2,12)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(15))]
              for _ in range(rng.randrange(1,10))]
        p=rng.choice([None,rng.randrange(n)])
        for mode,judge in enumerate((bare,direct)):
            tests.append(make(n,rows,p,mode))
            cnt=Counter()
            for k in range(n+1):
                for g in combinations(range(n),k):
                    cnt[k]+=judge(g,rows,p)
                    visited+=1
            refs.append(+cnt)
    for target,r in zip(refs,solve(exe,tests)):
        assert not r['capped'] and r['sizes']==target
    positives=0
    for b,state,c,offset,skip,mixed,groups,sources,prev,lang,stop in plants(rng):
        rows=encode(groups,b,state,offset,skip,sources,prev,Counter())
        # Evaluate the equation directly on every planted subset,
        # without needing a search through all accidental alternatives.
        for g in groups:
            if skip and len(g)==2:
                continue
            pool={b[x] for x in g}
            table={}
            for r in rows:
                for i,x in enumerate(r):
                    if x not in pool:
                        continue
                    d=r[i-1] if i else prev
                    t=sum(y in pool for y in r[:i])
                    key=t,(d if d in pool else None)
                    assert d!=x and table.setdefault(key,x)==x
            positives+=1
    return dict(packets=len(tests)//2,subset_tests=visited,plants=positives)


if __name__=='__main__':
    exe=compile_local('clauses')
    start=perf_counter()
    res={'tests':check(exe)}
    print(res,flush=True)
    a=json.loads((OUT/'relax.json').read_text())
    for mode in (1,0):
        for c in (1,3):
            rows,prev=frame(from_csv(),c)
            r=next(solve(exe,[make(83,rows,prev,mode)]))
            print(mode,c,r,perf_counter()-start,flush=True)
            if not r['capped']:
                assert int(r['represented'])==1<<83
                if mode:
                    assert {str(i):v for i,v in r['sizes'].items()}==a[str(c)]['counts']
            res[f'{mode}_{c}']=r
            res['seconds']=perf_counter()-start
            save('clauses.json',res)
