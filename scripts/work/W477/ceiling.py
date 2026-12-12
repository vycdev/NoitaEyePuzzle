"""Attainability of the two ideal inclusive tests under coherent reassignments."""
import time,math,json
from collections import Counter
import numpy as np
from support import columns,eligibility,histograms,mi
from replay import (inputs,build,cuts,shifts,folder,baseline,code,value,certify,sub,
                    dist,unit,primes,log_lower,table,ratio,permutations,product)

def threshold(p,c):
    n,_=baseline(p,c)
    l=math.lcm(*n.values())
    laws=[{code(q,l//n[s]):w for q,w in dist(p,c,s)[0].items()} for s in shifts]
    certify(list(laws[0])+list(laws[2]))
    largest=Counter()
    for a,u in laws[0].items():
        for b,v in laws[2].items(): largest[max(a,b,key=value)]+=u*v
    scores=Counter()
    for a,u in laws[1].items():
        for b,v in largest.items(): scores[sub(a,b)]+=u*v
    keys=certify(scores)
    total=sum(scores.values())
    running=0
    for i,k in enumerate(reversed(keys)):
        if 20*(running+scores[k])>total:
            assert i>0
            good=value(keys[-i])/(unit*l*math.log(2))
            bad=value(k)/(unit*l*math.log(2))
            assert good-bad>1e-8
            return dict(min_pass=good,max_fail=bad,rate=running/total,levels=len(keys))
        running+=scores[k]
    raise AssertionError

def prepare(x,p,m,c):
    opts=[columns(x,m,d)[1] for d in cuts]
    tables=eligibility(x,m,opts)
    digits=[]; ids=[]
    for arr in opts:
        vals,idx=np.unique(arr//5%5,axis=0,return_inverse=True)
        digits.append(vals)
        ids.append(idx.reshape(-1))
    # Verify both sets of margins separately at every clock and shift.
    hist=[histograms(x,opts,u,s) for u in (m,c) for s in (0,1)]
    for part in hist:
        for a in part:
            for axis in (1,2):
                v=a.reshape(-1,5,5).sum(axis)
                assert np.all(v==v[0])
    blocks=[]
    for j,z in enumerate(zip(*hist)):
        pos=np.unique(ids[j],return_index=True)[1]
        blocks.append(np.hstack(z)[pos])
    weights=Counter()
    pair=ids[-2][:,None]*len(digits[-1])+ids[-1]
    for prefix in np.ndindex(tuple(map(len,opts[:3]))):
        allow=np.ones(pair.shape,bool)
        for ok,indices in tables:
            part=ok[tuple(indices[k][v] for k,v in enumerate(prefix))]
            if not part.all(): allow &= part[indices[3][:,None],indices[4]]
        freq=np.bincount(pair[allow])
        first=tuple(int(ids[k][v]) for k,v in enumerate(prefix))
        for t in np.flatnonzero(freq):
            weights[first+divmod(int(t),len(digits[-1]))]+=int(freq[t])
    return digits,blocks,weights

def candidates(x,p,m,c):
    limit=threshold(p,c)
    digits,blocks,weights=prepare(x,p,m,c)
    assert sum(weights.values())==48384000
    left=[math.log2(ratio(table(p,u,-1)))/len(table(p,u,-1)) for u in (m,c)]
    rows=np.array(list(weights))
    w=np.array(list(weights.values()))
    scores=[]; matches=[]
    for z in np.array_split(rows,len(rows)//20000+1):
        a,b,d,e=np.split(sum(v[idx] for v,idx in zip(blocks,z.T)),4,axis=1)
        scores.append(np.stack([mi(a)-np.maximum(mi(b),left[0]),mi(d)-np.maximum(mi(e),left[1])],axis=1))
        matches.append(a[:,::6].sum(1))
    t=np.concatenate(scores); matches=np.concatenate(matches)
    assert np.abs(t).min()>1e-10
    assert np.all((t[:,1]>=limit['min_pass']-1e-10)|(t[:,1]<=limit['max_fail']+1e-10))
    assert w[(t>0).all(1)].sum()==2636928
    take=(t[:,0]>0)&(t[:,1]>(limit['min_pass']+limit['max_fail'])/2)
    result=dict(B=limit,distinct=len(rows),maxima=t.max(0).tolist(),
                by_matches={int(k):[int(w[matches==k].sum()),int(w[(matches==k)&take].sum()),0]
                            for k in np.unique(matches)},
                candidates=int(take.sum()),weight=int(w[take].sum()))
    return result,digits,rows[take],w[take],t[take,0],matches[take]

if __name__=='__main__':
    start=time.perf_counter()
    strings=inputs()
    p,m,c,_=build(strings)
    x=[tuple(int(z,5) for z in b) for b in strings]
    res,digits,rows,w,t,matches=candidates(x,p,m,c)
    print(res,[len(v) for v in digits],flush=True)
