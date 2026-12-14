"""Reclassify exactly the complement of the forced-free successes.
Both modes allow a fresh hold and a fresh final rule each row.
"""
from collections import Counter
import json
from model import S,P,M,OUT,base,save
from shared import cover
from prescribed import TABLE,first,count,make_forms
from coverage import Occurrences
from geometry import rational,splitter
from deal_domain import convert,Nodes,domain


def extra(alt):
    b=Nodes()
    no=[]
    prior=cover(alt,rejected=no)
    assert 30 not in prior['depths']
    shapes=[(v if alt else convert(v),0,0,1) for v in no]
    b.check(len(shapes))
    if alt:
        xs=[]
        x=TABLE
        for i in range(25000):
            q,r=divmod(82*x,P)
            xs.append((x,P-r,1<<q))
            x=(x+(-x*5790%16807)*P)//16807
    else:
        xs=Occurrences([TABLE*pow(M,-i,P)%P for i in range(25000)]).index
    areas=Counter()
    parts=Counter()
    peak=horizon=0
    hits=[]
    while shapes:
        shape,k,l,r=shapes.pop()
        b.check()
        params=make_forms(shape) if alt else shape
        while k<31:
            fn=count if alt else first
            intervals=[]
            for f in (1,0,-1):
                u,cut=fn(xs,params,l,-1,f)
                if cut is not None:
                    break
                v,cut=fn(xs,params,r,-1,f)
                if cut is not None:
                    break
                assert u<=v
                if u==v:
                    # At this common first date both nested windows
                    # already have the identical set, so every later rank agrees.
                    break
                peak=max(peak,u-l,v-r)
                horizon=max(horizon,v)
                intervals.append((u,v))
            if cut is not None:
                if alt:
                    children=[base.clip(shape,cut,side) for side in (True,False)]
                    assert all(base.area(child)>0 for child in children)
                else:
                    children=[c for _,c in splitter(P)(shape,*cut)]
                    assert len(children)==2
                b.check(2)
                shapes.extend((child,k,l,r) for child in children)
                break
            if not intervals:
                break
            assert all(y[0]<=x[1] for x,y in zip(intervals,intervals[1:]))
            l,r=intervals[0][0],intervals[-1][1]
            k+=1
        if k==31 or cut is None:
            v=shape if alt else rational(shape)
            areas[k]+=2*base.area(v)
            parts[k]+=1
            if k>=30:
                hits.append((k,v,l,r))
    assert sum(areas.values())==sum(2*base.area(v) for v in no)
    print(alt,parts,{k:float(v) for k,v in areas.items()},len(hits),b.report(),flush=True)
    return dict(areas={k:str(v) for k,v in areas.items()},parts=parts,nodes=b.nodes,
        peak=peak,horizon=horizon,time=b.report()),hits


if __name__=='__main__':
    data=[extra(alt)[0] for alt in (False,True)]
    assert data[0]['areas']==data[1]['areas']
    save('mixed_domain',data)
