"""Average exact conditional held tails over uniform training selection."""
from joint import joint,convolve
from replay import *
from screen import legal,X,H,seed
from decimal import Decimal, localcontext

def cdf(p):
    # Near one, ordinary float summation can reverse the printed endpoints.
    with localcontext() as ctx:
        ctx.prec=55
        q=Decimal.from_float(p)
        return float(sum(math.comb(1999,k)*q**k*(1-q)**(1999-k) for k in range(100)))


def panel_laws(i):
    b=bodies[i]; d=D[i]
    c=Counter(b[j] for j in d)
    seam={b[k] for j in d for k in (j-1,j+1) if 0<=k<len(b) and k not in d}
    cache={}; laws={}
    marg=json.load(open(out/'exact.json'))[names[i]]
    for v in candidates:
        key=c[v],v if v in seam else None
        if key not in cache:
            mapped=[60 if x==v else v if x==60 else x for x in b]
            cache[key]=joint(mapped,d,cuts[i])[0]
        p=cache[key]
        assert sum(p.values())==marg['total']
        for k,w in enumerate(['66',str(v)]):
            assert sum(n for z,n in p.items() if z[k]==0)==marg['zeros'][w]
        laws[v]=p
    print(i,len(cache),time.monotonic()-start,flush=True)
    return laws

def selections(n):
    rng=seed('capacity',0)
    freq=Counter()
    for _ in range(n):
        c=Counter()
        for i in range(5):
            x=X[i].copy()
            while True:
                rng.shuffle(x)
                if legal(i,x): break
            c.update(x[:H[i]])
        freq[min(candidates,key=lambda v:rate(0,v,c[v]))]+=1
    return freq

if __name__=='__main__':
    start=time.monotonic()
    laws=[panel_laws(i) for i in G[1]]
    dist={}
    for v in candidates:
        p=convolve(law[v] for law in laws)
        dist[v]=[(min(rate(1,66,h),1/rate(1,v,k)),Fraction(n,sum(p.values())))
                 for (h,k),n in p.items()]
    n=100000
    freq=selections(n)
    ans=dict(selections=freq)
    reference=json.load(open(out/'replay.json'))['law']
    for t in (2,3,4,5,7):
        threshold=Fraction(47*(2*t+1),179)
        prob={v:sum((p for r,p in row if r>=threshold),Fraction()) for v,row in dist.items()}
        mean=float(sum(freq[v]*q for v,q in prob.items())/n)
        e=float(max(prob.values())-min(prob.values()))*math.sqrt(math.log(1000)/(2*n))
        ref=sum(m for s,m in reference.items() if Fraction(s)>=threshold)
        ans[t]=dict(tail=mean,radius=e,pass_range=[cdf(mean+e),cdf(mean-e)],
                    ref=ref,conditional={v:float(p) for v,p in prob.items()})
        print(t,mean,e,ans[t]['pass_range'],ref,time.monotonic()-start,flush=True)
    (out/'capacity.json').write_text(json.dumps(ans))
