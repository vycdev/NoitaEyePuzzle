"""Follow-up 7. Exact two-dimensional comparison for each prescribed schedule."""
from bisect import bisect_left
from collections import Counter
import json
import sys
from model import S, M, P, OUT, base, save, holds
from geometry import rational,splitter
from deal_domain import domain,convert,Nodes
from coverage import Occurrences,compare
from coverage_check import make_forms

TABLE=S*pow(M,-30,P)%P
CELLS=[(k,h,f) for k in (30,31) for h in ('zero','top','row','reflected') for f in (0,1)]


def first(index,poly,e,h,f):
    """Enclose the eligible arrival rank from an index of possible first dates."""
    possible=[]
    definite=[]
    uncertain=[]
    for label,(keys,entries) in enumerate(index):
        if label==h:
            continue
        i=bisect_left(keys,e)
        early=None
        while i<len(keys) and keys[i]<e+4096:
            t,x,c,bit=entries[i]
            flag=compare(poly,x,c)
            if flag==bit:
                break
            if flag<0 and early is None:
                early=(t,x,c)
            i+=1
        else:
            t=e+4096
        definite.append(t)
        if early is not None:
            uncertain.append((early,t))
            possible.append(early[0])
        else:
            possible.append(t)
    left=sorted(possible)[81-f]
    right=sorted(definite)[81-f]
    if left!=right:
        for (u,x,c),end in uncertain:
            if u<=left<end:
                return None,(x,c)
        raise AssertionError
    if left>=e+4096:
        raise TimeoutError('rank')
    return left+1,None


def count(table,poly,e,h,f):
    """Second route. Walk each possible draw and bracket distinct counts."""
    certain=possible=0
    mask=~(1<<h) if h>=0 else -1
    unresolved=[]
    for lag in range(e,e+4096):
        x,c,bit=table[lag]
        low=high=False
        for a,b,d in poly:
            v=x*a+b-c*d
            low |= v<0
            high |= v>0
        assert low or high
        if low and high:
            possible |= bit*3
            unresolved.append((bit*3,x,c))
        else:
            value=bit<<high
            certain |= value
            possible |= value
        if (possible&mask).bit_count()>=82-f:
            if (certain&mask).bit_count()>=82-f:
                return lag+1,None
            for both,q,t in reversed(unresolved):
                if both&mask&~certain:
                    return None,(q,P,t)
            raise AssertionError
    raise TimeoutError('count')


def measure(poly,table,k,policy,f,b,alt,record=None):
    original=2*base.area(poly)
    hseq=holds(k,policy)
    stack=[(poly if alt else convert(poly),0,0,1)]
    areas=Counter()
    parts=Counter()
    max_scan=horizon=widest=0
    sample=None
    starts=set()
    b.check(1)
    while stack:
        b.check()
        shape,i,l,r=stack.pop()
        forms=make_forms(shape) if alt else shape
        while i<k:
            h=hseq[k-1-i]
            fn=count if alt else first
            u,cut=fn(table,forms,l,h,f)
            if cut is None:
                v,cut=fn(table,forms,r,h,f)
            if cut is not None:
                if alt:
                    children=[base.clip(shape,cut,side) for side in (True,False)]
                    assert all(base.area(child)>0 for child in children)
                else:
                    children=[c for _,c in splitter(P)(shape,*cut)]
                    assert len(children)==2
                stack.extend((child,i,l,r) for child in children)
                b.check(2)
                break
            assert u<=v
            max_scan=max(max_scan,u-l,v-r)
            horizon=max(horizon,v)
            widest=max(widest,v-l-1)
            if u==v:
                break
            l,r=u,v
            i+=1
        if i==k or cut is None:
            region=shape if alt else rational(shape)
            areas[i]+=2*base.area(region)
            parts[i]+=1
            if i==k:
                if record is not None:
                    record.append((region,l,r))
                starts.update(range(30+l,30+r))
                if sample is None:
                    sample=list(map(str,base.center(region)))+[l,r]
    assert sum(areas.values())==original
    return dict(cell=[k,policy,f],parts=parts,max_scan=max_scan,span=horizon,wide=widest,
                areas={i:str(v) for i,v in areas.items()},full=float(areas[k]),
                sample=sample,starts=base.ranges(starts))


def run(alt):
    b=Nodes()
    poly=domain(S)
    x=TABLE
    if alt:
        xs=[]
        for i in range(25000):
            q,r=divmod(82*x,P)
            xs.append((x,P-r,1<<q))
            x=(x+(-x*5790%16807)*P)//16807
    else:
        xs=Occurrences([TABLE*pow(M,-i,P)%P for i in range(25000)]).index
    data=[]
    for cell in CELLS:
        row=measure(poly,xs,*cell,b,alt)
        data.append(row)
        print(alt,cell,row['parts'],row['full'],row['starts'],b.report(),flush=True)
    save('counts' if alt else 'dates',dict(results=data,nodes=b.nodes,time=b.report()))


def compare_results():
    a,b=[json.loads((OUT/(k+'.json')).read_text()) for k in ('dates','counts')]
    for x,y in zip(a['results'],b['results'],strict=True):
        assert all(x[k]==y[k] for k in ('cell','areas','starts'))
    print('all areas and starts match')


if __name__=='__main__':
    if sys.argv[1]=='check':
        compare_results()
    else:
        run(sys.argv[1]=='counts')
