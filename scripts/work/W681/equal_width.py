"""Last two rows under arbitrary independent points in the setup triangle."""
from math import gcd
import time
from common import S,A,P,save
from imports import load
from rounding import sweep,budget,MAX_CELLS,START


def divide(vertices,x,c):
    # Homogeneous integer coordinates for a,b,1. No fitting or tolerance.
    signed=[x*a+P*b-c*z for a,b,z in vertices]
    if min(signed)>=0:
        yield 1,vertices
        return
    if max(signed)<=0:
        yield 0,vertices
        return
    parts=[[],[]]
    old=vertices[-1]
    old_val=signed[-1]
    for v,val in zip(vertices,signed):
        if val*old_val<0:
            raw=tuple(val*y-old_val*z for y,z in zip(old,v))
            k=gcd(*raw)*(1 if raw[-1]>0 else -1)
            cross=tuple(y//k for y in raw)
            assert cross[2]>0 and x*cross[0]+P*cross[1]==c*cross[2]
            for part in parts:
                part.append(cross)
        if val>=0:
            parts[1].append(v)
        if val<=0:
            parts[0].append(v)
        old,old_val=v,val
    yield from enumerate(parts)


def full(record):
    s,n=record['end'],record['bins']
    limit=record['first_impossible_by_gap']-1
    leaves=set()
    active=[([(0,0,1),(0,1,1),(1,0,1)],None,0)]
    floors=[]
    for d in range(limit+1):
        budget()
        x=s*pow(A,-d,P)%P
        q,r=divmod((n-1)*x,P)
        floors.append(q)
        nxt=[]
        for poly,last,path in active:
            for high,child in divide(poly,x,P-r):
                value=high+q
                code=path|(high<<d)
                if value==last:
                    leaves.add(code|(2<<d))
                else:
                    nxt.append((child,value if last is None else last,code))
        active=nxt
        if not active:
            break
        if len(active)+len(leaves)>MAX_CELLS:
            raise TimeoutError('cap')
    assert not active
    paths,probes=sweep(s,n,limit,deal_constraints=False)
    assert leaves==paths
    ds=set()
    for path in paths:
        t=path.bit_length()-2
        seen=0
        for d in range(1,t):
            seen |= 1<<(floors[d]+((path>>d)&1))
            if seen.bit_count()==80:
                ds.update(range(d+1,t+1))
                break
    assert ds<=set(record['possible'])
    return dict(end=s,bins=n,paths=len(paths),probes=probes,distances=sorted(ds))


if __name__=='__main__':
    data=load('intervals')
    assert data['status']=='complete'
    result={}
    try:
        # Positive whole-row tests under standard rounding and truncation.
        plants=[]
        for source,n,r,d,s in data['plants']:
            # Use gap-based upper limit from a fresh scan.
            lower,upper=0,P
            for b in range(1,4097):
                x=s*pow(A,-b,P)%P
                if x<s:
                    lower=max(lower,x)
                else:
                    upper=min(upper,x)
                if lower and upper<P and (upper-lower)*n<=P:
                    break
            assert b<4096
            check=full(dict(end=s,bins=n,first_impossible_by_gap=b+1,possible=range(81,b+1)))
            assert d in check['distances']
            plants.append([d,check['paths'],check['probes']])
        print('plants',plants,flush=True)
        result['plants']=plants
        first=[full(item) for item in data['one']]
        print('one',first,flush=True)
        result['first']=first
        endpoints={S*pow(A,-d,P)%P for row in first for d in row['distances']}
        second=[full(item) for item in data['two'] if item['possible'] and item['end'] in endpoints]
        result.update(status='complete',second=second,second_survived=sum(bool(x['distances']) for x in second))
        print('second',len(second),result['second_survived'])
    except TimeoutError as e:
        result.update(status='UNKNOWN',reason=str(e))
    result['seconds']=time.perf_counter()-START
    save('equal_width.json',result)
    print(result['status'],result['seconds'])
