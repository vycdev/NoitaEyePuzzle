"""Seek a padded witness at a given cost. Restricted search has no exclusion credit."""
from reduce import *

def find(rows,cost,slack,budget,target,seed=595):
    rng=np.random.default_rng(seed)
    ids=np.arange(len(cost))
    if not len(ids):return
    small=np.argsort(slack,kind='stable')
    print('slack',len(cost),np.quantile(slack,[0,.001,.01,.1,.25,.5,1]),flush=True)
    for k in (700,1500,3000,6000,10000):
        # Preserve the least expensive supports for every sign.
        if len(ids)>k:
            have=set(small[:k//2].tolist())
            for x in range(1,84):
                idx=ids[(rows==x).any(axis=1)]
                if len(idx):
                    have.update(idx[np.argsort(slack[idx])[:12]].tolist())
            have.update(rng.choice(small[:min(len(ids),10*k)],k//2,replace=False).tolist())
            use=np.array(sorted(have))
        else:use=ids
        A=incidence(rows[use],True)
        rhs=np.r_[27,np.ones(83)]
        mat=vstack([A,csc_matrix(cost[use][None,:])],format='csc')
        res=milp(np.zeros(len(use)),integrality=1,bounds=Bounds(0,1),
                 constraints=LinearConstraint(mat,np.r_[rhs,0],np.r_[rhs,target]),
                 options={'time_limit':4,'presolve':False,'threads':1,'mip_detect_symmetry':False})
        print(k,len(use),res.message,flush=True)
        if res.x is not None:
            sol=use[res.x>0.5]
            return [[int(a)-1 for a in rows[i] if a] for i in sol]
        if len(ids)<=k:return

def accept(w,name,target):
    b=csv_bodies()
    p=verify(b,w,True)
    p1=[[pads(v,r,1,1) for v in b] for r in w]
    specials=[r for r,g in zip(w,p1) if not all(g)]
    cuts=[[i for i,(s,_) in enumerate(group) if s] for group in p]
    scores=dict(pools=sum(bool(c) for c in cuts),cells=sum(map(len,cuts)),
                groups=len(specials),population=sum(map(len,specials)))
    assert scores[name]<=target
    return dict(cover=w,padded=p,one_ticket=p1,cuts=cuts,specials=specials,scores=scores)

if __name__=='__main__':
    rows,mask=table()
    name=sys.argv[1]
    target=int(sys.argv[2])
    t=time.monotonic()
    red=reduce(rows,mask,name,target)
    w=find(*red,target)
    if w:
        data=accept(w,name,target)
        print(data['scores'])
        save(f'target_{name}{target}',dict(**data,seconds=time.monotonic()-t))
