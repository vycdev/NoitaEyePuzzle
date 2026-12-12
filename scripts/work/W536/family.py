"""Common multi-member contexts. Each digit requires all four elevations."""
from screen import OUT, load, graph, runs, seed, profiles, matrices, test, permute, quartiles
from robust import holm
from replay import physical,sparse
from collections import defaultdict
from itertools import combinations
import time,json

def stars(edges):
    result=[]
    for z,p in edges:
        r=defaultdict(list)
        for i,j in z:
            r[i].append(j)
        result.append([[i]+v for i,v in r.items() if len(v)>=2])
    return result

def generate(x,holes,bases,arm,case,n=8,leaves=2):
    rng=seed(arm,case)
    members=[]
    for base in rng.sample(bases,n):
        members.append([base[0]]+rng.sample(base[1:],leaves))
    centers=sum(members,[])
    assert len(set(centers))==n*(leaves+1)
    outside=sorted(set(range(83))-set(centers))
    draw=lambda:(rng.choice(outside),rng.choice(outside))
    label={}
    for group in members:
        for i,v in enumerate(group):
            label[v]=draw() if i==0 or arm.endswith('negative') else label[group[0]]
    y=[m[:] for m in x]
    for p,a,b in runs(x,holes):
        m=y[p]
        while a<b:
            if b-a>=3:
                v=rng.choice(centers)
                l,r=label[v]
                block=[l,v,r]
            else:
                block=[rng.choice(outside)]
            if block[0]==m[a-1] or (a+len(block)==b<len(m) and block[-1]==m[b]):
                continue
            m[a:a+len(block)]=block
            a+=len(block)
    assert all(all(i!=j for i,j in zip(m,m[1:])) for m in y)
    return y,members

def evaluate(x,holes,edges,arm,case):
    h,count=profiles(x,holes)
    L,R=matrices(h)
    bases=stars(edges)
    terms=[]
    for digit,(z,p) in zip(bases,edges):
        for typ,pairs in enumerate((z,p)):
            coeff={(i,j):1/(len(digit)*len(e)) for base in digit
                   for e in [[(base[0],v) for v in base[1:]] if not typ else list(combinations(base[1:],2))]
                   for i,j in e}
            terms.append([(i,j,coeff.get((i,j),0),(1 if typ==0 else -len(z)/len(p))/187) for i,j in pairs])
    def calc(q):
        result=[]
        a=b=0.
        for term in terms:
            l=r=0.
            for i,j,w,t in term:
                u,v=q[i],q[j]
                left,right=L[u][v],R[u][v]
                l+=left*w
                r+=right*w
                a+=left*t
                b+=right*t
            result.extend([l,r])
        return result+[a,b]
    obs=calc(range(83))
    groups=quartiles(count)
    rng=seed(arm+'-null',case)
    n=999 if arm=='family-eye' else 199
    null=[calc(permute(groups,rng)) for _ in range(n)]
    p=[(1+sum(row[k]>=obs[k]-1e-13 for row in null))/(n+1) for k in range(12)]
    adj=holm([max(p[k:k+4]) for k in (0,4,8)])
    row=dict(obs=obs,p=p,holm=adj,hit=[v<=.05 for v in adj],
             primary=test(obs[-2:],[v[-2:] for v in null]))
    if n==999:
        y,masks,g=physical()
        freq,mats=sparse(y,masks)
        error=0
        rng=seed(arm+'-null',case)
        for i,values in enumerate([obs]+null):
            q=permute(groups,rng) if i else range(83)
            for k,digit in enumerate(stars(g)):
                for d,m in enumerate(mats):
                    root=peer=0
                    for base in digit:
                        center,*others=[q[v] for v in base]
                        root+=sum(m[center][j] for j in others)/len(others)
                        peer+=sum(m[s][t] for s,t in combinations(others,2))*2/(len(others)*(len(others)-1))
                    error=max(error,abs(root/len(digit)-values[k*4+d]),abs(peer/len(digit)-values[k*4+2+d]))
        assert error<1e-13
        row.update(error=error,null=null)
    return row

if __name__=='__main__':
    start=time.perf_counter()
    x,holes,values=load()
    edges=graph(values)
    result={}
    for k,bases in enumerate(stars(edges)):
        for tag in ['positive','negative']:
            arm=f'family-{k+1}-{tag}'
            rows=[]
            for case in range(24):
                y,members=generate(x,holes,bases,arm,case)
                rows.append(dict(members=members,**evaluate(y,holes,edges,arm,case)))
            result[arm]=rows
            print(arm,sum(r['hit'][k] for r in rows),sum(any(r['hit']) for r in rows),
                  sum(r['primary']['hit'] for r in rows),time.perf_counter()-start,flush=True)
    result['eye']=evaluate(x,holes,edges,'family-eye',0)
    print({k:v for k,v in result['eye'].items() if k!='null'})
    result['seconds']=time.perf_counter()-start
    (OUT/'family.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
