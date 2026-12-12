"""Price one through nine binary predictions and check arithmetic in decimal."""
from law import *
from decimal import getcontext

def run():
    start=perf_counter()
    res=t.load(OUT/'law.json')
    assert not res['outside'] and res['max_error']<res['hoeffding']
    ids=np.array(res['eligible'])
    m=np.load(TMP/'law.npy')[ids]
    jac=np.load(TMP/'joints.npy')
    order=np.argsort(m)
    joint=np.sort(jac)
    trace=[]
    for k in range(1,10):
        ix=order[:k]
        charge=m.copy()
        if k>1:charge-=.5*joint[:,1-k:].sum(1)
        low=float(sum(sorted(charge)[:k]))
        if k==2:
            z=m[:,None]+m[None,:]-jac
            np.fill_diagonal(z,np.inf)
            ix=np.array(np.unravel_index(np.argmin(z),z.shape))
            low=float(z.min())
        if k==3:
            low=1.
            for x in range(len(m)-2):
                for y in range(x+1,len(m)-1):
                    cost=m[x]+m[y]-jac[x,y]+m[y+1:]-jac[x,y+1:]-jac[y,y+1:]
                    if np.min(cost)<low:
                        low=float(np.min(cost))
                        ix=np.array([x,y,y+1+int(np.argmin(cost))])
        # Union upper by subtracting intersections along a forest.
        high=float(m[ix].sum()-sum(max(jac[y,ix[:i]]) for i,y in enumerate(ix) if i))
        trace.append(dict(k=k,eligible_lower=low,lower=min(low,res['next_single']),witness=ids[ix].tolist(),upper=high))
    print(trace,flush=True)
    t.save(OUT/'threshold.json',trace)
    # Independent high precision integer histogram aggregation by first letter.
    getcontext().prec=32
    total=np.zeros(len(pairs),object)
    errors=np.zeros_like(jac,dtype=object)
    for label,text in runes[24:]:
        single,_=compute(text,precise=True)
        cross=compute(text,ids,precise=True)
        total+=single
        errors+=cross
        print(label,perf_counter()-start,flush=True)
    max_single=float(np.abs((total/24).astype(float)-np.load(TMP/'law.npy')).max())
    max_double=float(np.abs((errors/24).astype(float)-jac-np.diag(m)).max())
    assert max(max_single,max_double)<1e-10
    t.save(OUT/'decimal.json',dict(precision=getcontext().prec,singles=max_single,
           intersections=max_double,seconds=perf_counter()-start))
if __name__=='__main__':run()
