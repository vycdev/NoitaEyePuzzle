"""Independent coherent column product and direct numerical permutation replay."""
import math,time,json
from collections import defaultdict,Counter
from itertools import permutations,product
import numpy as np
from screen import read,edges,mid,out,D
from coherent import choices
from tree import design
from replay import inputs,build,dist,shifts,table

def rowmask(b):
    h=Counter(zip(b,b[1:]))
    return tuple(h[b[d+s-1],b[d+s]]==1 for s in shifts for d in D)
def columns(x,m):
    levels=design(x)
    counts=[]
    menus=[[] for b in x]
    for j,d in enumerate(D):
        _,opts=choices(x,d,levels[d-1],m[:,5+j])
        ok=[]
        for i,b in enumerate(x):
            valid=set()
            for v in set(opts[:,i]):
                if rowmask(b[:d]+(v,)+b[d+1:])==tuple(m[i]): valid.add(v)
            ok.append(valid)
        keep=[a for a in opts if all(v in u for v,u in zip(a,ok))]
        counts.append(Counter(tuple(mid(a)) for a in keep))
        for i in range(9): menus[i].append(set(v[i] for v in keep))
    for i,b in enumerate(x):
        for vals in product(*menus[i]):
            y=list(b)
            for d,v in zip(D,vals): y[d]=v
            assert rowmask(y)==tuple(m[i])
    return counts

def critical():
    p,_,c,_=build(inputs())
    laws=[[(math.log2(q)/len(table(p,c,s)),v) for q,v in dist(p,c,s)[0].items()] for s in shifts]
    hist=Counter()
    for (a,u),(b,v),(d,w) in product(*laws):
        hist[round(b-max(a,d),10)]+=u*v*w
    n=sum(hist.values())
    cum=0
    for t in sorted(hist,reverse=True):
        cum+=hist[t]
        if cum*20>n: return previous,t
        previous=t

def info(x,y):
    # Directly form every paired cell and both marginal counts.
    z=x*5+y
    hist=np.bincount((z+np.arange(len(z))[:,None]*25).ravel(),minlength=len(z)*25).reshape(-1,5,5)
    prob=np.arange(z.shape[1]+1)/z.shape[1]
    h=-prob*np.log2(np.maximum(prob,1e-100))
    return h[hist.sum(1)].sum(1)+h[hist.sum(2)].sum(1)-h[hist].sum((1,2))
def score(p,mask,cols):
    def static(t):
        return p[:,:,t][mask][None,:]
    u,v,w=np.split(mask,3,axis=1)
    a=info(p[:,:5,0][u][None,:],p[:,:5,1][u][None,:])
    b=info(p[:,5:10,0][v][None,:],cols[:,v])
    d=info(cols[:,w],p[:,10:,1][w][None,:])
    return b-np.maximum(a,d)

def tails(p,m,cols):
    groups=defaultdict(list)
    for i,v in enumerate(m): groups[tuple(v)].append(i)
    order=np.array([sum(v,()) for v in product(*(permutations(t) for t in groups.values()))])
    order=order[:,np.argsort(order[0])]
    def idx(s):
        i,j=np.where(m[:,s:s+5])
        return (i,j),(order[:,i],j)
    (i,j),(r,k)=idx(0)
    a=info(p[i,j,0][None,:],p[r,k,1])
    (i,j),(r,k)=idx(5)
    fixed=p[i,j+5,0][None,:]
    (l,t),(u,v)=idx(10)
    right=p[u,v+10,1]
    for z in cols:
        b=info(fixed,z[r,k])
        d=info(z[l,t][None,:],right)
        contrast=b-np.maximum(a,d)
        yield int(np.count_nonzero(contrast>=contrast[0]-1e-10))

if __name__=='__main__':
    start=time.perf_counter()
    x=read()
    p,m,c=edges(x)
    p=mid(p)
    ref=json.loads((out/'ideal.json').read_text())
    target=json.loads((out/'support.json').read_text())
    counts=columns(x,m)
    n=[sum(z.values()) for z in counts]
    assert n==target['movement']
    hi,lo=critical()
    assert abs(hi-ref['B']['min_pass'])<1e-9 and abs(lo-ref['B']['max_fail'])<1e-9
    weight=np.array([math.prod(z) for z in product(*(a.values() for a in counts))])
    assert weight.sum()==target['valid']
    cols=np.array(list(product(*counts)),dtype=np.int16).transpose(0,2,1)
    a,b=[np.concatenate([score(p,mask,z) for z in np.array_split(cols,24)]) for mask in [m,c]]
    assert [weight[q>=t-1e-10].sum() for q,t in zip((a,b),target['obs'])]==target['tail']
    take=(a>0)&(b>(hi+lo)/2)
    assert take.sum()==ref['candidates']
    hist=Counter()
    for w,t in zip(weight[take],tails(p,m,cols[take])):
        hist[str(t)]+=int(w)
    assert hist==ref['tail_hist']
    result=dict(columns=n,critical=[hi,lo],digit_arrays=len(a),tests=int(take.sum()),
                histogram_bins=len(hist),passed=sum(w for k,w in hist.items() if int(k)<=252),
                seconds=time.perf_counter()-start)
    assert result['passed']==ref['passed']
    print(result)
    (out/'verify.json').write_text(json.dumps(result,indent=1)+'\n')
