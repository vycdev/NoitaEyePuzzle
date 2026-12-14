"""Common-sampler test in the only surviving (cost, bins) cell.
Use W718's continuous cutoff engine and independent distinct-count audit.
"""
from collections import Counter

from model import S, M, P, base, save
from geometry import rational,splitter
from deal_domain import domain,convert,Nodes
from coverage import Occurrences,interval
from coverage_check import dates,make_forms


def cover(second,record=None,rejected=None):
    b=Nodes()
    poly=domain(S)
    seed=S*pow(M,-30,P)%P
    xs=[seed*pow(M,-d,P)%P for d in range(25000)]
    if not second:
        engine=Occurrences(xs)
    else:
        forms=[]
        x=seed
        for y in xs:
            assert x==y
            q,r=divmod(82*x,P)
            forms.append((x,P-r,1<<q))
            x=(x+(-x*5790%16807)*P)//16807
    stack=[(poly if second else convert(poly),0,0,1)]
    b.check(1)
    depths=Counter()
    area=Counter()
    steps=peak=bound=0
    sample=None
    while stack:
        shape,k,l,r=stack.pop()
        b.check()
        while k<31:
            steps+=1
            if second:
                params=make_forms(shape)
                low,cut=dates(params,l,forms)
                if cut is None:
                    high,cut=dates(params,r,forms)
            else:
                low,cut=engine.cut(shape,l)
                if cut is None:
                    high,cut=engine.cut(shape,r)
            if cut is not None:
                if second:
                    halves=[base.clip(shape,cut,flag) for flag in (True,False)]
                    assert all(base.area(poly)>0 for poly in halves)
                else:
                    halves=[child for _,child in splitter(P)(shape,*cut)]
                    assert len(halves)==2
                stack.extend((child,k,l,r) for child in halves)
                b.check(2)
                break
            peak=max(peak,low[1]-l,high[1]-r)
            bound=max(bound,high[1])
            if second:
                pairs=[(u,v) for u,v in zip(low,high) if u<v]
                if not pairs:
                    break
                assert len(pairs)==1 or pairs[0][1]>=pairs[1][0]
                l,r=pairs[0][0],pairs[-1][1]
            else:
                w=interval(low,high)
                if w is None:
                    break
                l,r=w[0],w[1]+1
            k+=1
        if k==31 or cut is None:
            depths[k]+=1
            polygon=shape if second else rational(shape)
            area[k]+=2*base.area(polygon)
            if k<30 and rejected is not None:
                rejected.append(polygon)
            if k>=30 and record is not None:
                record.append((polygon,l,r))
            if k>=30 and sample is None:
                a,c=base.center(polygon)
                sample=[str(a),str(c),k,l,r]
    assert sum(area.values())==2*base.area(poly)
    row=dict(check=second,depths=depths,nodes=b.nodes,peak=peak,horizon=bound,steps=steps,
             area={k:str(v) for k,v in area.items()},witness=sample,time=b.report())
    print(second,depths,{k:float(v) for k,v in area.items()},sample,b.report(),flush=True)
    return row


def run():
    passes=[cover(v) for v in (False,True)]
    assert passes[0]['area']==passes[1]['area']
    save('shared',passes)


if __name__=='__main__':
    run()
