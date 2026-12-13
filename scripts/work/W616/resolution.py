from exposure import exposure
from screen import *

def draw(p,r):
    q=[]
    for v,A in zip(p,base.free):
        w=v[:]
        for _ in range(100000):
            for t,k in zip(A,r.sample(A,len(A))):w[t]=v[k]
            if not any(a==b for a,b in zip(w,w[1:])):break
        else:raise RuntimeError('draw cap')
        q.append(w)
    return q

def cdf(n,k,p):
    return math.fsum(math.exp(math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)
                              +i*math.log(p)+(n-i)*math.log1p(-p)) for i in range(k+1))

def invert(n,k,y):
    lo,hi=0.,1.
    for _ in range(45):
        x=(lo+hi)/2
        if cdf(n,k,x)<y:hi=x
        else:lo=x
    return (lo+hi)/2

def bank(p):
    rows=[]
    n=19999
    for i in range(n):
        q=draw(p,rng('reference',i))
        rows.append([*stats(check(q))[:3],*exposure(q)[1]])
    interval=[]
    for d in [1,2]:
        k=sum(x[0]>=d for x in rows)
        interval.append([k,invert(n,k-1,.9975),invert(n,k,.0025)])
    statsbank=[summary(x,y) for x,y in zip([*stats(check(p))[:3],*exposure(p)[1]],zip(*rows))]
    print(statsbank[0],interval,flush=True)
    save('bank',dict(rows=statsbank,interval=interval))

def doses(p):
    h=base.hist(p)
    cells={}
    cases=['none','reverse','forward','joined','two']
    total={k:Counter() for k in cases}
    highest=0
    for i,j in pairs:
        C=h[i].keys() & h[j].keys()
        if len(C)<3 or not any(h[j][b]>=2 for b in C):continue
        arm=f'dose-{i}-{j}'
        result={k:Counter() for k in cases}
        for rep in range(64):
            q=draw(p,rng(arm,rep))
            for k in cases:
                if k=='none':w=q
                else:
                    w,pl,attempt=plant(q,rng(arm+'-'+k,rep),1+int(k=='two'),
                                        -1 if k=='forward' else 1,(i,j),k=='joined')
                    highest=max(highest,attempt)
                    assert pl[0][:2]==(i,j)
                s=score(check(w))
                result[k][s]+=1
                total[k][s]+=1
        cells[names[i]+'-'+names[j]]=result
    print(len(cells),highest,total)
    save('dose',dict(cells=cells,total=total,maxtry=highest))

if __name__=='__main__':
    p=base.load()
    start=time.monotonic()
    bank(p)
    print(time.monotonic()-start,flush=True)
    doses(p)
    print(time.monotonic()-start)
