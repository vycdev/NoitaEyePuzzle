"""Finite conditional phase law with two blocks. Compare to censored hazards."""
from collections import Counter
import json
from itertools import product,accumulate
from math import sqrt,log,exp,fsum
from random import Random
from time import perf_counter
import screen as sc
import dependence as dep
import replay

WEIGHTS=[1,1.5,2,3,4,8,16,'inf']


def masses(hist,t):
    top=max(hist)
    return {h:c*exp((h-top)*t) for h,c in hist.items()}


def upper(hist,obs,threshold):
    if obs==max(hist):
        return None
    lo,hi=-40.,40.
    for _ in range(80):
        mid=(lo+hi)/2
        dist=masses(hist,mid)
        p=fsum(x for h,x in dist.items() if h<=obs)/fsum(dist.values())
        if p<threshold:
            hi=mid
        else:
            lo=mid
    return exp(hi)


def power(hist,accepted,w):
    if w=='inf':
        return accepted[max(hist)]/hist[max(hist)]
    dist=masses(hist,log(w))
    return fsum(x*accepted[h]/hist[h] for h,x in dist.items())/fsum(dist.values())


def orbit(bodies,groups,width,view):
    ds=range(2,min(width,9))
    shift=int(width==26)
    rows={d:list(dep.viewrows(groups[d],view)) for d in ds}
    blocks=[]
    for block in (0,1):
        block_table=[]
        for h in range(width):
            counts=[sum(k for g,k,i in rows[d] if g==block and
                        (i+shift-h)%width>=width-d) for d in ds]
            block_table.append(list(accumulate(counts)))
        blocks.append(block_table)
    combined=[[a+b for a,b in zip(u,v)] for u,v in product(*blocks)]
    # Independently test endpoints against successive boundaries in physical rows.
    events=[]
    for d in ds:
        for _,k,points in groups[d]:
            for b,i in points:
                if view=='first' and (b,i)!=min(points):
                    continue
                a=bodies[b]
                if a[i+d]==a[i] and a[i] not in a[i+1:i+d]:
                    events.append((b,i,i+d))
    for pair,row in zip(product(range(width),repeat=2),combined):
        check=[0]*9
        for b,i,j in events:
            if any((e+shift)%width==pair[b>=3] for e in range(i+1,j+1)):
                check[j-i]+=1
        assert list(accumulate(check))[2:2+len(ds)]==row
    n=len(combined)
    hist=[]
    standardized=[]
    for l,col in enumerate(zip(*combined)):
        dist=Counter()
        for u,v in product(*(Counter(row[l] for row in block).items() for block in blocks)):
            dist[u[0]+v[0]]+=u[1]*v[1]
        assert dist==Counter(col)
        hist.append(dist)
        denom=sqrt(n*sum(x*x for x in col)-sum(col)**2)
        standardized.append([(n*x-sum(col))/denom if denom else 0 for x in col])
    peak=list(map(max,zip(*standardized)))
    rank=[sum(v>=u-1e-12 for v in peak) for u in peak]
    windows=[]
    for i,d in enumerate(ds):
        reject=Counter(row[i] for row,r in zip(combined,rank) if 20*r<=n)
        obs=combined[0][i]
        windows.append(dict(m=d,H=obs,mean=sum(row[i] for row in combined)/n,
                            z=standardized[i][0],upper=upper(hist[i],obs,.05),
                            simultaneous=upper(hist[i],obs,.05/7),
                            power=[power(hist[i],reject,w) for w in WEIGHTS]))
    return dict(peak=peak[0],tail=rank[0],n=n,p=rank[0]/n,windows=windows)


def risks(bodies):
    masks=[]
    for d in sc.D:
        cross=hit=0
        offset=0
        for a in bodies:
            for i in range(24,len(a)-d):
                if a[i] not in a[i+1:i+d]:
                    cross |= 1<<(i+d-24+offset)
                    if a[i]==a[i+d]:
                        hit |= 1<<(i+d-24+offset)
            offset+=len(a)-24
        masks.append((cross,hit))
    return masks


def profile(risk,layout):
    return [sc.score(sc.pop(r),sc.pop(r&m),sc.pop(h),sc.pop(h&m))
            for (r,h),m in zip(risk,layout)]


def hazard(bodies,seams):
    design=sc.Design(bodies,seams)
    data=risks(bodies)
    z=[profile(data,mask) for mask in design.layouts]
    top=max(z[0])
    shift=shuffle=0
    rng=Random(45601)
    for _ in range(999):
        mask=sc.assemble([rng.choice(rot) for rot in design.rot],design.offset)
        shift+=max(profile(data,mask))>=top-1e-12
    rng=Random(45602)
    for _ in range(399):
        sample=[sc.shuffle(b,rng) for b in bodies]
        shuffle+=max(profile(risks(sample),design.layouts[0]))>=top-1e-12
    return dict(z=z,advantage=sc.advantage(z),tails=[shift,shuffle],p=[(shift+1)/1000,(shuffle+1)/400])


def main():
    start=perf_counter()
    bodies,seams=sc.load()
    physical,_=replay.physical()
    groups={d:dep.components(bodies,d) for d in sc.D}
    info=dict(weights=WEIGHTS,hazard=hazard(bodies,seams))
    for view in ['raw','first']:
        data={w:orbit(physical,groups,w,view) for w in [26,6,7]}
        info[view]=data
        for w,t in data.items():
            print(view,w,t['peak'],t['p'],t['windows'][-1])
    info['seconds']=perf_counter()-start
    print(info['hazard'],info['seconds'])
    (sc.OUT/'pool.json').write_text(json.dumps(info,indent=1)+'\n')


if __name__=='__main__':
    main()
