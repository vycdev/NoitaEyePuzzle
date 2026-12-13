"""Minimum endpoint exceptions, with piece prices and optional local patterns."""
from pieces import *
from complete import complete
from audit import partitions
from scipy.sparse import hstack,vstack,eye

def physical():
    loc={}
    edges=set()
    for r in json.loads(A.read_text())['rows']:
        legs=[[loc.setdefault((n,j),len(loc)) for j in range(s,e)]
              for n,(s,e) in zip(r['bodies'],r['coordinates'])]
        edges.update(tuple(sorted(z)) for z in zip(*legs))
    ranks=[B[NAMES.index(n)][j] for n,j in loc]
    edges=sorted(edges)
    pairs=[tuple(sorted((ranks[x],ranks[y]))) for x,y in edges]
    groups=components(edges,len(loc))
    assert len(loc)==363 and len(edges)==365 and max(map(len,groups))==5
    return list(loc),edges,ranks,pairs,groups

loc,edges,ranks,pairs,groups=physical()
inc=[list(i for i,(a,b) in enumerate(edges) if a in g) for g in groups]
@lru_cache(None)
def cost(bad):
    if not bad:return ()
    x,y=edges[bad[0]]
    return min(((a,)+cost(tuple(i for i in bad if a not in edges[i])) for a in (x,y)),key=len)

def exceptions(cover):
    ids={x:i for i,row in enumerate(cover) for x in row}
    out=[]
    for group,ee in zip(groups,inc):
        bad=tuple(i for i in ee if ids[pairs[i][0]]!=ids[pairs[i][1]])
        chosen=cost(bad)
        assert all(set(chosen).intersection(edges[i]) for i in bad)
        independent=max(k for k in range(len(group)+1) if any(
                all(not set(edges[i])<=set(s) for i in bad) for s in combinations(group,k)))
        assert independent+len(chosen)==len(group)
        out.extend(chosen)
    return sorted(out)

def patterns(g,ee):
    signs=sorted({ranks[v] for v in g})
    opts={}
    for p in partitions(len(signs)):
        rows=[tuple(signs[x] for x in r) for r in p]
        if not all(ok(r) for r in rows):continue
        matched=tuple(i for i in ee if any(set(pairs[i])<=set(r) for r in rows))
        opts[matched]=len(cost(tuple(i for i in ee if i not in matched)))
    return opts

def sparse(entries,n):
    ri,ci,v=[],[],[]
    for i,d in enumerate(entries):
        for j,w in d.items():
            ri.append(i);ci.append(j);v.append(w)
    return csc_matrix((v,(ri,ci)),shape=(len(entries),n))

def fixed_graph():
    used=set()
    for i,(x,y) in enumerate(edges):
        if not ok(pairs[i]) and x not in used and y not in used:
            used.update([x,y])
    return len(used)//2

def make_data():
    rows=[tuple(map(int,line.split())) for line in bulk.read_text().splitlines()]
    pos={}
    for j,e in enumerate(pairs):pos.setdefault(e,[]).append(j)
    matrix=sparse([{j:1 for e in combinations(row,2) for j in pos.get(e,[])} for row in rows],len(edges))
    return rows,matrix,incidence(rows).T

def bound(data,local):
    rows,mat,charge=data
    n=len(edges);a=83+n
    base=hstack([-charge,mat],format='csr')
    if local:
        opts=[patterns(g,ee) for g,ee in zip(groups,inc)]
        constraints=[]
        rhs=[]
        for j,d in enumerate(opts):
            for m,k in d.items():
                constraints.append({a+j:1,**{83+i:-1 for i in m}})
                rhs.append(k)
        first=sparse(constraints,a+len(groups))
        bounds=[(0,None)]*83+[(-8,8) if x!=y else (0,0) for x,y in pairs]+[(None,None)]*len(groups)
        objective=np.r_[np.ones(83),np.zeros(n),-np.ones(len(groups))]
        base=hstack([base,csc_matrix((len(rows),len(groups)))],format='csr')
    else:
        first=sparse([{83+i:1 for i,e in enumerate(edges) if j in e} for j in range(len(loc))],a)
        rhs=[1]*len(loc)
        objective=np.r_[np.ones(83),-np.ones(n)]
        bounds=[(0,None)]*83+[(0,1 if x!=y else 0) for x,y in pairs]
    active=np.array([len(row)<=2 for row in rows])
    for step in range(100):
        ix=np.flatnonzero(active)
        lp=linprog(objective,A_ub=vstack([first,base[ix]]),b_ub=np.r_[rhs,np.zeros(len(ix))],
                   bounds=bounds,method='highs',options={'threads':1})
        assert lp.success
        err=base@lp.x
        more=np.flatnonzero(err>1e-7)
        if not len(more):break
        take=more[np.argsort(-err[more])[:500]]
        active[take]=True
        pace()
    else:raise RuntimeError('pricing')
    print(local,step,len(ix),-lp.fun,flush=True)
    scale=1000000
    y=np.rint(lp.x[:83]*scale).astype(int).tolist()
    w=np.rint(lp.x[83:a]*scale).astype(int).tolist()
    if not local:
        for j in range(len(loc)):
            js=[i for i,e in enumerate(edges) if j in e]
            for i in js:
                w[i]-=min(w[i],max(0,sum(w[k] for k in js)-scale))
    value=(mat@w).round().astype(int).tolist()
    for r,v in zip(rows,value):y[r[0]]+=max(0,v-sum(y[x] for x in r))
    if local:
        raw=sum(min(k*scale+sum(w[i] for i in m) for m,k in d.items()) for d in opts)
    else:raw=sum(w)
    lb=-((sum(y)-raw)//scale)
    fractional=[(float(z),rows[j]) for j,z in zip(ix,-lp.ineqlin.marginals[len(rhs):]) if z>1e-7]
    print('lower',lb,'support',len(fractional),flush=True)
    best=None
    for trial in range(60):
        g=rng('physical'+str(local),trial)
        chosen=[];seen=set()
        for z,r in sorted(fractional,key=lambda zr:-zr[0]*(1+trial/10*g.random())):
            if not seen.intersection(r):chosen.append(r);seen.update(r)
        sol=complete(chosen,True,'fill'+str(trial),tries=3)
        if sol:
            e=exceptions(sol['cover'])
            if best is None or len(e)<len(best['exceptions']):
                best=dict(**sol,exceptions=e,attempt=trial)
                print('upper',len(e),flush=True)
            assert len(e)>=lb
            if len(e)==lb:break
        pace()
    return dict(local=local,scale=scale,y=y,w=w,raw=raw,lb=lb,witness=best)

if __name__=='__main__':
    t=time.monotonic()
    sp=[exceptions(r) for r in S0]
    data=make_data()
    print('sparse',Counter(map(len,sp)),'disjoint',fixed_graph())
    out=dict(loc=loc,edges=edges,sparse=sp,disjoint=fixed_graph())
    for arm in (False,True):
        out[str(arm)]=bound(data,arm)
        save('exempt',out)
    print(time.monotonic()-t)
