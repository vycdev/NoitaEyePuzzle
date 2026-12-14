"""Two independent reset tables. Pass 'majority' for the five-panel proof."""
from collections import Counter
import json
from itertools import combinations
from random import Random
import subprocess
import sys
from time import perf_counter
from core import from_csv,packet,frame,save,OUT,TEMP,draws
from controls import plants
from relax import query,direct
from recheck import compile_local


def run(exe,tests,majority):
    cmd=[exe,'majority'] if majority else [exe]
    raw=subprocess.check_output(cmd,input=''.join(tests),text=True)
    records=[]
    for line in raw.splitlines():
        trials,caps,nodes,peak,candidates,skip,both,union,saving,covered,*freq=map(int,line.split())
        records.append(dict(trials=trials,caps=caps,nodes=nodes,max_nodes=peak,
                            candidates=candidates,skipped_pairs=skip,also_consuming=both,
                            union=union,total_savings=saving,slots_in_union=covered,
                            sizes={k:v for k,v in enumerate(freq,2) if v}))
    assert len(records)==len(tests)
    return records


def known(g,rows,p,skip):
    for mask in range(1<<(len(rows)-1)):
        if all(direct(g,[r for j,r in enumerate(rows) if mask>>j&1==v],p,skip) for v in (0,1)):
            return True
    return False


def tests(exe):
    rng=Random(704)
    requests=[]
    refs=[]
    exact=0
    for _ in range(96):
        n=rng.randrange(2,9)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(10))]
              for _ in range(rng.randrange(2,7))]
        p=rng.choice([None,rng.randrange(n)])
        requests.append(query(n,rows,p))
        cnt=Counter()
        skip=both=0
        for k in range(2,n+1):
            for g in combinations(range(n),k):
                ok=known(g,rows,p,False)
                cnt[k]+=ok
                if k==2 and known(g,rows,p,True):
                    skip+=1
                    both+=ok
                exact+=1
        refs.append((+cnt,skip,both))
    for mode in (False,True):
        for ref,result in zip(refs,run(exe,requests,mode)):
            assert result['caps']==0
            assert (result['sizes'],result['skipped_pairs'],result['also_consuming'])==ref
    positive=changed=0
    for b,state,c,off,skip,mixed,groups,sources,prev,lang,stop in plants(rng):
        rows=[]
        phases=[[rng.randrange(2) for g in groups] for row in sources]
        for j,src in enumerate(sources):
            streams=[draws(state,phases[j][i]+(min(g) if off else 0)) for i,g in enumerate(groups)]
            r=[]
            last=prev
            for i in src:
                avail=[b[x] for x in groups[i] if b[x]!=last]
                last=avail[0 if skip and len(avail)==1 else streams[i](len(avail))]
                r.append(last)
            rows.append(r)
        for i,g in enumerate(groups):
            group=tuple(b[x] for x in g)
            sk=skip and len(g)==2
            assert all(direct(group,[r for j,r in enumerate(rows) if phases[j][i]==v],prev,sk)
                       for v in (0,1))
            changed+=not direct(group,rows,prev,sk)
            positive+=1
    return dict(packets=len(requests),subsets=exact,planted_groups=positive,reject_one_table=changed)


if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='controls':
        exe=compile_local('phases')
        t=perf_counter()
        data=tests(exe)
        data['seconds']=perf_counter()-t
        print(data)
        save('phase_tests.json',data)
    else:
        assert mode in ('majority','split')
        maj=mode=='majority'
        exe=TEMP/'phases'
        t=perf_counter()
        result={}
        for c in (1,3):
            rows,p=frame(from_csv() if maj else packet(),c)
            row=run(exe,[query(83,rows,p)],maj)[0]
            print(c,row,perf_counter()-t,flush=True)
            result[c]=row
            result['seconds']=perf_counter()-t
            save(mode+'.json',result)
