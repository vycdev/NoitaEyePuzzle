"""Resample glyphs while preserving trie, adjacency, retained counts and overlaps."""
from screen import read,edges,seed,D,mid,out,B,names
from tree import design
from collections import defaultdict, Counter
from itertools import permutations,product
import numpy as np
import math,time,json

def choices(x,depth,groups,mask):
    strata=defaultdict(list)
    for g in groups:
        strata[len(g),sum(int(mask[i]) for i in g)].append(g)
    blocks=list(strata.values())
    parts=[sorted(set(permutations(x[g[0]][depth] for g in block))) for block in blocks]
    raw=math.prod(map(len,parts))
    allowed=[]
    for comb in product(*parts):
        col=[None]*9
        for block,vals in zip(blocks,comb):
            for g,v in zip(block,vals):
                for i in g: col[i]=v
        if any(col[i] in (b[depth-1],b[depth+1]) for i,b in enumerate(x)): continue
        if len({x[i][:depth]+(v,) for i,v in enumerate(col)})!=len(groups): continue
        allowed.append(col)
    return raw,np.asarray(allowed)

def valid(x,mask,cols):
    # Each altered cell changes only two pairs. All others can be counted once.
    counts=[]
    for b in x:
        counts.append(Counter((a,c) for j,(a,c) in enumerate(zip(b,b[1:]),1)
                              if j not in D and j-1 not in D))
    def accept(sample):
        for i,b in enumerate(x):
            z=[b[d-1]*125+sample[j,i] for j,d in enumerate(D)]
            z.extend(sample[j,i]*125+b[d+1] for j,d in enumerate(D))
            changed=Counter(z)
            for k,code in enumerate(cols[i]+z):
                if (counts[i][divmod(code,125)]+changed[code]==1)!=mask[i,k]: return False
        return True
    return accept

def measure(p,mask):
    v=mid(p[:,mask])
    z=5*v[:,:,0]+v[:,:,1]
    h=np.bincount((z+25*np.arange(len(z))[:,None]).ravel(),minlength=len(z)*25).reshape(-1,5,5)
    def f(a):
        return (a*np.log2(np.maximum(1,a))).reshape(len(a),-1).sum(1)
    n=z.shape[1]
    return (f(h)-f(h.sum(1))-f(h.sum(2)))/n+math.log2(n)

def contrast(p,m):
    mi=[measure(p[:,:,j:j+5],m[:,j:j+5]) for j in (0,5,10)]
    t=mi[1]-np.maximum(mi[0],mi[2])
    return dict(observed=float(t[0]),tail=int((t>=t[0]-1e-10).sum()),
                p=float((t>=t[0]-1e-10).mean()),levels=len(np.unique(t.round(10))),
                means=[float(v[1:].mean()) for v in mi],mean=float(t[1:].mean()),
                range=[float(t.min()),float(t.max())])

if __name__=='__main__':
    start=time.perf_counter()
    x=read()
    p,m,c=edges(x)
    levels=design(x)
    rng=np.random.default_rng(seed+2)
    draws=[]; sizes=[]; forks=[]
    for j,d in enumerate(D):
        raw,options=choices(x,d,levels[d-1],m[:,j+5])
        sizes.append([raw,len(options)])
        draws.append(options)
        parent=defaultdict(list)
        for i,b in enumerate(x): parent[b[:d]].append(i)
        for g in parent.values():
            if len({x[i][d] for i in g})>1:
                assert len({x[i][d-1] for i in g})==1
                forks.append([d,len(g),int(m[g,5+j].sum()),int(c[g,5+j].sum())])
    accept=valid(x,m,[[b[d-2]*125+b[d-1] for d in D] for b in x])
    samples=[p[:,5:10,1].T]
    assert accept(samples[0])
    attempts=0
    while len(samples)<=B and attempts<2000000:
        ids=rng.integers([len(z) for z in draws],size=(1000,5))
        for row in ids:
            attempts+=1
            trial=np.array([v[j] for v,j in zip(draws,row)])
            if accept(trial): samples.append(trial)
            if len(samples)>B: break
    assert len(samples)==B+1
    samples=np.stack(samples)
    allp=np.tile(p,(len(samples),1,1,1))
    allp[:,:,5:10,1]=samples.transpose(0,2,1)
    allp[:,:,10:,0]=samples.transpose(0,2,1)
    for k in range(0,len(samples),37):
        y=[tuple(samples[k,D.index(j),i] if j in D else v for j,v in enumerate(b)) for i,b in enumerate(x)]
        a,u,v=edges(y)
        assert np.array_equal(a,allp[k]) and np.array_equal(u,m) and np.array_equal(v,c)
        assert design(y)==levels
    result=dict(sizes=sizes,forks=forks,attempts=attempts,accepted=B,
                distinct=len(np.unique(samples[1:],axis=0)),
                movement=[len(np.unique(z,axis=0)) for z in samples[1:].transpose(1,0,2)],
                A=contrast(allp,m),B=contrast(allp,c),seconds=time.perf_counter()-start)
    print(result)
    (out/'coherent.json').write_text(json.dumps(result,indent=1)+'\n')
