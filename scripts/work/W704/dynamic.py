"""Follow-up D, alternate branching on the weakest clause law, reversed panel ties."""
import subprocess
from collections import Counter
from random import Random
from itertools import combinations
from time import perf_counter
from differences import bare
from core import frame,from_csv,save
from relax import query
from recheck import compile_local


def run(exe,tests):
    raw=subprocess.check_output([exe,'bare'],input=''.join(tests),text=True)
    assert len(raw.splitlines())==len(tests)
    for line in raw.splitlines():
        stop,nodes,prunes,mass,*freq=map(int,line.split())
        yield dict(capped=bool(stop),nodes=nodes,prunes=prunes,represented=str(mass),
                   sizes={i:v for i,v in enumerate(freq) if v})


if __name__=='__main__':
    exe=compile_local('relax')
    t=perf_counter()
    rng=Random(704)
    tests=[]
    refs=[]
    trials=0
    for _ in range(256):
        n=rng.randrange(2,12)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(14))]
              for _ in range(rng.randrange(1,10))]
        p=rng.choice([None,rng.randrange(n)])
        tests.append(query(n,rows,p))
        ref=Counter()
        for k in range(n+1):
            for g in combinations(range(n),k):
                if bare(g,rows,p):
                    ref[k]+=1
                trials+=1
        refs.append(ref)
    for cnt,r in zip(refs,run(exe,tests)):
        assert not r['capped'] and r['sizes']==cnt
    res=dict(tiny=trials)
    for c in (1,3):
        rows,p=frame(from_csv(),c)
        r=next(run(exe,[query(83,rows[::-1],p)]))
        res[c]=r
        print(c,r,perf_counter()-t,flush=True)
        res['seconds']=perf_counter()-t
        save('dynamic.json',res)
