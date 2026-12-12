"""Condition on all but one unit or count class and attribute the mean shift."""
import itertools as it
import json
import math
import time
import numpy as np
from main import plan,rng_for,shuffle_masks,dump,OUT
from exact import recover,values,moments,rates


def holm(rows):
    top=0
    for j,row in enumerate(sorted(rows,key=lambda a:a["p"])):
        top=max(top,min(1,row["p"]*(len(rows)-j)))
        row["holm"]=top


def conditional(x,op,end,subset):
    z=values(x,end[None])[0,2]
    base=end.copy()
    for u,c,f,k in subset:
        base[u,f]=False
    support=math.prod(math.comb(len(f),k) for u,c,f,k in subset)
    chunks=[]
    if support<=200000:
        # Enumerate indices, then fill small mask batches.
        choices=it.product(*(it.combinations(f,k) for u,c,f,k in subset))
        while batch:=list(it.islice(choices,2048)):
            masks=np.tile(base,(len(batch),1,1))
            for j,(u,c,f,k) in enumerate(subset):
                masks[np.arange(len(batch))[:,None],u,np.array([b[j] for b in batch])]=True
            chunks.append(values(x,masks))
    else:
        rng=rng_for("conditional",subset[0][0])
        for i in range(0,199999,2048):
            masks=shuffle_masks(rng,base,subset,min(2048,199999-i))
            chunks.append(values(x,masks))
    a=np.concatenate(chunks)
    h=int((a[:,2]<=z+1e-10).sum())
    if support<=200000:
        assert len(a)==support and h>0
        result=dict(hits=h,n=support,p=h/support)
    else:
        result=rates(h,len(a))
    return dict(unit=subset[0][0],counts=[c for _,c,_,_ in subset],support=support,
                avg=a.mean(axis=0),sd=a.std(axis=0),ties=int((abs(a[:,2]-z)<=1e-10).sum()),**result)


def decompose(x,end,strata):
    fixed,linear,pair=moments(x,end[None],parts=True)
    fixed=fixed[0]
    expected=fixed.copy()
    cov=np.zeros((*x.shape,x.shape[1]))
    for u,c,f,k in strata:
        a=fixed[u,f]
        expected[u,f]=a.mean()
        cov[u][np.ix_(f,f)]=a.var(ddof=1)*(np.eye(len(f))-1/len(f))
    multiplier=2*x.shape[1]/x.sum()
    change=fixed-expected
    contrib=[]
    assigned=np.zeros(len(x))
    for i,j in it.combinations(range(len(x)),2):
        a=multiplier*change[i]@(expected[j]+change[j]/2)
        b=multiplier*change[j]@(expected[i]+change[i]/2)
        assigned[i]+=a
        assigned[j]+=b
        contrib.append([i,j,a,b,a+b])
    q=expected.sum(axis=0)-expected
    var_lin=np.array([v@c@v for v,c in zip(q,cov)])*multiplier**2
    var_pair=np.array([(a*b).sum() for a,b in it.combinations(cov,2)])*multiplier**2
    mean=(((x*x).sum()+2*sum(a@b for a,b in it.combinations(expected,2)))*multiplier/2-x.sum())
    sd=np.sqrt(var_lin.sum()+var_pair.sum())
    assert abs(values(x,end[None])[0,0]-mean-assigned.sum())<1e-9
    prec=json.loads((OUT/'exact.json').read_text())['precision']
    se=(mean-prec['mean'][0])/sd*np.sqrt(prec['n'])
    assert abs(se)<6
    return dict(sham_mean=mean,sham_sd=sd,se=se,assigned=assigned,by_pair=contrib,
                linear_var=var_lin,pair_var=var_pair,
                actual_linear_var=linear[0]*(multiplier/2)**2,actual_pair_var=pair[0]*(multiplier/2)**2)


if __name__=="__main__":
    t=time.perf_counter()
    x,m=recover()
    op,end=m[:2]
    varying=[s for s in plan(x,op,end) if 0<s[-1]<len(s[2])]
    subsets=[[s for s in varying if s[0]==u] for u in sorted(set(s[0] for s in varying))]
    rows=[conditional(x,op,end,s) for s in subsets+[[v] for v in varying]]
    holm(rows)
    parts=decompose(x,end,varying)
    dump('localize',dict(rows=rows,parts=parts))
    print(rows,parts,time.perf_counter()-t)
