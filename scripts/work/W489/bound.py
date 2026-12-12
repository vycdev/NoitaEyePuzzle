"""Sharp finite-population coverage ceiling for a constant additive adjustment."""
import math
import numpy as np
from calibrate import OUT, MAX, BITS, LABELS, save, estimates
from order import rolling


def depth(lo,hi):
    events = sorted([(a,0) for a in lo]+[(b,1) for b in hi])
    best = count = 0
    for v,closing in events:
        count += -1 if closing else 1
        if count>best:
            best = count
            witness = v
    assert count==0
    return best,witness


def ceiling(x,target):
    d = MAX-target
    a,b = MAX-d/.90, MAX-d/1.10
    k,w = depth(a-x,b-x)
    y = np.sort(x)
    left = best = 0
    for right in range(len(y)):
        while y[right]-y[left] > b-a:
            left += 1
        best = max(best,right-left+1)
    assert best==k
    good = (a-x<=w)&(w<=b-x)
    assert int(good.sum())==k
    midpoint = (max(a-x[good])+min(b-x[good]))/2
    den = MAX-(x+midpoint)
    err = np.abs((BITS/np.where(den>0,den,np.inf))/(BITS/d)-1)
    assert sum(err<=.1+1e-12)==k
    m = math.ceil(.9*len(x))
    widths = y[m-1:]-y[:len(y)-m+1]
    i = int(widths.argmin())
    width = widths[i]
    # width = 2*d*t/(1-t^2). Rationalized positive root.
    t = width/(d+math.hypot(d,width))
    shift = MAX-d/(1-t)-y[i]
    assert np.max(abs(d/(MAX-y[i:i+m]-shift)-1))<=t+1e-12
    return dict(max_hits=k,starts=len(x),max_fraction=k/len(x),min_tolerance=t)


def main():
    for lo,hi in (([0,1,1],[1,1,2]),([0,2,4,0],[1,3,5,1]),([-1,1,1],[1,3,3])):
        assert depth(lo,hi)[0]==max(sum(a<=t<=b for a,b in zip(lo,hi)) for t in lo+hi)
    out = {}
    for tag in ("EN_split","EN_historical","FI_split","FI_historical"):
        x = np.loadtxt(OUT/(tag+".tsv"),skiprows=1,usecols=0,dtype=int)
        windows = rolling(x,1027)
        refs = np.repeat(estimates(x)[::2],2)
        out[tag] = {k:ceiling(windows[:,j],refs[j]) for j,k in enumerate(LABELS)}
        print(tag,[(k,round(v["max_fraction"],4),round(v["min_tolerance"],4))
                   for k,v in out[tag].items()])
    save("bound",out)


if __name__=="__main__":
    main()
