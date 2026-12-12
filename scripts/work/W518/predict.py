"""Bounds on the chance of hitting the positive quota in fresh synthetic confirmation."""
from ceiling import *
sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import panel
import audit
from work.W518.splits import order

def cdf(n,k,p):
    return sum(math.exp(math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)+i*math.log(p)+(n-i)*math.log1p(-p)) for i in range(k+1))

def limit(n,k):
    lo,hi=k/n,1.
    for _ in range(50):
        p=(lo+hi)/2
        if cdf(n,k,p)>.01/3: lo=p
        else: hi=p
    return hi

def quota(ps):
    coeff=[1.]
    for p in ps:
        for i in range(32):
            coeff=[a*(1-p)+b*p for a,b in zip(coeff+[0],[0]+coeff)]
    return sum(coeff[72:])

if __name__=='__main__':
    start=time.monotonic()
    runs=source()
    P=json.load(open(OUT/'projection.json'))['P']
    s=json.load(open(OUT/'split.json'))
    g=s['passing'][0]
    idx=s['groups'].index(g)
    ref=json.load(open(OUT/'refs.json'))['refs'][idx]
    levels=[]
    for d in range(3):
        targets={round(row[idx]['t'],10) for row in s['positive'][d::3] if row[idx]['detected']}
        assert len(targets)==1
        levels.append(next((v,p) for v,p in ref if round(v,10) in targets))
    audit.bodies_cache=bodies()
    R=rng('confirm-audit',0)
    n=19999
    vals=[audit.independent(order(audit.shuffled(runs,R),g))[2] for i in range(n)]
    rows=[]
    for d,(z,p) in enumerate(levels):
        k=sum(t>=z-EPS for t in vals)
        up=limit(n,k)
        masks=[weighted(M,L,d) for M,L in P]
        A,B=[[(w,M,L) for (j,a,w),(M,L) in zip(runs,masks) if (j in g)==b] for b in (False,True)]
        hit=fail=0
        for row,v in dist(A):
            if row[d]>0 and max(range(3),key=lambda j:abs(row[j]))==d: hit+=v
            else: fail+=v
        high=1-F(fail,Q**len(A))
        low=F(hit,Q**len(A))
        q=F(sum(v for row,v in dist(B) if row[d]>0 and math.sqrt(row[d])>=z-EPS),Q**len(B))
        marg=[]
        for j in g:
            ids=[i for i,r in enumerate(runs) if r[0]==j]
            marg.append(panel([runs[i] for i in ids],[P[i] for i in ids],d)[1])
        x,y,w=marg
        signs=x*y+x*w+y*w-2*x*y*w
        lower=float(low*max(F(0),q+signs-1))*cdf(999,24,p)*cdf(999,49,up)
        rows.append(dict(z=z,E=p,Nge=k,Nupper=up,score=float(q),signs=float(signs),lower=lower,upper=float(high)))
        print(rows[-1],flush=True)
    bounds=[quota([r[key] for r in rows]) for key in ['lower','upper']]
    print(bounds)
    (OUT/'predict.json').write_text(json.dumps(dict(bounds=bounds,rows=rows,seconds=time.monotonic()-start))+'\n')
