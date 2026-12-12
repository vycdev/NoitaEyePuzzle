"""Estimate joint power conditional on primary N reference and held inventories."""
from bisect import bisect_left
from functools import lru_cache
from itertools import product
from math import comb
from statistics import mean, stdev
from screen import *

c=select(X)
selected={p:[X[p][i] for i in K[p] if X[p][i] in c] for p in test}
background={p:[X[p][i] for i in K[p] if X[p][i] not in c] for p in test}
others={p:sorted(set(K[p])-F[p]) for p in test}
flagged={p:sorted(F[p]) for p in test}

@lru_cache(None)
def weights(p,dose):
    t=len(selected[p]); n=len(others[p]); m=len(F[p])
    return [comb(m,h)*comb(n,t-h)*dose**h for h in range(min(m,t)+1)]

def packet(p,r,dose):
    t=len(selected[p]); a=selected[p].copy(); b=background[p].copy()
    wt=weights(p,dose)
    y=X[p].copy()
    while True:
        j=r.randrange(sum(wt))
        h=0
        while j>=wt[h]:
            j-=wt[h]; h+=1
        sites=set(r.sample(flagged[p],h)+r.sample(others[p],t-h))
        r.shuffle(a); r.shuffle(b)
        aa=iter(a); bb=iter(b)
        for i in K[p]: y[i]=next(aa if i in sites else bb)
        if legal(y):
            assert Counter(y)==Counter(X[p])
            return y,h

@lru_cache(None)
def flag_law(p,counts):
    arr=[1]
    for g,t in zip(G[p],counts):
        m=len(F[p].intersection(g))
        out=[0]*(len(arr)+m)
        for j in range(m+1):
            a=comb(t,j)*comb(len(g)-t,m-j)
            for i,v in enumerate(arr): out[i+j]+=v*a
        arr=out
    m=len(F[p]); n=len(others[p])
    return tuple((h*(D//m)-(sum(counts)-h)*(D//n),v) for h,v in enumerate(arr) if v)

@lru_cache(None)
def convolve(x,y):
    # Equal scores can remain separate because both weights count.
    return sorted((i+j,u*v) for i,u in x for j,v in y)

def flag_probability(y,s,verify):
    laws=[flag_law(p,tuple(sum(y[p][i] in c for i in g) for g in G[p])) for p in test]
    a=convolve(*laws[:2]); b=convolve(*laws[2:])
    j=len(b); w=0; tail=0
    for v,n in a:
        while j and v+b[j-1][0]>=s:
            j-=1; w+=b[j][1]
        tail+=w*n
    den=math.prod(sum(num for _,num in z) for z in laws)
    if verify:
        direct=sum(math.prod(n for _,n in t) for t in product(*laws) if sum(v for v,_ in t)>=s)
        assert direct==tail
    return tail/den

@lru_cache(None)
def pass_prob(k,p):
    # P[Binomial(999,p) <= k], sum through k by backward recurrence.
    if p==0: return 1.
    if p==1: return 0.
    if p<=.05:
        # Start at zero successes for small p to avoid underflow at k.
        v=math.exp(999*math.log1p(-p)); s=v
        for j in range(1,k+1):
            v*=(1000-j)*p/(j*(1-p))
            s+=v
        return min(1.,s)
    log=math.log(comb(999,k))+k*math.log(p)+(999-k)*math.log1p(-p)
    v=math.exp(log); s=v
    for j in range(k,0,-1):
        v*=j*(1-p)/((1000-j)*p)
        s+=v
    return min(1.,s)

def main():
    start=time.monotonic()
    report={}
    ref=json.loads((OUT/'screen.json').read_text())['eye']['distributions'][0]
    dist=sorted(int(k) for k,v in ref.items() for _ in range(v))
    legal_counts=json.loads((OUT/'sensitivity.json').read_text())['held']['laws']
    assert len(dist)==999
    for dose in [1,2,4,8,16,32,64]:
        counts=[Counter() for _ in test]
        joint=[]; no_rep=[]; rep=0; hits=0
        for j in range(5000):
            r=rng('joint-'+str(dose),j)
            y=X[:5]
            for p in test:
                w,h=packet(p,r,dose)
                counts[p-5][h]+=1
                y.append(w)
            vals=score(y,c,F)
            hits+=sum(v[0] for v in vals)
            s=sum(v[-1] for v in vals)
            good=sum(v[-1]>0 for v in vals)>=3
            rep+=good
            num=1000-bisect_left(dist,s)
            pf=flag_probability(y,s,j<25)
            prob=0 if num>50 else pass_prob(49 if num<=25 else 24,pf)
            if j<25 and num<=50:
                k=49 if num<=25 else 24
                assert abs(prob-sum(comb(999,h)*pf**h*(1-pf)**(999-h) for h in range(k+1)))<1e-10
            no_rep.append(prob); joint.append(prob*good)
        err=[]
        for p,(v,hist) in enumerate(zip(legal_counts,counts),5):
            expected={int(h):n*dose**int(h) for h,n in v.items()}
            err.append(max(abs(hist[i]/5000-expected.get(i,0)/sum(expected.values())) for i in range(len(F[p])+1)))
        assert max(err)<.035
        report[dose]=dict(avg_hits=hits/5000,replication=rep/5000,tails_only=mean(no_rep),
                          joint=mean(joint),se=stdev(joint)/math.sqrt(5000),max_errors=err)
        print(dose,report[dose],flush=True)
    report['seconds']=time.monotonic()-start
    (OUT/'joint.json').write_text(json.dumps(report,indent=1)+'\n')

if __name__=='__main__': main()
