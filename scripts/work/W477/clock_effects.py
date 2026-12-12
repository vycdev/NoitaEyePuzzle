"""Finite expectations for conditional MI under the two marginal-pairing laws."""
from collections import Counter,defaultdict
from itertools import permutations,product
from math import comb,log2,prod
import time,json
from replay import inputs,build,cuts,shifts,folder,info

def distribution(n,a,b):
    return {i:comb(a,i)*comb(n-a,b-i)/comb(n,b)
            for i in range(max(0,a+b-n),min(a,b)+1)}
def expected(groups):
    left=Counter(a for g in groups for a,b in g)
    right=Counter(b for g in groups for a,b in g)
    n=sum(left.values())
    result=0
    for a,l in left.items():
        for b,r in right.items():
            w={0:1}
            for g in groups:
                z=distribution(len(g),sum(x==a for x,y in g),sum(y==b for x,y in g))
                u=defaultdict(float)
                for k,v in w.items():
                    for j,p in z.items(): u[k+j]+=v*p
                w=u
            result+=sum(p*(k/n)*log2(k*n/(l*r)) for k,p in w.items() if k)
    return result

def brute(groups):
    left=[a for g in groups for a,b in g]
    arrays=[set(permutations(b for a,b in g)) for g in groups]
    return sum(info(list(zip(left,sum(parts,())))) for parts in product(*arrays))/prod(map(len,arrays))
def calc(p,m,label):
    strata=defaultdict(list)
    for i in range(9):
        key=tuple(m[s,d,i] for s in shifts for d in cuts) if label=='A' else ()
        strata[key].append(i)
    res={}; scores=defaultdict(list)
    for s in shifts:
        z={}
        for d in cuts:
            groups=[[(int(p[s,d,i][0][1]),int(p[s,d,i][1][1])) for i in g if m[s,d,i]]
                    for g in strata.values()]
            groups=[g for g in groups if g]
            v=sum(groups,[])
            e=expected(groups)
            assert abs(e-brute(groups))<1e-10
            z[d]=v,info(v),e
        for omit in (None,)+cuts:
            pooled=info(sum([v for d,(v,a,b) in z.items() if d!=omit],[]))
            scores[omit].append(pooled)
        n=sum(len(v) for v,a,b in z.values())
        cond=sum(len(v)*a for v,a,b in z.values())/n
        null=sum(len(v)*b for v,a,b in z.values())/n
        res[s]=dict(by_cut=[[len(v),a,b] for v,a,b in z.values()],pooled=scores[None][-1],
                    conditional=cond,expected=null,excess=cond-null,delta=scores[None][-1]-cond)
    res['omit']={str(k):b-max(a,c) for k,(a,b,c) in scores.items()}
    return res

if __name__=='__main__':
    start=time.perf_counter()
    p,m,c,_=build(inputs())
    allrows=dict.fromkeys(m,True)
    x=inputs()
    unfiltered_paths={(s,d,i):all(x[i][:s+d+1]!=b[:s+d+1] for b in x[:i])
                 for s,d,i in p}
    result={}
    for k,v in [('all',allrows),('all_paths',unfiltered_paths),('A',m),('B',c)]:
        t=calc(p,v,k)
        result[k]=t
        print(k,t['omit'],[(t[s]['conditional'],t[s]['expected']) for s in shifts])
    result['seconds']=time.perf_counter()-start
    (folder/'clock.json').write_text(json.dumps(result,indent=1)+'\n')
