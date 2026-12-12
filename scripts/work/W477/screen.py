"""Run from repository root with python -B scripts/work/W477/screen.py."""
import csv, json, math, sys, time
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
sys.path.insert(0,'scripts')
import corpus

D=(2,5,9,20,24)
S=(-1,0,1)
names='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
out=Path('results/work/W477')
B=9999
seed=20261203477
def mid(x): return x//5%5

def read():
    m=corpus.load()
    rows=defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            rows[r['message']].append((int(r['index']),r['digits_base5'],int(r['value'])))
    bodies=[]
    for n in names:
        tri=corpus.triangles(m[n]['rows'])
        assert rows[n]==[(t['index'],''.join(map(str,t['digits'])),t['value']) for t in tri]
        assert [x[2] for x in rows[n]]==m[n]['values']
        bodies.append(tuple(m[n]['values'][1:]))
    assert sum(map(len,bodies))==1027 and all(x[0]==66 for x in bodies)
    return bodies

def trie(bodies):
    tree=defaultdict(lambda:defaultdict(list))
    for n,x in zip(names,bodies):
        for j,c in enumerate(x):
            tree[x[:j]][c].append(n)
    branches=[(len(k),v) for k,v in tree.items() if len(v)>1]
    assert sorted(set(j for j,v in branches))==list(D)
    return sorted(branches,key=lambda z:z[0])

def edges(bodies):
    pairs=[]; mask=[]; unique=[]
    for x in bodies:
        counts=Counter(zip(x,x[1:]))
        line=[(x[d+s-1],x[d+s]) for s in S for d in D]
        pairs.append(line)
        mask.append([counts[p]==1 for p in line])
        unique.append([x[:d+s+1] for s in S for d in D])
    mask=np.array(mask)
    col=mask.copy()
    for j in range(15):
        seen=set()
        for i in np.flatnonzero(mask[:,j]):
            k=unique[i][j]
            col[i,j]=k not in seen
            seen.add(k)
    return np.array(pairs),mask,col

def entropy(v):
    c=Counter(v)
    return -sum(t/len(v)*math.log2(t/len(v)) for t in c.values())

def tab(z):
    x,y=z.T.tolist()
    joint=Counter(zip(x,y))
    l,r=Counter(x),Counter(y)
    n=len(z)
    mi=sum(c/n*math.log2(n*c/(l[a]*r[b])) for (a,b),c in joint.items())
    assert abs(mi-(entropy(x)+entropy(y)-entropy(list(zip(x,y)))))<1e-11
    return dict(n=n,mi=mi,counts=sorted((a,b,c) for (a,b),c in joint.items()))

def ways(a):
    return math.factorial(len(a))//math.prod(math.factorial(k) for k in Counter(a).values())

def groups(mask,arm):
    if arm=='A':
        g=defaultdict(list)
        for i,row in enumerate(mask): g[tuple(row)].append(i)
        return [np.array(idx) for idx in g.values()]
    return [np.flatnonzero(k) for k in mask.T]

def test(p,mask,arm,rng,detail=False):
    a=mid(p)
    g=groups(mask,arm)
    right=a[:,:,1]
    labels=effective=1
    key=[]
    vals=[[] for _ in S]
    for j,idx in enumerate(g):
        v=[tuple(right[i,mask[i]]) for i in idx] if arm=='A' else right[idx,j].tolist()
        labels*=math.factorial(len(idx))
        effective*=ways(v)
        if len(idx)<2: order=idx[None,:].repeat(B+1,0)
        else: order=np.vstack((idx,rng.permuted(np.tile(idx,(B,1)),axis=1)))
        if detail: key.append(order.astype(np.int8))
        for t in (np.flatnonzero(mask[idx[0]]) if arm=='A' else [j]):
            if len(idx): vals[t//5].append(5*a[idx,t,0]+right[order,t])
    scores=[]
    for s,parts in enumerate(vals):
        codes=np.hstack(parts)
        n=codes.shape[1]
        h=np.bincount((codes+25*np.arange(B+1)[:,None]).ravel(),minlength=25*(B+1)).reshape(-1,5,5)
        f=np.arange(n+1)/n
        f[1:]*=np.log2(f[1:])
        mi=f[h].sum((1,2))-f[h[0].sum(0)].sum()-f[h[0].sum(1)].sum()
        assert abs(mi[0]-tab(a[:,5*s:5*s+5][mask[:,5*s:5*s+5]])['mi'])<1e-10
        scores.append(mi)
    t=scores[1]-np.maximum(scores[0],scores[2])
    tail=int(np.count_nonzero(t>=t[0]-1e-10))
    ans=dict(t=float(t[0]),p=tail/(B+1),tail=tail,labels=labels,effective=effective,
             levels=len(np.unique(t.round(10))),range=[float(t.min()),float(t.max())],
             detected=bool(t[0]>1e-10 and tail<=500 and effective>=20 and np.ptp(t)>1e-10))
    if detail:
        ans.update(groups=[i.tolist() for i in g],draws_distinct=len(set(map(bytes,np.hstack(key)[1:]))),
                   rights_distinct=len(set(map(bytes,np.hstack([np.hstack(v) for v in vals])[1:].astype('u1')))),
                   null_mean=float(t[1:].mean()),null95=float(np.quantile(t[1:],.95)))
    return ans

def evaluate(bodies,rng,detail=False):
    p,m,c=edges(bodies)
    ans={k:test(p,v,k,rng,detail) for k,v in zip('AB',(m,c))}
    if detail:
        ans['edges']=p.tolist()
        ans['masks']=[x.astype(int).tolist() for x in (m,c)]
        for label,mask in zip(('all','kept','collapsed'),(np.ones_like(m),m,c)):
            ans[label]=[]
            for s in range(3):
                sl=slice(5*s,5*s+5)
                z=p[:,sl][mask[:,sl]]
                ans[label].append(dict(raw=tab(z),digit=tab(mid(z)),sizes=mask[:,sl].sum(0).tolist()))
    return ans

def plant(lengths,alphabet,rng):
    arr=[]
    for n in lengths:
        x=[66]
        for j in range(1,n):
            v=alphabet[alphabet!=x[-1]]
            if j in D: v=v[mid(v)==mid(x[-1])]
            x.append(int(rng.choice(v)))
        arr.append(tuple(x))
    return arr

if __name__=='__main__':
    start=time.perf_counter()
    rng=np.random.default_rng(seed)
    x=read()
    alpha=np.unique(np.concatenate(x))
    assert len(alpha)==83
    result=dict(trie=trie(x),eye=evaluate(x,rng,True))
    controls=[evaluate(plant(list(map(len,x)),alpha,rng),rng) for _ in range(24)]
    result.update(controls=controls,passed=sum(all(r[k]['detected'] for k in 'AB') for r in controls),
                  seconds=time.perf_counter()-start)
    (out/'screen.json').write_text(json.dumps(result,indent=1)+'\n')
    print(result['trie'],result['passed'],result['seconds'])
    for k in 'AB': print(k,result['eye'][k])
    for k in ('all','kept','collapsed'):
        print(k,[(z['sizes'],z['raw']['mi'],z['digit']['mi']) for z in result['eye'][k]])
