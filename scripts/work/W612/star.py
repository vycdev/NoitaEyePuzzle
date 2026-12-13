"""Price the complete matched-neighbor pattern at each local sign."""
from exempt import *
from scipy.sparse import vstack,hstack
from tight import find

def build():
    index={}
    local=[]
    needed=[[] for _ in range(83)]
    for j,(g,ee) in enumerate(zip(groups,inc)):
        signs={ranks[i] for i in g}
        opts=patterns(g,ee)
        d={}
        for x in signs:
            adj={y for i in ee if x in pairs[i] for y in pairs[i] if y!=x}
            if adj:needed[x].append((j,adj))
        for m,v in opts.items():
            terms=[]
            for x in sorted(signs):
                subset=tuple(sorted({y for i in m if x in pairs[i] for y in pairs[i] if y!=x}))
                if subset:terms.append(index.setdefault((j,x,subset),len(index)))
            d[tuple(terms)]=v
        local.append(d)
    rows=[tuple(map(int,l.split())) for l in bulk.read_text().splitlines()]
    terms=[]
    for i,r in enumerate(rows):
        if i%4000==0:pace()
        a=[]
        for x in r:
            for j,adj in needed[x]:
                s=tuple(sorted(adj.intersection(r)))
                if s:a.append(index[j,x,s])
        terms.append(a)
    return list(index),rows,terms,local

def prices(data):
    keys,rows,terms,local=data
    p=83+len(keys)
    n=p+len(groups)
    base=hstack([-incidence(rows).T,sparse([{i:1 for i in r} for r in terms],len(keys)),
                 csc_matrix((len(rows),len(groups)))],format='csr')
    first=[]
    rhs=[]
    for j,d in enumerate(local):
        for m,v in d.items():
            first.append({p+j:1,**{83+i:-1 for i in m}})
            rhs.append(v)
    first=sparse(first,n)
    objective=np.r_[np.ones(83),np.zeros(len(keys)),-np.ones(len(groups))]
    bounds=[(0,None)]*83+[(-5,5)]*len(keys)+[(None,None)]*len(groups)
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
    print('LP',step,len(keys),len(ix),-lp.fun,flush=True)
    scale=1000000
    y=np.rint(lp.x[:83]*scale).astype(int).tolist()
    w=np.rint(lp.x[83:p]*scale).astype(int).tolist()
    value=[sum(w[k] for k in m) for m in terms]
    for r,v in zip(rows,value):y[r[0]]+=max(0,v-sum(y[x] for x in r))
    raw=sum(min(k*scale+sum(w[i] for i in m) for m,k in d.items()) for d in local)
    lb=-((sum(y)-raw)//scale)
    fractional=[(float(z),int(j)) for j,z in zip(ix,-lp.ineqlin.marginals[len(rhs):]) if z>1e-7]
    print('lower',lb,'support',len(fractional),flush=True)
    return dict(scale=scale,y=y,prices=list(zip(keys,w)),raw=raw,lb=lb,support=fractional)

def guess(data,cert):
    keys,rows,terms,local=data
    best=None
    for trial in range(60):
        g=rng('stars',trial)
        chosen=[];seen=set()
        for z,i in sorted(cert['support'],key=lambda zr:-zr[0]*(1+trial/10*g.random())):
            r=rows[i]
            if not seen.intersection(r):chosen.append(r);seen.update(r)
        sol=complete(chosen,True,'starfill'+str(trial),tries=3)
        if sol:
            e=exceptions(sol['cover'])
            if best is None or len(e)<len(best['exceptions']):
                best=dict(**sol,exceptions=e,attempt=trial)
                print('upper',len(e),flush=True)
            assert len(e)>=cert['lb']
            if len(e)==cert['lb']:break
        pace()
    return best

if __name__=='__main__':
    t=time.monotonic()
    data=build()
    cert=prices(data)
    save('star',cert)
    cert['witness']=guess(data,cert)
    save('star',cert)
    print(time.monotonic()-t)
