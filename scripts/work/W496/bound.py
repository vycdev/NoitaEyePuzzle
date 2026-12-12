"""Upper certificate. A rejected base pays at least one selected cell per cover."""
from replay import read, np, OUT, t, perf_counter
from scipy.optimize import linprog, linear_sum_assignment
from scipy.sparse import coo_matrix
import sys
SCALE=10**6


def groups(which):
    pairs=[]
    for r in t.load(OUT/(which+'.json'))['records']:
        stages,src,rows=read(r['index'])
        assert len(rows)==r['D']
        _,a=np.unique(src,return_inverse=True)
        for row in rows:
            _,b=np.unique(row,return_inverse=True)
            pairs.append((a*27+b).astype(np.int32))
    return np.unique(np.array(pairs),axis=0,return_counts=True)


def cover(pair,x):
    # Largest weight subset on which the two partitions agree.
    cost=np.bincount(pair,weights=x,minlength=729).reshape(27,27)
    a,b=linear_sum_assignment(cost,maximize=True)
    return np.flatnonzero(b[pair//27]!=pair%27)


def verify(pair,indices):
    deleted=set(indices)
    f,g={},{}
    for j,key in enumerate(pair.tolist()):
        if j in deleted:
            continue
        a,b=divmod(key,27)
        assert f.setdefault(a,b)==b and g.setdefault(b,a)==a


def certify(pairs,w,cuts,prices):
    # Ignore all numerical tolerance. Each priced cover gives a valid inequality.
    loads=np.zeros(pairs.shape[1],dtype=np.int64)
    excess=w*SCALE
    for (i,cells),price in zip(cuts,prices):
        if price>0:
            verify(pairs[i],cells)
            loads[list(cells)]+=price
            excess[i]-=price
    residual=int(excess.clip(min=0).sum())
    bounds=(np.cumsum(sorted(loads,reverse=True))+residual)//SCALE
    bounds=np.minimum(bounds,w.sum())
    return dict(load=loads.tolist(),residual=residual,bounds=bounds.tolist(),
                positive=int((prices>0).sum()))


def solve(pairs,w,k=12,export=None):
    dim=pairs.shape[1]
    n=len(pairs)
    cuts=[]
    x=np.ones(dim)
    y=np.ones(n)*226
    rows=[]
    for step in range(15):
        before=len(cuts)
        for i,pair in enumerate(pairs):
            if y[i]>1e-8:
                cells=cover(pair,x)
                if x[cells].sum()<y[i]-1e-8:
                    cuts.append((i,tuple(cells.tolist())))
        if before==len(cuts):
            break
        # Row indices 0 = size constraint, then one per cover.
        ri=[0]*dim
        ci=list(range(dim))
        val=[1]*dim
        for row,(i,cells) in enumerate(cuts,1):
            ri.extend([row]*(1+len(cells)))
            ci.append(dim+i)
            ci.extend(cells)
            val.append(1)
            val.extend([-1]*len(cells))
        A=coo_matrix((val,(ri,ci)),shape=(1+len(cuts),dim+n)).tocsc()
        res=linprog(np.r_[np.zeros(dim),-w],A,np.r_[k,np.zeros(len(cuts))],
                    bounds=(0,1),method='highs-ipm' if export else 'highs-ds',
                    options=dict(threads=1,time_limit=180 if export else 90))
        if not res.success:
            print(res.message,flush=True)
            break
        x,y=res.x[:dim],res.x[dim:]
        prices=np.rint(-SCALE*res.ineqlin.marginals[1:]).astype(np.int64)
        cert=certify(pairs,w,cuts,prices)
        cert.update(cuts=len(cuts),lp=-res.fun)
        print(step,len(cuts),-res.fun,cert['bounds'][k-1],w.sum(),flush=True)
        if export:
            export(cuts,prices)
        rows.append(cert)
        if cert['bounds'][k-1]*10<9*w.sum():
            break
    assert rows
    return rows


if __name__=='__main__':
    start=perf_counter()
    which=sys.argv[1]
    pairs,w=groups(which)
    history=solve(pairs,w)
    t.save(OUT/('bound_'+which+'.json'),dict(D=int(w.sum()),n=len(w),rounds=history,
                                            seconds=perf_counter()-start))
