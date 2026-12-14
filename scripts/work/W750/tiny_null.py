"""Brute-force all seeds against every compatible tiny negative sign cell."""
import json
from fractions import Fraction as F
import numpy as np
from model import OUT,Budget,base,save
from geometry import splitter
from deal_domain import convert

P=167
PERIOD=166


def patterns(x,n):
    # Clip only the nine *observed* index constraints first.
    polygon=[(F(0),F(0)),(F(1),F(0)),(F(0),F(1))]
    for j in range(82,73,-1):
        x=x*5%P
        r=j*x%P
        polygon=base.clip(polygon,(x,P,P-r),2*r>P)
    active=[(convert(polygon),b'')]
    divide=splitter(P)
    for i in range(PERIOD):
        state=pow(5,i+1,P)
        q,r=divmod((n-1)*state,P)
        active=[(sub,order+bytes([q+high])) for region,order in active
                for high,sub in divide(region,state,P-r)]
    return [word for _,word in active]


def endings(words,n):
    # Literal all-seed first-arrival times over one full period.
    labels=np.frombuffer(b''.join(words),np.uint8).reshape(-1,PERIOD)
    b=np.arange(len(words))
    times=np.empty((len(words),n),dtype=np.int16)
    times.fill(3*PERIOD)
    final=np.empty((len(words),PERIOD,3),dtype=np.int16)
    bins=np.empty_like(final)
    for i in range(2*PERIOD-1,-1,-1):
        times[b,labels[:,i%PERIOD]]=i+1
        if i<PERIOD:
            assert times.min()>i
            order=np.argsort(times,axis=1)[:,-3:]
            bins[:,i,:]=order
            arrived=np.take_along_axis(times,order,axis=1)
            final[:,i,:]=np.where(arrived>i+PERIOD,-1,arrived%PERIOD)
    reachable=np.zeros((len(words),PERIOD),dtype=bool)
    batch=b[:,None]
    for h in ([0] if n==82 else range(1,5)):
        for f in (0,1):
            t=np.broadcast_to(np.arange(PERIOD),(len(words),PERIOD))
            for j in range(38):
                hold=[-1,0,82,j,82-j][h]
                rank=2-f-(bins[:,:,2]==hold).astype(np.int32)
                if f:
                    rank-=(bins[:,:,1]==hold)
                advance=np.take_along_axis(final,rank[:,:,None],axis=2)[:,:,0]
                t=np.where(t<0,-1,advance[batch,t])
                if j+1 in (27,28,30,31,37,38):
                    a=j+1 if j+1 in (27,30,37) else j
                    for g in (a-1,a,81,82):
                        bi,bj=np.nonzero(t>=0)
                        reachable[bi,(t[bi,bj]+g)%PERIOD]=True
    return reachable


def run():
    b=Budget()
    mini=json.loads((OUT/'matched0.json').read_text())['mini']
    log={pow(5,i,P):i for i in range(PERIOD)}
    targets=[x[0] for x in mini if len(x)==5]
    assert len(targets)==32 and len(log)==PERIOD
    stats=[]
    for n in (82,83):
        cases={x:patterns(x,n) for x in targets}
        words=sorted(set().union(*cases.values()))
        ix={w:i for i,w in enumerate(words)}
        reach=np.concatenate([endings(words[i:i+256],n) for i in range(0,len(words),256)])
        for x,data in cases.items():
            assert not any(reach[ix[w],log[x]] for w in data)
        counts=[len(cases[x]) for x in targets]
        stats.append(dict(n=n,distinct=len(words),cells=counts))
        print(n,len(words),sum(counts),b.report(),flush=True)
    save('tiny_null',dict(targets=targets,stats=stats,time=b.report()))


if __name__=='__main__':
    run()
