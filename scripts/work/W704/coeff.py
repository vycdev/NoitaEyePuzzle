"""Cross-check A, and implement B with the same cap and coefficient criterion."""
from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter
import json
import subprocess
from relax import query,direct
from differences import bare
from controls import plants,encode
from core import frame,from_csv,OUT,save
from recheck import compile_local


def make(n,rows,prior,mode,cap=50_000_000):
    head,rest=query(n,rows,prior,cap).split('\n',1)
    return head+' '+str(mode)+'\n'+rest


def run(exe,tests):
    raw=subprocess.check_output([exe],input=''.join(tests),text=True)
    records=[]
    for line in raw.splitlines():
        stop,nodes,dead,mass,same,shared,*freq=map(int,line.split())
        records.append(dict(capped=bool(stop),nodes=nodes,dead=dead,represented=str(mass),
                            common_predecessor_conflicts=same,common_predecessor_mass=str(shared),
                            sizes={k:v for k,v in enumerate(freq[::2]) if v},
                            strict={k:v for k,v in enumerate(freq[1::2]) if v}))
    assert len(records)==len(tests)
    return records


def test(exe):
    rng=Random(704)
    inputs=[]
    refs=[]
    subsets=0
    for _ in range(256):
        n=rng.randrange(2,12)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(16))]
              for _ in range(rng.randrange(1,10))]
        prev=rng.choice([None,rng.randrange(n)])
        a,b=Counter(),Counter()
        for k in range(n+1):
            for g in combinations(range(n),k):
                if direct(g,rows,prev):
                    a[k]+=1
                if bare(g,rows,prev):
                    b[k]+=1
                subsets+=1
        for mode in (0,1):
            inputs.append(make(n,rows,prev,mode))
            refs.append((a if mode else b,a))
    for (cnt,strict),r in zip(refs,run(exe,inputs)):
        assert not r['capped'] and r['sizes']==cnt and r['strict']==strict
    assert run(exe,[make(3,[[0],[1]],None,1,1)])[0]['capped']
    # Preserve the event immediately before each plant visit by inserting
    # one outside symbol between separated visits. Compress to <=5 slots
    # so the compiled searches can scan all subsets on positive packets.
    inputs=[]
    for b,state,c,offset,skip,mixed,groups,sources,prev,lang,stop in plants(rng):
        rows=encode(groups,b,state,offset,skip,sources,prev,Counter())
        for g in groups:
            if skip and len(g)==2:
                continue
            labels=[b[x] for x in g]
            foreign=len(g)
            sub=[]
            for row in rows:
                a=[]
                for x in row:
                    if x in labels:
                        a.append(labels.index(x))
                    elif not a or a[-1]!=foreign:
                        a.append(foreign)
                sub.append(a)
            initial=labels.index(prev) if prev in labels else None
            inputs.append(make(foreign+1,sub,initial,1))
    # Bound one subprocess buffer. No large files.
    for i in range(0,len(inputs),80):
        batch=inputs[i:i+80]
        for inp,rec in zip(batch,run(exe,batch)):
            assert not rec['capped'] and rec['sizes'].get(int(inp.split()[0])-1,0)>0
    return dict(packets=256,powerset=subsets,modes=2,planted_compressed=len(inputs))


if __name__=='__main__':
    exe=compile_local('coeff')
    start=perf_counter()
    res={'tests':test(exe)}
    print(res,flush=True)
    a=json.loads((OUT/'relax.json').read_text())
    for mode in (1,0):
        for c in (1,3):
            rows,prev=frame(from_csv(),c)
            r=run(exe,[make(83,rows,prev,mode)])[0]
            print(mode,c,r,perf_counter()-start,flush=True)
            if not r['capped']:
                assert int(r['represented'])==1<<83
                assert {str(i):v for i,v in r['strict'].items()}==a[str(c)]['counts']
            res[f'{mode}_{c}']=r
    res['seconds']=perf_counter()-start
    save('coeff.json',res)
