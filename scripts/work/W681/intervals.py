"""Last-row obstruction for arbitrary near-equal-width sampling bins (W681)."""
from bisect import bisect_left,bisect_right,insort
from itertools import product,combinations
import time
from common import S,P,A,pm,rewind,save

T0=time.perf_counter()


def budget():
    if time.perf_counter()-T0>600:
        raise TimeoutError('time cap')


def merge(pieces):
    out=[]
    for a,b in sorted(pieces):
        if out and a<=out[-1][1]+1:
            out[-1]=(out[-1][0],max(out[-1][1],b))
        else:
            out.append((a,b))
    return out


def possible(points,target,n,p,need):
    """Integer thresholds after scaling by p*n*(n-1). Every real solution
    rounds UP into one, preserving all sample comparisons and width bounds.
    DP[(number of bins, empties allowed so far)] = possible right edges.
    Each counted bin must witness a point. Uncounted bins may contain points.
    """
    maximum=n*p
    minimum=(n-1)*p
    total=maximum*(n-1)
    j=bisect_left(points,target)
    assert points[j]==target
    prev=points[j-1] if j else -1
    after=points[j+1] if j+1<len(points) else total
    levels=[[(0,0)]]+[[] for _ in range(n-need)]
    for i in range(1,n+1):
        reach_lo=total if i==n else (i-1)*maximum
        reach_hi=min(total,i*maximum)
        w=minimum if 1<i<n else 0
        nxt=[[] for _ in levels]
        for e,segments in enumerate(levels):
            for a,b in segments:
                # The unique bin covering the final sample cannot cover a neighbor.
                left=max(a,prev+1)
                right=min(b,target)
                if left<=right:
                    l=max(reach_lo,target+1,left+w)
                    h=min(reach_hi,after,right+maximum)
                    if l<=h:
                        nxt[e].append((l,h))
                # All other bins lie entirely to one side of the final sample.
                for start,upper,stop in [(a,b,min(target,reach_hi)),(max(a,target+1),b,reach_hi)]:
                    if start>upper:
                        continue
                    lo=max(reach_lo,start+w)
                    hi=min(stop,upper+maximum)
                    if lo>hi:
                        continue
                    if e+1<len(levels):
                        nxt[e+1].append((lo,hi))
                    # A witness z needs start <= L <= min(z,upper) and U >= z+1.
                    for k in range(bisect_left(points,start),bisect_left(points,hi)):
                        z=points[k]
                        l=max(lo,z+1)
                        h=min(hi,z+maximum)
                        if l<=h:
                            nxt[e].append((l,h))
        if not any(nxt):
            return False
        levels=[merge(v) for v in nxt]
    return True


def checked(points,target,n,p,need):
    direct=possible(points,target,n,p,need)
    # Reflect the integer lattice. This changes every [L,U) into (T-U,T-L].
    # Shift the reflected samples one unit left for the original comparison.
    m=p*n*(n-1)-1
    opposite=possible([m-v for v in reversed(points)],m-target,n,p,need)
    assert direct==opposite
    return direct


def tiny():
    cases=partitions=0
    for p,n in [(5,3),(7,4),(7,5)]:
        upper=n*p
        total=(n-1)*upper
        sample=[j*n*(n-1) for j in range(1,p)]
        codes=set()
        for widths in product(range(upper+1),*[range(upper-p,upper+1)]*(n-2)):
            ends=[]
            v=0
            for w in widths:
                v+=w
                ends.append(v)
            if 0<=total-v<=upper:
                partitions+=1
                codes.add(tuple(bisect_right(ends,x) for x in sample))
        for size in range(1,p):
            for which in combinations(range(p-1),size):
                for j in which:
                    points=[sample[k] for k in which]
                    best=max((len({code[k] for k in which}) for code in codes
                              if all(k==j or code[k]!=code[j] for k in which)),default=0)
                    for need in range(max(1,n-2),n+1):
                        assert checked(points,sample[j],n,p,need)==(best>=need)
                        cases+=1
    return dict(partitions=partitions,cases=cases)


def plants():
    out=[]
    for n,r in product([82,83],[0,1]):
        start=seed=3053*n+53*r
        seen=set()
        points=[]
        scale=n*(n-1)
        while len(seen)<n:
            seed=pm(seed)
            seen.add(((n-r)*seed+r*(P//2))//P)
            insort(points,scale*seed)
        assert checked(points,scale*seed,n,P,n)
        out.append([start,n,r,len(points),seed])
    return out


def inspect(s,n):
    # Once the closest prior samples below AND above s are at distance
    # <=1/n from one another, no internal bin can keep s alone. An outer
    # bin cannot do so either. This remains true for all earlier starts.
    scale=n*(n-1)
    target=s*scale
    x=s
    points=[]
    admissible=[]
    trials=0
    for d in range(1,4097):
        budget()
        insort(points,x*scale)
        j=bisect_left(points,target)
        if j>0 and j+1<len(points) and points[j+1]-points[j-1]<=(n-1)*P:
            return dict(end=s,bins=n,first_impossible_by_gap=d,checked=trials,possible=admissible)
        if d>=81:
            trials+=1
            if checked(points,target,n,P,81):
                admissible.append(d)
        x=rewind(x)
    raise TimeoutError('backward cap')


if __name__=='__main__':
    data={'tiny':tiny(),'plants':plants()}
    print(data,flush=True)
    try:
        data['one']=[inspect(S,n) for n in (82,83)]
        print('one',data['one'],flush=True)
        ds=sorted({d for item in data['one'] for d in item['possible']})
        if len(ds)>250:
            raise TimeoutError('boundary cap')
        data['two']=[inspect(S*pow(A,-d,P)%P,n) for d in ds for n in (82,83)]
        print('two',len(data['two']),sum(bool(t['possible']) for t in data['two']))
        data['status']='complete'
    except TimeoutError as e:
        data.update(status='UNKNOWN',reason=str(e))
    data['seconds']=time.perf_counter()-T0
    save('intervals.json',data)
    print(data['status'],data['seconds'])
