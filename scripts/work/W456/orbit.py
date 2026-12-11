"""Exact conditional return-spectrum preserving suffix rotations."""
from collections import Counter
import json
from itertools import product
from math import prod
from random import Random
from time import perf_counter
import screen as sc
import replay


def paths(a):
    result=[[] for _ in sc.D]
    for i,x in enumerate(a):
        if x in a[i+1:i+9]:
            d=1+a[i+1:i+9].index(x)
            if d==1:
                return None
            result[d-2].append((i,i+d))
    return result


def last(a):
    prev={}
    full=[0]*8
    for i,x in enumerate(a):
        d=i-prev.get(x,-100)
        if d<=8:
            full[d-1]+=1
        prev[x]=i
    return full


def rotations(a,lines,strict):
    sig=list(map(len,paths(a[24:])))
    full=list(map(len,paths(a)))
    result=[]
    legal=[]
    for h in range(len(a)-24):
        b=a[:24]+a[24+h:]+a[24:24+h]
        all_paths=paths(b)
        suffix=paths(b[24:])
        ok=all_paths is not None and list(map(len,suffix))==sig and (
            not strict or list(map(len,all_paths))==full)
        alt=a[:24]+[a[24+(i+h)%(len(a)-24)] for i in range(len(a)-24)]
        distances=last(alt)
        check=distances[0]==0 and list(map(sc.pop,sc.events(alt)))==sig and (
            not strict or distances[1:]==last(a)[1:])
        assert ok==check
        if not ok:
            continue
        legal.append(h)
        values=[]
        for w in [0,6,7,42]:
            for pairs in suffix:
                if w==0:
                    values.append(sum(lines[i+24]!=lines[j+24] for i,j in pairs))
                else:
                    values.append(sum(all((i+24)//d!=(j+24)//d for d in
                                      ((6,7) if w==42 else (w,))) for i,j in pairs))
        result.append(tuple(values))
    assert legal[0]==0
    return result,legal


def convolve(rows):
    counts=Counter({0:1})
    for row in rows:
        nxt=Counter()
        for (x,a),(y,b) in product(counts.items(),Counter(row).items()):
            nxt[x+y]+=a*b
        counts=nxt
    return counts


def tail(rows,n,observed):
    counts=convolve(rows)
    assert sum(counts.values())==n
    return dict(observed=observed,mean=sum(x*c for x,c in counts.items())/n,
                p=sum(c for x,c in counts.items() if x>=observed)/n)


def run(bodies,lines,strict):
    tables,legal=zip(*(rotations(a,L,strict) for a,L in zip(bodies,lines)))
    n=prod(map(len,tables))
    design=sc.Design(*sc.load())
    z=design.measure(bodies)
    top=max(z[0])
    K=list(map(sum,zip(*[list(map(sc.pop,sc.events(a))) for a in bodies])))
    goals=[next((x for x in range(k+1) if sc.score(N,c,k,x)>=top-1e-12),k+1)
           for k,N,c in zip(K,design.N,design.C)]
    counts=Counter({(0,)*7:1})
    steps=[]
    for table in tables:
        nxt=Counter()
        for (x,a),(y,b) in product(counts.items(),Counter(r[:7] for r in table).items()):
            v=tuple(map(sum,zip(x,y)))
            if all(t<u for t,u in zip(v,goals)):
                nxt[v]+=a*b
        counts=nxt
        steps.append(len(counts))
    exact=n-sum(counts.values())
    rng=Random(45621+strict)
    sim=[0,0,0]
    for _ in range(99999):
        draw=[rng.choice(table) for table in tables]
        for j in range(3):
            totals=map(sum,zip(*(r[7*j:7*j+7] for r in draw)))
            peak=sc.peak([sc.score(N,sc.pop(m),k,x) for N,m,k,x in
                          zip(design.N,design.layouts[j],K,totals)])
            sim[j]+=peak>=sc.peak(z[j])-1e-12
    assert abs(exact/n-sim[0]/99999)<.01
    pooled=[[sum(r[:7]) for r in t] for t in tables]
    both=[[r[22] for r in t] for t in tables]
    return dict(legal=legal,sizes=list(map(len,legal)),total=n,thresholds=goals,states=steps,
                extreme=exact,p=exact/n,mc_tails=sim,mc_p=[(u+1)/100000 for u in sim],
                pooled=tail(pooled,n,sum(r[0] for r in pooled)),
                joint=tail(both,n,sum(r[0] for r in both)))


if __name__=='__main__':
    start=perf_counter()
    bodies,lines=replay.physical()
    info={}
    for strict in (False,True):
        data=run(bodies,lines,strict)
        print({k:v for k,v in data.items() if k!='legal'})
        info['full' if strict else 'suffix']=data
    info['seconds']=perf_counter()-start
    print(info['seconds'])
    (sc.OUT/'orbit.json').write_text(json.dumps(info,indent=1)+'\n')
