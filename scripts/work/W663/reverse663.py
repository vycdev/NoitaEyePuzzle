"""Enumerate in reverse. A start gap equals a reversed end gap."""
from trial663 import Counter, detail, inputs, gaps, save, old, time
from itertools import product
from math import sqrt


def reverse(s):
    targets=[(v,u) for u,v,k in detail(s)]
    left=Counter(zip(s[::-1],s[-2::-1]))
    pred={v:[] for v in s}
    for e in left:
        pred[e[0]].append(e)
    path=[s[-1]]
    seen={e:[] for e in targets}
    h=Counter()
    witnesses={}
    low,high=2**31,-1
    def visit(v,n):
        nonlocal low,high
        if n==0:
            assert v==s[0]
            key=tuple(pos[-1]-pos[0] for pos in seen.values())
            h[key]+=1
            total=sum(key)
            if total<low:
                low=total
                witnesses['min']=path[::-1]
            if total>high:
                high=total
                witnesses['max']=path[::-1]
            return
        for e in pred[v]:
            if left[e]:
                left[e]-=1
                if e in seen: seen[e].append(len(path))
                path.append(e[1])
                visit(e[1],n-1)
                path.pop()
                if e in seen: seen[e].pop()
                left[e]+=1
    visit(s[-1],len(s)-1)
    for k,t in witnesses.items():
        assert t[0]==s[0] and t[-1]==s[-1]
        assert Counter(zip(t,t[1:]))==Counter(zip(s,s[1:]))
        assert gaps(t)==(low if k=='min' else high)
    return h,witnesses


def totals(h):
    out=Counter()
    for k,n in h.items():
        out[sum(k)]+=n
    return out


if __name__=='__main__':
    start=time.monotonic()
    checks=0
    for s in product(range(3),repeat=8):
        if all(a!=b for a,b in zip(s,s[1:])):
            assert totals(reverse(s)[0])==Counter(map(gaps,old.exact(s)))
            checks+=1
    obs,_,_=inputs()
    s=obs[8]
    h,ends=reverse(s)
    N=sum(h.values())
    def mean(f):
        return sum(f(a,b)*v for (a,b),v in h.items())/N
    x=mean(lambda a,b:a)
    y=mean(lambda a,b:b)
    cov=mean(lambda a,b:(a-x)*(b-y))
    corr=cov/sqrt(mean(lambda a,b:(a-x)**2)*mean(lambda a,b:(b-y)**2))
    bounds=[[min(d),max(d)] for d in zip(*h)]
    hist=totals(h)
    info=dict(checks=checks,N=N,means=[x,y],corr=corr,bounds=bounds,
              low=min(hist),high=max(hist),bins=len(h),seconds=time.monotonic()-start)
    print(info)
    save('reverse',dict(**info,ends=ends,joint=sorted(h.items()),hist=sorted(hist.items())))
