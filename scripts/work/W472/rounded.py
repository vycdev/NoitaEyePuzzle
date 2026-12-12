"""Attainable error upper bounds from quantized one-step likelihoods."""
from collections import Counter,defaultdict
import math, ctypes as c
from functools import lru_cache
import itertools,time
from inventory import m,generate,LABELS,split
from verify import read
from information import F


@lru_cache(16000)
def dp(schedule,inventory):
    if not schedule:
        return {0:1.},{0:1.}
    gap,score=schedule[0]
    denA=sum(n for n,d in inventory if d>1)
    if not denA:
        return {},{}
    denV=sum(n*F[d] for n,d in inventory)
    outA,outV=defaultdict(float),defaultdict(float)
    for (n,d),multiplicity in Counter(inventory).items():
        if d==1:
            continue
        remaining=list(inventory)
        remaining.remove((n,d))
        after=[(amount,min(7,last+gap)) for amount,last in remaining]
        if n>1:
            after.append((n-1,gap))
        p=n*multiplicity/denA
        q=n*multiplicity*F[d]/denV
        inc=round(8*math.log(F[d]*denA/denV)) if score else 0
        a,b=dp(schedule[1:],tuple(sorted(after)))
        for k,x in a.items():
            outA[k+inc]+=p*x
            outV[k+inc]+=q*b[k]
    return dict(outA),dict(outV)


def get(loc,counts,cut):
    schedule=tuple((min(7,y-x),x>=cut) for x,y in zip(loc,loc[1:]+[999]))
    inv=tuple(sorted((n,min(7,loc[0]+1) if x==66 else 7) for x,n in counts.items()))
    return dp(schedule,inv)


def brute():
    rng=m.stream('rounded',0)
    error=0.
    for i in range(160):
        loc=sorted(rng.sample(range(21 if i%2 else 0,35),rng.randint(1,8)))
        counts=Counter(rng.choices([66,0,1],k=len(loc)))
        for cut in (0,24):
            u,v=get(loc,counts,cut)
            a,b=Counter(),Counter()
            for word in set(itertools.permutations(counts.elements())):
                p=q=1.
                total=0
                remaining=counts.copy()
                last={66:-1}
                for t,x in zip(loc,word):
                    def factor(z):
                        d=t-last.get(z,-30)
                        return 20 if d>6 else (d-1)*3
                    if not factor(x):
                        break
                    pa=remaining[x]/sum(n for y,n in remaining.items() if factor(y))
                    pv=remaining[x]*factor(x)/sum(n*factor(y) for y,n in remaining.items())
                    p*=pa
                    q*=pv
                    if t>=cut:
                        total+=round(8*math.log(pv/pa))
                    remaining[x]-=1
                    last[x]=t
                else:
                    a[total]+=p
                    b[total]+=q
            for obj,saved in ((a,u),(b,v)):
                assert obj.keys()==saved.keys()
                error=max([error]+[abs(obj[k]-saved[k]) for k in obj])
    assert error<1e-10
    return error


overlap=c.CDLL('generated/work_W472/convolve.dylib').overlap
D=c.c_double
overlap.restype=D
overlap.argtypes=[c.c_int,c.POINTER(c.c_int),c.POINTER(D),c.POINTER(D),c.POINTER(D)]


def error(laws):
    a,b,lengths=[],[],[]
    for p,q in sorted(laws,key=lambda pair:len(pair[0])):
        if len(p)==1:
            continue
        u,v=sum(p.values()),sum(q.values())
        lo,hi=min(p),max(p)
        lengths.append(hi-lo+1)
        a.extend(p.get(j,0.)/u for j in range(lo,hi+1))
        b.extend(q.get(j,0.)/v for j in range(lo,hi+1))
    miss=D()
    n=len(lengths)
    value=overlap(n,(c.c_int*n)(*lengths),(D*len(a))(*a),(D*len(b))(*b),c.byref(miss))
    assert miss.value<1e-10
    return value,miss.value


def evaluate(raw,parent):
    groups=[[],[]]
    for row in split(raw):
        sites=defaultdict(list)
        for i,x in enumerate(row):
            sites[parent[x]].append(i)
        for positions in sites.values():
            counts=Counter(row[i] for i in positions)
            if (max(counts.values())==1 or all(y-x>6 for x,y in zip(positions,positions[1:]))) and (
                    66 not in counts or positions[0]>=6):
                continue
            for g,cut in zip(groups,[0,24]):
                g.append(get(positions,counts,cut))
    return list(map(error,groups))


def run():
    start=time.perf_counter()
    report=dict(tiny=brute())
    print(report,flush=True)
    for lang in ['EN','FI']:
        meta,src=m.plants.source(lang)
        phase='inv'+lang+'fresh'
        data={law:[] for law in LABELS}
        log=Counter()
        for i in range(256):
            parents={}
            packets=generate(phase,i,src,meta['top'],log,parents)
            for law in LABELS:
                name=law+'panelV'
                data[law].append(evaluate(packets[name],parents[name]))
            if (i+1)%16==0:
                print(lang,i+1,dp.cache_info(),time.perf_counter()-start,flush=True)
        for law,rows in data.items():
            ref=read('information')[lang+law]
            for j in (0,1):
                assert sum(r[j][0] for r in rows)/256+1e-10>=ref['lower']
            report[lang+law]=dict(full=sum(r[0][0] for r in rows)/256,
                suffix=sum(r[1][0] for r in rows)/256,maxLoss=max(v[1] for r in rows for v in r))
            print(lang,law,report[lang+law],flush=True)
    m.save('rounded',report)


if __name__=='__main__':
    run()
