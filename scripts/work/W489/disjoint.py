"""W489 D. Paired complement comparison, retaining source boundaries."""
import json
from collections import Counter
import math
import numpy as np
from calibrate import OUT, MAX, LABELS, COEF, q, save, entropy
from replay import occupancy


def summarize(inside,ref):
    result = {}
    for j,key in enumerate(LABELS):
        a,b = inside[:,j], ref[:,j//2]
        ok = (a<MAX)&(b<MAX)
        ratio = (MAX-b[ok])/(MAX-a[ok])
        lo,mid,hi = q(ratio)
        result[key] = dict(nonpositive=int(sum(~ok)),error=q(a-b),ratio=[lo,mid,hi],
                           shift=mid-1,factor=hi/lo,material=abs(mid-1)>=.1 or hi/lo>=2)
    return result


def estimate(w,e):
    h,a = occupancy(w)
    p,b = occupancy(e.reshape(41,41).sum(1))
    j,c = occupancy(e)
    return [h,h+COEF*(a-1)/w.sum(),j-p,j-p+COEF*(c-b)/e.sum()]


def check(x,r,s,n,keep):
    words,edges = Counter(),Counter()
    for i,word in enumerate(x):
        if (s<=i<s+n)==keep:
            words[word]+=1
            if i>0 and (s<=i-1<s+n)==keep and r[i-1]==r[i]:
                edges[x[i-1],word]+=1
    pred = Counter()
    for (a,b),c in edges.items():
        pred[a] += c
    h = entropy(words)
    j = entropy(edges)-entropy(pred)
    return np.array([h,h+COEF*(len(words)-1)/sum(words.values()),
                     j,j+COEF*(len(edges)-len(pred))/sum(edges.values())])


def main():
    out = {}
    n = 1027
    for tag in ("EN_split","EN_historical","FI_split","FI_historical"):
        x,idx,r = np.loadtxt(OUT/(tag+".tsv"),skiprows=1,usecols=(0,1,2),dtype=int).T
        linked = np.diff(r)==0
        e = 41*x[:-1]+x[1:]
        wtotal = np.bincount(x,minlength=41)
        etotal = np.bincount(e[linked],minlength=1681)
        full = estimate(wtotal,etotal)[::2]
        audit = set(np.linspace(0,len(x)-n,51,dtype=int))
        err = 0
        inside,outside = [],[]
        for s in range(len(x)-n+1):
            t = s+n
            w = np.bincount(x[s:t],minlength=41)
            a = np.bincount(e[s:t-1][linked[s:t-1]],minlength=1681)
            b = etotal-a
            lost = 0
            for i in (s-1,t-1):
                if 0<=i<len(e) and linked[i]:
                    b[e[i]] -= 1
                    lost += 1
            assert b.min()>=0 and a.sum()+b.sum()+lost==etotal.sum()
            assert w.sum()==n and (wtotal-w).sum()==len(x)-n
            one,two = estimate(w,a),estimate(wtotal-w,b)
            inside.append(one)
            outside.append(two[::2])
            if s in audit:
                err = max(err,max(abs(one-check(x,r,s,n,True))),max(abs(two-check(x,r,s,n,False))))
        assert err < 1e-10
        inside = np.array(inside)
        result = dict(starts=len(inside),max_error=err,checks=len(audit),
                      retained_edges=int(sum(linked)),seams=int(sum(~linked)),
                      original_edges=int(sum(linked & (np.diff(idx)==1))),
                      original_step=q(np.diff(idx)[linked]),full=full,
                      fixed=summarize(inside,np.broadcast_to(full,(len(inside),2))),
                      paired=summarize(inside,np.array(outside)))
        print(tag,result["original_edges"],result["retained_edges"],
              [round(result["paired"][k]["shift"],5) for k in LABELS],flush=True)
        out[tag]=result
    save("disjoint",out)


if __name__=="__main__":
    main()
