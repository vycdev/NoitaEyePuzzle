"""Chebyshev separation between two specified asymptotes in log length."""
import json
from math import exp, log
from time import perf_counter
import numpy as np
from sample import OUT,save


def minimax(A,b,h,U):
    # f=A exp(-bt); g=h+C exp(-dt), t=ln(n/16).
    T = log(U/16)
    def extrema(d,C):
        pts = [0,T]
        if d!=b and C>0:
            t = log(d*C/(b*A))/(d-b)
            if 0<t<T:
                pts.insert(1,t)
        errs = [A*exp(-b*t)-h-C*exp(-d*t) for t in pts]
        return pts,errs
    def equal(d):
        return A*(1-exp(-b*T))/(1-exp(-d*T))
    def solve(fn,l,r):
        assert fn(l)<=0<=fn(r)
        for _ in range(60):
            mid = (l+r)/2
            if fn(mid)<0:
                l = mid
            else:
                r = mid
        return (l+r)/2
    def balance(d,C):
        _,v = extrema(d,C)
        return min(v)+max(v)
    d = solve(lambda d:balance(d,equal(d)),b,1.)
    C = equal(d)
    pts,errs = extrema(d,C)
    assert len(pts)==3 and errs[1]>0 and max(abs(r+errs[1]) for r in errs[::2])<1e-10
    costs = []
    for i in range(1,101):
        r = i/100
        c = solve(lambda c:-balance(r,c),0,2*A)
        costs.append((max(extrema(r,c)[1]),r,c))
    grid = min(costs)
    assert grid[0]>=errs[1]-1e-10
    t = np.linspace(0,T,10001)
    err = A*np.exp(-b*t)-h-C*np.exp(-d*t)
    assert abs(err.max()-errs[1])<1e-7 and abs(err.min()+errs[1])<1e-10
    # In log coordinates, every lower envelope value must be below
    # every upper one for some line with slope -d.
    def feasible(E):
        low,high = .01,1.
        for x in pts:
            for y in pts:
                if x==y:
                    continue
                r = log((A*exp(-b*x)-h-E)/(A*exp(-b*y)-h+E))/(y-x)
                if x<y:
                    low = max(low,r)
                else:
                    high = min(high,r)
        return low<=high
    assert feasible(errs[1]+1e-9) and not feasible(errs[1]-1e-9)
    return dict(error=errs[1],b=d,scale=C*16**d,peak=16*exp(pts[1]),grid=grid)


if __name__=='__main__':
    start = perf_counter()
    result = {}
    for key,v in json.loads((OUT/'summary.json').read_text()).items():
        z = v['zero_fit']
        b = z['b']
        A = z['a']*16**(-b)
        for h in (1.25,3):
            def check(U):
                return minimax(A,b,h,U)
            x = check(136)
            lo,hi = 17,136
            assert check(lo)['error']<=.05
            while check(hi)['error']<=.05 and hi<100000:
                lo,hi = hi,min(hi*2,100000)
            if check(hi)['error']>.05:
                while hi-lo>1:
                    mid = (hi+lo)//2
                    if check(mid)['error']>.05:
                        hi = mid
                    else:
                        lo = mid
                x.update(last=lo,inside=check(lo),outside=check(hi))
            else:
                x.update(last='>=100000')
            print(key,h,x['error'],x['grid'][0],x['last'])
            result[key+str(h)] = x
    save('geometry',result)
    print(perf_counter()-start)
