"""Exact conditional operating characteristics on the W508 reversal orbit."""
import bisect
import math
from collections import Counter
from screen import (inputs, scores, profiles, design, fast, select, summarize, save,
                    third_order, EPS, time)


def binom(n,k,p):
    return sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))


def binom_mc(p):
    # probability at most 99 null draws >= observed in 1,999 draws
    if p==1:
        return 0.
    return min(1.,math.fsum(math.exp(math.log(math.comb(1999,i))+i*math.log(p)
                              +(1999-i)*math.log1p(-p)) for i in range(100)))


def orbit(rows,opt):
    weights=fast(design(rows),opt)
    Nt=sum(p<5 for p,j in rows)
    n=1<<len(rows)
    details=[select(weights,m) for m in range(n)]
    ordered=sorted(v for d,v in details)
    levels={v:(n-bisect.bisect_left(ordered,v-EPS))/n for v in set(ordered)}
    mc={p:binom_mc(p) for p in set(levels.values())}
    # Split the selection and validation into small lookups.
    train={}
    held={}
    for mask,(d,v) in enumerate(details):
        hi,lo=divmod(mask,1<<Nt)
        if lo not in train or (hi,d) not in held:
            z=summarize(rows,[pair[mask>>i&1] for i,pair in enumerate(opt)],d)
            train[lo]=(d,z['falling'][0])
            ok=z['falling'][1] and z['positive']>=3
            held[hi,d]=(ok and levels[v]<=.05,mc[levels[v]] if ok else 0.)
        assert train[lo][0]==d
    return train,held


def support(rows,opt):
    deltas=[pair[0][0]-pair[0][-1] for pair in opt]
    assert all(abs(v)>EPS for v in deltas)
    ideal=[sum(1<<i for i,((p,j),v) in enumerate(zip(rows,deltas))
               if (third_order(d,j)[0]==0)==(v<0)) for d in range(4)]
    return ideal,list(map(abs,deltas))


def bitcount(v):
    return bin(v).count('1')


def table(rows,opt):
    train,held=orbit(rows,opt)
    ideal,mags=support(rows,opt)
    nt=len(train)
    matrix=[]
    for d,mode in enumerate(ideal):
        states=[]
        for err in range(1<<len(rows)):
            hi,lo=divmod(mode^err,nt)
            win,fall=train[lo]
            yes,prob=held[hi,d]
            ok=win==d and fall
            states.append((win==d,ok and yes,prob if ok else 0.))
        if d==0:
            matrix=states
        else:
            assert states==matrix
    # Successful orientation sets must be closed under correcting any wrong row.
    for e,z in enumerate(matrix):
        for i in range(len(rows)):
            if (e>>i)&1:
                assert all(a<=b+EPS for a,b in zip(z,matrix[e^(1<<i)]))
    return matrix,train,held,ideal,mags


def probabilities(qs):
    v=[1.]
    for q in qs:
        v=[p*q for p in v]+[p*(1-q) for p in v]
    return v


def evaluate(qs,tables,check=False):
    matrix,train,held,ideal,mags=tables
    probs=probabilities(qs)
    result=[math.fsum(p*z[i] for p,z in zip(probs,matrix)) for i in range(3)]
    if check:
        # Alternative summation over parity-conditioned training and held flips.
        n=int(math.log2(len(train)))
        idx=ideal[0]
        ptrain=probabilities(qs[:n])
        pheld=probabilities(qs[n:])
        lo=idx%len(train)
        hi=idx//len(train)
        selection=sum(ptrain[m^lo] for m,(d,f) in train.items() if d==0)
        passed=sum(ptrain[m^lo] for m,(d,f) in train.items() if d==0 and f)
        ref=[selection]+[passed*sum(p*held[k^hi,0][i] for k,p in enumerate(pheld))
                         for i in (0,1)]
        assert all(abs(a-b)<EPS for a,b in zip(result,ref))
    return result


def boundary(fn,a,b,target):
    assert fn(a)<=target<=fn(b)
    for _ in range(44):
        m=(a+b)/2
        if fn(m)<target:
            a=m
        else:
            b=m
    return (a+b)/2


def upper_bound(rows,ideal):
    n=len(rows)
    obs=n-min(map(bitcount,ideal))
    freq=Counter(bitcount(e) for e in range(1<<n)
                 if n-min(bitcount(e^m^ideal[0]) for m in ideal)<=obs)
    even=sum(j%2==0 for p,j in rows)
    odd=n-even
    check=Counter()
    for a in range(even+1):
        for b in range(odd+1):
            if max(a,even-a)+max(b,odd-b)<=obs:
                check[a+b]+=math.comb(even,a)*math.comb(odd,b)
    assert freq==check
    return boundary(lambda q:1-sum(c*(1-q)**k*q**(n-k) for k,c in freq.items()),.5,1,.95)


if __name__=='__main__':
    start=time.perf_counter()
    x,rows,_=inputs()
    opt=profiles(rows,scores(x))
    tables=table(rows,opt)
    mags=tables[-1]
    def law1(q):
        return [q]*len(rows)
    def law2(log_r):
        return [1/(1+2**(-log_r*z)) for z in mags]
    report=dict(q_upper=upper_bound(rows,tables[-2]))
    for tag,law,grid in [('q',law1,[.5,.6,.7,.8,.9,.95,1]),
                         ('log2_r',law2,[0,1,2,3,4,6,8,12,float('inf')])]:
        report[tag]={str(v):evaluate(law(v),tables,True) for v in grid}
        report[tag+'_75']=[boundary(lambda v:evaluate(law(v),tables)[i],
                                    grid[0],1 if tag=='q' else 1024,.75) for i in (1,2)]
    save('conditional',report)
    print(report,time.perf_counter()-start)
