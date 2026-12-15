"""Fresh calibration of the frozen one-block rankings. No Eye selection here."""
from common import *
from decimal import Decimal, localcontext
import math
import single
import json
from time import perf_counter

TRIALS=10000
LABELS=(*ARMS,"one_edit","one_exact","variable","mixed","extra")
THRESH=(1,8)


def prepare(lang,law,i):
    (edited,continuous,raw),key,plants,draws,retries=sample(lang,law,i,"confirm")
    one=raw[:]
    exact=raw[:]
    extra=[r[:] for r in edited]
    p,a,q,b,j=draws[0]
    one[q]=edited[q]
    exact[q]=continuous[q]
    size=len(W.TEXT[lang][1])
    rng=stream("confirm","extra",lang,law,i)
    h=rng.choice([z for z in range(10,34) if z!=j])
    extra[q][b+h-1]=(extra[q][b+h-1]+rng.randint(1,size-1))%size
    rng=stream("confirm","variable",lang,law,i)
    variable=[r[:] for r in raw]
    mixed=[r[:] for r in raw]
    var=[]
    for idx,(p,_,q,_,_) in enumerate(draws):
        n=rng.randrange(25,49)
        a=b=0
        while a==b:
            a=rng.randrange(50,L[p]-n+2)
            b=rng.randrange(50,L[q]-n+2)
        j=rng.randrange(10,n-10)
        seq=raw[p][a-1:a+n-1]
        mixed[q][b-1:b+n-1]=seq
        seq[j]=(seq[j]+rng.randint(1,size-1))%size
        variable[q][b-1:b+n-1]=seq
        if idx<2:
            mixed[q][b-1:b+n-1]=seq
        if p>q:
            p,a,q,b=q,b,p,a
        var.append((p,a,q,b,n,j))
    sets=(edited,continuous,raw,one,exact,variable,mixed,extra)
    truth=(plants,plants,[],plants[:1],plants[:1],var,var,plants)
    for tx,loc,num in zip(sets,truth,([1]*4,[0]*4,[],[1],[0],[1]*4,[1,1,0,0],[2,1,1,1])):
        for (p,a,q,b,n,j),count in zip(loc,num):
            changed=[k for k in range(n) if tx[p][a+k-1]!=tx[q][b+k-1]]
            assert len(changed)==count and all(10<=k<n-10 for k in changed)
            assert not count or j in changed
    return key,zip(LABELS,sets,truth)


def classify(tx,loc,tag,rows,hits):
    plain,inside=choose(rows,hits)
    bad={(p,a,q,b) for p,a,q,b in plain if tx[p][a-1]!=tx[q][b-1]}
    order=single.rank(rows,inside)
    plain_error=int(bool(bad))
    stats=dict(packets=1,plain_error=plain_error,
               nonempty=0,useful=0,wrong=0,error=0,other=0,short=0,from_extra=0)
    if not order:
        return stats,stats
    neg,floor,p,a,q,b=order[0]
    pick={(p,a+j,q,b+j) for j in range(8)}
    assert pick<=inside
    nerr=len(bad&pick)
    window=next(((s,n) for u,s,v,t,n,j in loc if (p,q,b-a)==(u,v,t-s)),None)
    useful=not nerr and bool(window and window[0]<=a and a+8<=window[0]+window[1])
    # Independent score using literal slices and all possible within-copy starts.
    assert nerr==sum(x!=y for x,y in zip(tx[p][a-1:a+7],tx[q][b-1:b+7]))
    assert useful==any((p,a,q,b)==(u,s+t,v,w+t) and tx[u][s+t-1:s+t+7]==tx[v][w+t-1:w+t+7]
                       for u,s,v,w,n,j in loc for t in range(n-7))
    out=stats.copy()
    out.update(nonempty=1,useful=int(useful),error=int(nerr>0),wrong=nerr)
    if nerr:
        if not window:
            out["other"]=1
        elif window[1]<floor:
            out["short"]=1
        else:
            assert tag=="extra" and (p,q,b-a)==(loc[0][0],loc[0][2],loc[0][3]-loc[0][1])
            out["from_extra"]=1
    return out,out if -neg>=8 else stats


def cdf(k,n,p):
    # Direct, high-precision lower tail at an endpoint above the sample proportion.
    with localcontext() as ctx:
        ctx.prec=45
        q=Decimal(1)-p
        term=Decimal(math.comb(n,k))*p**k*q**(n-k)
        s=term
        for j in range(k,0,-1):
            term=term*j*q/((n-j+1)*p)
            s+=term
            if term<s*Decimal("1e-32"):
                break
        return s


def upper(k,n):
    if not n or k==n:
        return 1.0
    prob=Decimal(1)/2400
    u=V.cp_upper(k,n,float(prob))
    target=Decimal(u)
    eps=Decimal("1e-9")
    assert cdf(k,n,target-eps)>=prob
    assert target+eps>=1 or cdf(k,n,target+eps)<=prob
    return u


def bounds(totals):
    raw={}
    for t,table in totals.items():
        z=table["none"]
        z["nonempty_upper"]=upper(z["nonempty"],TRIALS)
        for tag,g in table.items():
            n,e=g["nonempty"],g["error"]
            if tag!="none":
                g["error_upper"]=upper(e,n)
                g["useful_lower"]=1-upper(TRIALS-g["useful"],TRIALS)
                g["raw_precision"]=bool(n and e*20<=n)
                g["raw_useful"]=5*g["useful"]>=TRIALS
                g["raw_halving"]=2*e<=g["plain_error"]
        a,b=table["interrupted"],table["uninterrupted"]
        raw[t]=dict(observed=a["raw_precision"] and b["raw_precision"] and a["raw_useful"]
                    and a["raw_halving"] and z["nonempty"]*100<=TRIALS,
                    conservative=a["error_upper"]<=.05 and b["error_upper"]<=.05 and
                    a["useful_lower"]>=.20 and a["raw_halving"] and z["nonempty_upper"]<=.01)
    return raw


def case(lang,law,deadline):
    start=perf_counter()
    totals={t:{k:Counter() for k in LABELS} for t in THRESH}
    for i in range(TRIALS):
        if perf_counter()>=deadline:
            raise TimeoutError
        key,samples=prepare(lang,law,i)
        for tag,tx,loc in samples:
            rows=encode(law,key,tx,i<25)
            hits=scan(rows)
            scores=classify(tx,loc,tag,rows,hits)
            for t,stats in zip(THRESH,scores):
                totals[t][tag].update(stats)
        if i in (99,2499,4999,7499):
            print(lang,law,i+1,round(perf_counter()-start,1),flush=True)
    tests=bounds(totals)
    elapsed=round(perf_counter()-start,3)
    print(lang,law,tests,elapsed,flush=True)
    save("confirm-"+lang+"-"+law+".json",dict(totals=totals,tests=tests,seconds=elapsed))


if __name__=="__main__":
    # Supply the common remaining allowance if starting the language runs at different times.
    deadline=perf_counter()+(int(sys.argv[2]) if len(sys.argv)>2 else 1800)
    for lang,law in CELLS:
        if len(sys.argv)<2 or lang==sys.argv[1]:
            case(lang,law,deadline)
