"""Fresh reference distributions via sample without replacement and cycle popping."""
from replay import *
from calibration import pop

def shuffled(runs,R):
    out=[]
    base=bodies_cache
    for j in range(9):
        spans=[(a,len(w)) for p,a,w in runs if p==j]
        movable={i for a,n in spans for i in range(a,a+n)}
        seq=base[j]
        free=[x for i,x in enumerate(seq) if i in movable]
        while True:
            it=iter(R.sample(free,len(free)))
            path=[next(it) if i in movable else x for i,x in enumerate(seq)]
            if all(x!=y for x,y in zip(path[1:],path)):
                break
        assert Counter(path)==Counter(seq)
        for a,n in spans: out.append((j,a,tuple(path[a:a+n])))
    return out

def independent(rr):
    # Counts in (nonzero,nonzero), (nonzero,zero), (zero,nonzero), (zero,zero)
    u=defaultdict(lambda:[[0]*4 for _ in range(3)])
    for j,a,w in rr:
        for i in range(2,len(w)):
            row=u[j>=6,w[i-1]]
            b=int(w[i]//5%5==0)
            for d,f in enumerate((25,5,1)):
                row[d][b+2*(w[i-2]//f%5==0)]+=1
    r=[0.]*6
    v=r.copy()
    for (side,m),L in u.items():
        for d,(A,B,C,D) in enumerate(L):
            p=(A+B)*(C+D)*(A+C)*(B+D)
            if p:
                n=A+B+C+D
                k=3*side+d
                r[k]+=(A*D-B*C)/n
                v[k]+=p/(n*n*(n-1))
    z=[a/math.sqrt(b) if b else 0. for a,b in zip(r,v)]
    d=max(range(3),key=lambda d:round(abs(z[d]),10))
    s=-1 if z[d]<-EPS else 1
    return d,s,z[d+3]*s

if __name__=='__main__':
    start=time.monotonic()
    runs=source()
    bodies_cache=bodies()
    observed=independent(runs)[2]
    summary={}
    for arm,n in [('N',19999),('E',9999)]:
        R=rng('independent-'+arm,0)
        vals=[]
        winner=Counter()
        for i in range(n):
            if arm=='N':
                rr=shuffled(runs,R)
            else:
                rr=[(j,a,tuple(pop(w,R))) for j,a,w in runs]
                assert all(edges(v)==edges(w) and (w[0],w[-1])==(v[0],v[-1]) for (_,_,v),(_,_,w) in zip(rr,runs))
            d,s,t=independent(rr)
            if i<100: assert abs(evaluate(rr)-t)<EPS
            vals.append(t)
            winner[d,s]+=1
        k=sum(x>=math.sqrt(2)-EPS for x in vals)
        ge=sum(x>=observed-EPS for x in vals)
        summary[arm]=dict(n=n,winner=[[d,s,v] for (d,s),v in sorted(winner.items())],
                          ceiling=k,observed=ge,tail=(ge+1)/(n+1),ceilingTail=(k+1)/(n+1),
                          lower=k/n-math.sqrt(math.log(100)/(2*n)))
        if arm=='E':
            ref=json.load(open(OUT/'exact.json'))
            mass=Counter(round(v,10) for v in vals)
            a=sum(w for d,s,w in ref['winners'])
            diffs=[abs(w/a-winner[d,s]/n) for d,s,w in ref['winners']]
            for q,v,c,p in ref['tails']:
                diffs.append(abs(mass[round(v,10)]/n-c/ref['orders']))
            summary[arm].update(mass=mass,max_error=max(diffs))
        print(summary[arm],flush=True)
    summary['seconds']=time.monotonic()-start
    (OUT/'audit.json').write_text(json.dumps(summary)+'\n')
