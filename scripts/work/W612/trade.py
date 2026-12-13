"""Upper certificate on matches conditional on at most 127 physical exceptions."""
from star import build
from exempt import *
from exempt_audit import check_cover
from scipy.sparse import hstack,vstack

def prices(data,budget=127):
    keys,rows,terms,local=data
    p=83+len(keys)
    n=p+len(groups)+1
    base=hstack([-incidence(rows).T,sparse([{i:1 for i in r} for r in terms],len(keys)),
                 csc_matrix((len(rows),len(groups)+1))],format='csr')
    cost=weights(list(chain(*C)))
    rewards=np.array([sum(cost[e] for e in combinations(r,2)) for r in rows])
    first=[]
    for j,d in enumerate(local):
        for m,v in d.items():
            first.append({p+j:1,n-1:-v,**{83+i:-1 for i in m}})
    first=sparse(first,n)
    objective=np.r_[np.ones(83),np.zeros(len(keys)),-np.ones(len(groups)),budget]
    bounds=[(0,None)]*83+[(-100,100)]*len(keys)+[(None,None)]*len(groups)+[(0,100)]
    active=np.array([len(row)<=2 for row in rows])
    active[[i for z,i in json.loads((OUT/'star.json').read_text())['support']]]=True
    for step in range(100):
        ix=np.flatnonzero(active)
        lp=linprog(objective,A_ub=vstack([first,base[ix]]),b_ub=np.r_[np.zeros(first.shape[0]),-rewards[ix]],
                   bounds=bounds,method='highs',options={'threads':1})
        assert lp.success
        err=base@lp.x+rewards
        more=np.flatnonzero(err>1e-7)
        if not len(more):break
        take=more[np.argsort(-err[more])[:500]]
        active[take]=True
    else:raise RuntimeError('pricing')
    print('LP',step,len(keys),len(ix),lp.fun+1,lp.x[-1],flush=True)
    scale=1000000
    y=np.rint(lp.x[:83]*scale).astype(int).tolist()
    w=np.rint(lp.x[83:p]*scale).astype(int).tolist()
    penalty=int(round(lp.x[-1]*scale))
    value=[sum(w[k] for k in m)+int(z)*scale for m,z in zip(terms,rewards)]
    for r,v in zip(rows,value):y[r[0]]+=max(0,v-sum(y[x] for x in r))
    raw=sum(min(k*penalty+sum(w[i] for i in m) for m,k in d.items()) for d in local)
    ub=(sum(y)+budget*penalty-raw)//scale+1
    fractional=[(float(z),int(j)) for j,z in zip(ix,-lp.ineqlin.marginals[first.shape[0]:]) if z>1e-7]
    print('upper',ub,'support',len(fractional),flush=True)
    return dict(scale=scale,y=y,prices=list(zip(keys,w)),raw=raw,upper=ub,support=fractional,penalty=penalty)

if __name__=='__main__':
    t=time.monotonic()
    sp=json.loads((OUT/'optimal.json').read_text())
    exc=[exceptions(r['cover']) for r in sp]
    for r,e in zip(sp,exc):check_cover(r['cover'],e)
    print(Counter(map(len,exc)))
    data=build()
    cert=prices(data)
    assert all(abs(z-1)<1e-6 for z,i in cert['support'])
    pieces=[data[1][i] for z,i in cert['support']]
    witness=complete(pieces,True,'joint-optimum')
    witness['exceptions']=exceptions(witness['cover'])
    check_cover(witness['cover'],witness['exceptions'])
    print('physical',len(witness['exceptions']),'score',515-sum(map(len,mismatches(witness['cover'],C))))
    cert['witness']=witness
    cert['optimal_exceptions']=exc
    save('trade',cert)
    print(time.monotonic()-t)
