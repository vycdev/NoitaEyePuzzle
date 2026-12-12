"""Corroborate packet minima by a hitting-set relaxation independent of DFS."""
from collections import Counter
import warnings
from scipy.sparse import coo_matrix
from scipy.optimize import milp,LinearConstraint,Bounds
from minimal import extend
from bound import cover
from nodes import NODES,t,OUT,perf_counter,np
from replay import read


def certificates(src,rows):
    # Maximal independent sets via two traversals and a bipartite assignment.
    patterns=[]
    left=np.unique(src[NODES],return_inverse=True)[1]
    for r in rows:
        mask=27*left+np.unique(r[NODES],return_inverse=True)[1]
        patterns.append(mask)
    patterns,freq=np.unique(patterns,axis=0,return_counts=True)
    family=[]
    ones=np.ones(len(NODES))
    for p in patterns:
        a=frozenset(cover(p,ones))
        b=extend(p,set())
        c=frozenset(115-j for j in extend(p[::-1],set()))
        family.append({a,b,c})
    return patterns,freq,family


def program(family,freq,target,k,remaining):
    # Share a variable across identical collections of necessary inequalities.
    counts=Counter()
    for c,v in zip(family,freq):
        counts[frozenset(c)]+=int(v)
    n=len(counts)
    rs=list([0]*116)+[1]*n
    cs=list(range(116+n))
    vals=[1]*116+[-v for v in counts.values()]
    j=2
    for i,group in enumerate(counts):
        for clause in group:
            assert clause
            rs.extend([j]*(1+len(clause)))
            cs.extend([i+116,*clause])
            vals.extend([1]+[-1]*len(clause))
            j+=1
    A=coo_matrix((vals,(rs,cs)),shape=(j,116+n)).tocsc()
    rhs=np.r_[k,-target,np.zeros(j-2)]
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options detected.*threads')
        return milp(np.zeros(116+n),integrality=np.r_[np.ones(116),np.zeros(n)],
               bounds=Bounds(0,1),constraints=LinearConstraint(A,-np.inf,rhs),
               options=dict(time_limit=remaining,threads=1,mip_rel_gap=0))


def audit(r,single):
    _,src,rows=read(r['index'])
    k=single['trace'][-1]['n']-1
    target=single['target']
    patterns,freq,family=certificates(src,rows)
    start=perf_counter()
    status='cap'
    for step in range(50):
        remaining=45-(perf_counter()-start)
        if remaining<=0:
            break
        res=program(family,freq,target,k,remaining)
        if res.status==2:
            status='infeasible'
            break
        if not res.success:
            break
        chosen=set(np.flatnonzero(res.x[:116]>.5).tolist())
        assert len(chosen)<=k
        # Separate every matching pattern, including those not currently paid.
        additions=0
        for p,c in zip(patterns,family):
            sub=p[list(chosen)]
            if len(set(sub))==len(set(sub%27))==len(set(sub//27)) and all(chosen&z for z in c):
                c.add(extend(p,chosen))
                additions+=1
        if not additions:
            a,b=np.triu_indices(len(chosen),1)
            idx=np.array(NODES)[sorted(chosen)]
            x,y=idx[a],idx[b]
            hits=((src[x]==src[y])!=(rows[:,x]==rows[:,y])).any(axis=1).sum()
            raise AssertionError((idx,hits,target))
    return dict(rune=r['rune'],k=k,status=status,rounds=step+1,seconds=perf_counter()-start)


if __name__=='__main__':
    start=perf_counter()
    data=[]
    for name in ['test','train']:
        a=t.load(OUT/(name+'.json'))['records']
        b=t.load(OUT/('single_'+name+'.json'))['records']
        for r,q in zip(a,b):
            if q['trace'][-1]['n']<=5:
                continue
            result=audit(r,q)
            print(result,flush=True)
            data.append(result)
            t.save(OUT/'check_minima.json',dict(records=data,seconds=perf_counter()-start))
