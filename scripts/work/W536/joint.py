"""Both neighbors identical on the same pair of occurrences."""
from screen import OUT,seed,load,graph,runs,plant,quartiles,permute,K
from dose import construct
from replay import physical
from collections import defaultdict,Counter
from itertools import product
import time,json

def collisions(x,holes):
    obs=[defaultdict(set),defaultdict(set)]
    count=[0]*83
    for p,a,b in runs(x,holes):
        for i in range(a,b):
            count[x[p][i]]+=1
        for i in range(a+1,b-1):
            obs[p>=5][x[p][i-1],x[p][i+1]].add(x[p][i])
    pairs={tuple(sorted((i,j))) for flank in obs[0].keys() & obs[1].keys()
           for i,j in product(obs[0][flank],obs[1][flank]) if i!=j}
    return sorted(pairs),quartiles(count)

def brute(x,holes,q):
    occ=[[],[]]
    for p,m in enumerate(x):
        for i in range(1,len(m)-1):
            if holes[p].isdisjoint((i-1,i,i+1)):
                occ[p>4].append((p,i,*[q[k] for k in m[i-1:i+2]]))
    return [(p,i,s,j,u,v,l,r) for p,i,l,u,r in occ[0] for s,j,a,v,b in occ[1] if a==l and r==b and u!=v]

def analyze(x,holes,edges,arm,c):
    eye=arm=='eye'
    if eye:
        y,masks,g=physical()
        ref=[[set(z),set(p)] for z,p in g]
    pairs,groups=collisions(x,holes)
    wt={(i,j):1 if k==0 else -len(z)/len(p) for z,p in edges for k,group in enumerate([z,p]) for i,j in group}
    rng=seed('exact-context-'+arm,c)
    null=[]
    error=0
    for t in range(1000 if eye else 200):
        q=permute(groups,rng) if t else K
        renamed=[tuple(sorted((q[i],q[j]))) for i,j in pairs]
        score=sum(wt.get(e,0) for e in renamed)
        if eye:
            occ=brute(y,masks,q)
            match={tuple(sorted((r[4],r[5]))) for r in occ}
            assert match==set(renamed)
            value=sum(len(match & z)-len(match & p)*len(z)/len(p) for z,p in ref)
            error=max(error,abs(value-score))
            if not t:
                witnesses=occ
        if not t:
            obs=score
        else:
            null.append(score)
    p=(1+sum(v>=obs-1e-13 for v in null))/(1+len(null))
    row=dict(total=len(pairs),z=sum(wt.get(e,0)>0 for e in pairs),peripheral=sum(wt.get(e,0)<0 for e in pairs),
             score=obs,p=p,hit=obs>0 and p<=.05)
    if eye:
        assert error<1e-13
        row.update(witnesses=witnesses,error=error,null=null)
    return row

if __name__=='__main__':
    start=time.perf_counter()
    x,holes,values=load()
    edges=graph(values)
    result={}
    for arm in ['positive','negative']:
        rows=[analyze(plant(x,holes,edges,arm,c)[0],holes,edges,arm,c) for c in range(24)]
        print(arm,sum(r['hit'] for r in rows),flush=True)
        result[arm]=rows
    for d in [4,8,16,24]:
        rows=[]
        for c in range(24):
            y,z,receipt=construct(x,holes,edges,d,c)
            rows.append([analyze(a,holes,edges,f'dose-{d}',c) for a in (y,z)])
        print(d,[sum(r[i]['hit'] for r in rows) for i in (0,1)],flush=True)
        result[d]=rows
    result['eye']=analyze(x,holes,edges,'eye',0)
    result['seconds']=time.perf_counter()-start
    print({k:v for k,v in result['eye'].items() if k!='null'},result['seconds'])
    (OUT/'joint.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
