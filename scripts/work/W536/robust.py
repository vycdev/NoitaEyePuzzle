"""Sensitivity to count strata, split and common-base conditioning."""
from collections import defaultdict, Counter
from itertools import combinations
from math import sqrt, fsum
from time import perf_counter
import json
from screen import OUT, K, load, graph, runs, seed, plant, permute, score, matrices, profiles

SPLITS=list(combinations(range(9),5))
LABELS=['original','all','base_all','base_1','base_2','base_3']

def pooled(x,holes,edges):
    # For each neighbor label, store the centers leading into it by panel.
    panels=[[[] for _ in range(9)] for _ in range(2)]
    for p,a,b in runs(x,holes):
        for i in range(a,b-1):
            u,v=x[p][i:i+2]
            panels[0][p].append((u,v))
            panels[1][p].append((v,u))
    result=[]
    records=[]
    for panel in panels:
        accum=[[0.]*83 for _ in K]
        sign=[]
        for subset in SPLITS:
            bins=[[Counter() for _ in K] for _ in range(2)]
            for p,pairs in enumerate(panel):
                side=bins[p not in subset]
                for n,c in pairs:
                    side[n][c]+=1
            norms=[]
            for side in bins:
                sq=[0]*83
                for neigh in side:
                    for c,f in neigh.items():
                        sq[c]+=f*f
                norms.append([1/sqrt(z) if z else 0 for z in sq])
            mat=[[0.]*83 for _ in K]
            for a,b in zip(*bins):
                for i,u in a.items():
                    w=.5*u*norms[0][i]
                    for j,v in b.items():
                        t=w*v*norms[1][j]
                        mat[i][j]+=t
                        mat[j][i]+=t
                        accum[i][j]+=t
                        accum[j][i]+=t
            sign.append(score(mat,edges))
        result.append([[v/len(SPLITS) for v in row] for row in accum])
        records.append(sign)
    return result,records

def weights(edges):
    original=Counter()
    total=sum(len(z) for z,p in edges)
    for z,p in edges:
        for e in z:
            original[e]+=1/total
        for e in p:
            original[e]-=len(z)/len(p)/total
    digits=[]
    sizes=[]
    for z,p in edges:
        star=defaultdict(list)
        for i,j in z:
            star[i].append(j)
        good=[(i,l) for i,l in star.items() if len(l)>1]
        sizes.append([len(l) for i,l in good])
        d=Counter()
        for i,l in good:
            for j in l:
                d[i,j]+=1/(len(l)*len(good))
            for e in combinations(l,2):
                assert e in p
                d[e]-=2/(len(l)*(len(l)-1)*len(good))
        digits.append(d)
    return [[(i,j,w) for (i,j),w in c.items()] for c in [original]+digits],sizes

def holm(p):
    adjusted=[0]*len(p)
    last=0
    for i,k in enumerate(sorted(range(len(p)),key=p.__getitem__)):
        last=max(last,min(1,p[k]*(len(p)-i)))
        adjusted[k]=last
    return adjusted

def analyze(x,holes,edges,arm,case,draws=None):
    h,count=profiles(x,holes)
    orig=matrices(h)
    avg,rec=pooled(x,holes,edges)
    w,sizes=weights(edges)
    groups=[[i for i in K if count[i]==f] for f in sorted(set(count))]
    def calc(q):
        def pair(mats,terms):
            a,b=mats
            l=r=0
            for i,j,t in terms:
                u,v=q[i],q[j]
                l+=a[u][v]*t
                r+=b[u][v]*t
            return [l,r]
        digits=[pair(avg,t) for t in w[1:]]
        return pair(orig,w[0])+pair(avg,w[0])+[sum(z)/3 for z in zip(*digits)]+sum(digits,[])
    obs=calc(K)
    for j in range(2):
        assert abs(obs[j]-rec[j][0])<1e-13
        assert abs(obs[j+2]-fsum(rec[j])/126)<1e-13
    rng=seed('exact-null-'+arm,case)
    n=draws or (999 if arm=="eye" else 199)
    null=[calc(permute(groups,rng)) for _ in range(n)]
    p=[(1+sum(v[i]>=s-1e-13 for v in null))/(n+1) for i,s in enumerate(obs)]
    adj=holm(p)
    result=dict(obs=obs,p=p,holm=adj,hit=[min(obs[i:i+2])>0 and max(adj[i:i+2])<=.05 for i in range(0,12,2)])
    if arm=='eye':
        result.update(splits=rec,sizes=sizes,strata=list(map(len,groups)),null=null)
    return result

if __name__=='__main__':
    start=perf_counter()
    x,holes,values=load()
    edges=graph(values)
    result=dict(labels=LABELS)
    for arm in ['positive','negative']:
        rows=[]
        for case in range(24):
            y,_=plant(x,holes,edges,arm,case)
            rows.append(analyze(y,holes,edges,arm,case))
        result[arm]=rows
        print(arm,list(map(sum,zip(*(r['hit'] for r in rows)))),perf_counter()-start,flush=True)
    result['eye']=analyze(x,holes,edges,'eye',0)
    result['seconds']=perf_counter()-start
    print({k:v for k,v in result['eye'].items() if k not in ('splits','null')},result['seconds'])
    (OUT/'robust.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
