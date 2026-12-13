"""Finite conditional distribution for an exponential turn preference."""
from screen import *
from itertools import permutations, product
from math import factorial, prod, sqrt
from functools import lru_cache

def convolve(p,q):
    r=Counter()
    for i,a in p.items():
        for j,b in q.items():
            r[i+j]+=a*b
    return r

@lru_cache(None)
def block(seq,left,right,eligible):
    # First/last two neighbors are included when available, even if masked.
    # eligible is -1 outside the free segment or 0/1 within it.
    bank=Counter(seq)
    hist=Counter()
    def visit(a,b,i,count):
        if i==len(seq)+len(right):
            hist[count]+=1
            return
        movable=i<len(seq)
        for c in (bank if movable else [right[i-len(seq)]]):
            if (movable and not bank[c]) or b==c:
                continue
            e=eligible[i]
            if e!=-1 and e!=(a!=c):
                continue
            if movable:
                bank[c]-=1
            visit(b,c,i+1,count+int(e==1 and (b-a)*(c-b)<0))
            if movable:
                bank[c]+=1
    visit(*([None]*(2-len(left))+list(left)),0,0)
    return hist

def literal(x,a,b,l,h):
    hist=Counter()
    mid=x[l:h]
    for perm in permutations(mid):
        y=x[:l]+list(perm)+x[h:]
        if any(y[j]==y[j-1] for j in range(max(l,1),min(h+1,len(x)))):
            continue
        count=0
        for j in range(max(a,l-2),min(b-2,h)):
            u,v,w=y[j:j+3]
            if (u==w)!=(x[j]==x[j+2]):
                break
            if u!=w:
                count+=v!=sorted((u,v,w))[1]
        else:
            hist[count]+=1
    m=prod(factorial(i) for i in Counter(mid).values())
    assert all(v%m==0 for v in hist.values())
    return Counter({k:v//m for k,v in hist.items()})

def moments(p):
    z=sum(p.values())
    mu=Fraction(sum(i*v for i,v in p.items()),z)
    return mu,Fraction(sum(i*i*v for i,v in p.items()),z)-mu**2

def distribution(packet,segs,step=7,audit=False):
    poly=Counter({0:1})
    mu=var=0
    sizes=[]
    for x,runs in zip(packet,segs):
        for a,b in runs:
            for l in range(a,b,step+2):
                h=min(l+step,b)
                left=x[max(0,l-2):l]
                right=x[h:h+2]
                seq=x[l:h]
                chart=sorted(set(left+seq+right))
                left,seq,right=[tuple(chart.index(v) for v in part) for part in (left,seq,right)]
                e=tuple(int(x[j]!=x[j-2]) if a+2<=j<b else -1
                        for j in range(l,h+len(right)))
                p=block(tuple(sorted(seq)),left,right,e)
                if audit:
                    assert p==literal(x,a,b,l,h)
                assert p
                poly=convolve(poly,p)
                m,v=moments(p)
                mu+=m
                var+=v
                sizes.append(sum(p.values()))
    assert moments(poly)==(mu,var)
    return poly,sizes

def tiny():
    x=[2,1,2,3,4,0,1,3,0,2,4,3,2,4]
    p,_=distribution([x],[[(1,13)]],3,True)
    groups=[range(1,4),range(6,9),range(11,13)]
    q=Counter()
    for z in product(*(set(permutations(x[i] for i in g)) for g in groups)):
        y=x.copy()
        for g,v in zip(groups,z):
            y[g.start:g.stop]=v
        if any(u==v for u,v in zip(y,y[1:])):
            continue
        if any((y[i]==y[i+2])!=(x[i]==x[i+2]) for i in range(1,11)):
            continue
        q[sum(y[i]!=y[i+2] and (y[i]<y[i+1])!=(y[i+1]<y[i+2]) for i in range(1,11))]+=1
    assert p==q and len(p)>1
    return q

def upper(p,t):
    return Fraction(sum(v for i,v in p.items() if i>=t),sum(p.values()))

def summarize(x,audit=False):
    obs=ratio(check(x))[0]
    p,sizes=distribution(x,segments,audit=audit)
    assert obs in p
    tail=upper(p,obs)
    r=dict(obs=obs,p=float(tail),hit=tail<=Fraction(1,100))
    if audit:
        m,v=moments(p)
        critical=min(i for i in range(min(p),max(p)+2) if upper(p,i)<=Fraction(1,100))
        def weight(a,b):
            return {i:c*a**(i-min(p))*b**(max(p)-i) for i,c in p.items()}
        # Exact rational comparisons on a grid with spacing 1e-8.
        def allowed(a):
            return 1-upper(weight(a,10**8),obs+1)>=Fraction(1,20)
        lo,hi=0,10**8
        assert obs<max(p)
        while allowed(hi):
            hi*=2
        while hi-lo>1:
            mid=(lo+hi)//2
            if allowed(mid):
                lo=mid
            else:
                hi=mid
        assert allowed(lo) and not allowed(hi)
        r.update(histogram=dict(sorted(p.items())),blocks=len(sizes),arrangements=sum(p.values()),
                 mean=float(m),sd=sqrt(v),critical=critical,bound=[lo/1e8,hi/1e8],
                 power={a/b:float(upper(weight(a,b),critical))
                        for a,b in [(1,1),(11,10),(5,4),(3,2),(2,1)]})
    return r

if __name__=='__main__':
    start=time.monotonic()
    report={'tiny':dict(tiny())}
    for arm in ['neg','pos']:
        cases=[]
        for i in range(24):
            x=shuffle(rng('local-'+arm,i))
            if arm=='pos':
                plant(x)
            cases.append(summarize(x))
        report[arm]=cases
        report[arm+'_hits']=sum(v['hit'] for v in cases)
        print(arm,report[arm+'_hits'],flush=True)
    if report['neg_hits']<=2 and report['pos_hits']>=18:
        report['eye']=summarize(eye,True)
        print({k:v for k,v in report['eye'].items() if k not in ('histogram','arrangements')})
    report['seconds']=time.monotonic()-start
    (OUT/'conditional.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['seconds'])
