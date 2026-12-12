"""Enumerate coherent openings with per-body eligibility truth tables."""
from replay import inputs,build,cuts,shifts,folder,info
from itertools import product,permutations
from collections import Counter
import json,time
import numpy as np

def columns(x,m,d):
    paths=list(dict.fromkeys(b[:d+1] for b in x))
    g=[paths.index(b[:d+1]) for b in x]
    w=[(g.count(k),sum(m[0,d,i] for i,t in enumerate(g) if t==k)) for k in range(len(paths))]
    orig=[b[-1] for b in paths]
    goal=Counter(zip(w,orig))
    raw=0; opts=[]
    for y in set(permutations(orig)):
        if Counter(zip(w,y))!=goal: continue
        raw+=1
        if len({path[:-1]+(v,) for path,v in zip(paths,y)})!=len(y): continue
        z=[y[j] for j in g]
        if all(z[i]!=b[d-1] and z[i]!=b[d+1] for i,b in enumerate(x)): opts.append(z)
    assert [b[d] for b in x] in opts
    return raw,np.asarray(sorted(opts))

def eligibility(x,m,opts):
    tables=[]
    for i,b in enumerate(x):
        menus=[sorted(set(a[:,i].tolist())) for a in opts]
        shape=tuple(map(len,menus))
        ok=np.zeros(shape,bool)
        for js in np.ndindex(shape):
            y=list(b)
            for d,menu,j in zip(cuts,menus,js): y[d]=menu[j]
            cnt=Counter(zip(y,y[1:]))
            ok[js]=all((cnt[y[d+s-1],y[d+s]]==1)==m[s,d,i] for s in shifts for d in cuts)
        ids=[np.searchsorted(menu,z[:,i]) for menu,z in zip(menus,opts)]
        tables.append((ok,ids))
    return tables

def histograms(x,opts,mask,s):
    res=[]
    for d,arr in zip(cuts,opts):
        v=np.flatnonzero([mask[s,d,i] for i in range(9)])
        fixed=np.array([b[d-1 if s==0 else d+1] for b in x])[v]//5%5
        varying=arr[:,v]//5%5
        z=fixed*5+varying if s==0 else varying*5+fixed
        counts=np.zeros((len(z),25),np.int16)
        np.add.at(counts,(np.arange(len(z))[:,None],z),1)
        res.append(counts)
    return res

def mi(h):
    c=h.reshape(-1,5,5)
    n=c[0].sum()
    assert np.all(c.sum((1,2))==n)
    f=np.arange(n+1)/n
    f[1:]*=np.log2(f[1:])
    return f[c].sum((1,2))-f[c.sum(1)].sum(1)-f[c.sum(2)].sum(1)

def left(x,mask):
    return info([(b[d-2]//5%5,b[d-1]//5%5) for i,b in enumerate(x) for d in cuts if mask[-1,d,i]])

if __name__=='__main__':
    start=time.perf_counter()
    strings=inputs()
    _,m,c,_=build(strings)
    x=[tuple(int(z,5) for z in b) for b in strings]
    stats,opts=zip(*(columns(x,m,d) for d in cuts))
    sizes=list(map(len,opts))
    tables=eligibility(x,m,opts)
    hist=[histograms(x,opts,u,s) for u in (m,c) for s in (0,1)]
    ref=[left(x,u) for u in (m,c)]
    identity=[int(np.flatnonzero((a==[b[d] for b in x]).all(1))[0]) for a,d in zip(opts,cuts)]
    def scores(h):
        r=[mi(z) for z in np.split(h,4,axis=1)]
        return np.stack([r[2*i]-np.maximum(ref[i],r[2*i+1]) for i in (0,1)],axis=1)
    blocks=[np.hstack(z) for z in zip(*hist)]
    obs=scores(sum(z[[i]] for z,i in zip(blocks,identity)))[0]
    signatures=[]
    for z in blocks[-2:]:
        vals,idx=np.unique(z,axis=0,return_inverse=True)
        signatures.append((vals,idx.reshape(-1)))
    (a,ia),(b,ib)=signatures
    counts=[Counter(),Counter()]
    signs=Counter()
    total=0; tail=[0,0]; distinct=[set() for _ in opts]
    for prefix in np.ndindex(tuple(sizes[:3])):
        allowed=np.ones(sizes[3:],bool)
        for ok,ids in tables:
            part=ok[tuple(ids[k][v] for k,v in enumerate(prefix))]
            if not part.all():
                allowed &= part[ids[3][:,None],ids[4]]
        if not allowed.any(): continue
        if list(prefix)==identity[:3]: assert allowed[tuple(identity[3:])]
        for k,v in enumerate(prefix): distinct[k].add(v)
        for j in range(2): distinct[3+j].update(np.flatnonzero(allowed.any(1-j)))
        # Count support by joint contributions to the four tables.
        label=ia[:,None]*len(b)+ib
        weights=np.bincount(label[allowed])
        idx=np.flatnonzero(weights)
        weights=weights[idx]
        total+=int(weights.sum())
        base=sum(blocks[k][v] for k,v in enumerate(prefix))
        ts=scores(base+a[idx//len(b)]+b[idx%len(b)])
        for k in range(2):
            tail[k]+=int(weights[ts[:,k]>=obs[k]-1e-10].sum())
            for key,w in zip(ts[:,k].round(10),weights):
                counts[k][float(key)]+=int(w)
        sign=(ts>1e-10).astype(int)-(ts< -1e-10).astype(int)
        for code in product((-1,0,1),repeat=2):
            signs[str(code)]+=int(weights[(sign==code).all(1)].sum())
    assert sum(signs.values())==total
    r=dict(raw=stats,local=sizes,valid=total,rate=total/int(np.prod(sizes)),
           movement=list(map(len,distinct)),signs=signs,obs=obs.tolist(),tail=tail,
           p=[v/total for v in tail],levels=list(map(len,counts)),
           means=[sum(t*w for t,w in hist.items())/total for hist in counts],
           seconds=time.perf_counter()-start)
    check=json.loads((folder/'coherent.json').read_text())
    assert [list(pair) for pair in zip(stats,sizes)]==check['sizes']
    for i,k in enumerate('AB'): assert abs(obs[i]-check[k]['observed'])<1e-10
    print(r)
    (folder/'support.json').write_text(json.dumps(r,indent=1)+'\n')
