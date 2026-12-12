"""Finite best-of-k rank power from the exact D probability masses."""
from distribution import *
from uncertainty import binom

def mean_loss(s,B,q,below):
    # If m scores fall sufficiently low then at most q higher scores
    # cannot raise the mean to s. Bound the binomial lower tail by KL.
    loss=1
    for m in range(3*B//10,9*B//10,B//20):
        u=s-Fraction(q,m)*(1-s)
        p=below(u)
        a=(m-1)/B
        if p==1:return 0
        if p>a:
            d=a*math.log(a/p)+(1-a)*math.log((1-a)/(1-p))
            loss=min(loss,math.exp(-B*d))
    return loss

def run(h,B):
    total=sum(h.values())
    keys=sorted(h)
    sums=[0]+list(accumulate(h[t] for t in keys))
    def below(t):return sums[bisect_left(keys,t)]/total
    q=(B+1)//20-1
    exact=0
    values=[]
    for j,s in enumerate(keys):
        p=(total-sums[j])/total
        if p<=.05 and s>0:exact+=h[s]
        rank=binom(B,q,p)
        loss=mean_loss(s,B,q,below) if rank>1e-14 else 1
        values.append((sums[j]/total,sums[j+1]/total,rank,max(0.,rank-loss)))
    table=[]
    for k in range(1,65):
        hi=math.fsum((b**k-a**k)*r for a,b,r,l in values)
        lo=math.fsum((b**k-a**k)*l for a,b,r,l in values)
        ceiling=1-math.comb(B,q+1)/math.comb(B+k,q+1)
        assert lo<=hi<=ceiling+1e-12
        table.append(dict(k=k,lo=lo,rank=hi,ceiling=ceiling,direct=1-(1-exact/total)**k))
    return table

if __name__=='__main__':
    start=time.monotonic()
    read=lambda name:json.loads((OUT/(name+'.json')).read_text())
    w3=hist(read('w3_0'))+hist(read('w3_1'))
    c=conv(convolve([hist(row) for row in read('smaller')]),w3)
    h=Counter()
    for rc,v in c.items():h[ratio(rc)]+=v
    assert min(map(sum,c)) and len(h)==read('exact')['eye']['ratios']
    out={}
    for B in (199,999):
        tab=run(h,B)
        print(B,[(k,next(t['k'] for t in tab if t[k]>=.75)) for k in ('lo','rank','ceiling','direct')])
        print([t for t in tab if t['k'] in (1,8,16,32,64)],flush=True)
        out[B]=tab
    out['seconds']=time.monotonic()-start
    save('selection',out)
