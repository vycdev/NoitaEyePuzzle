"""Price anonymous pool columns. Use integer arithmetic for all lower bounds."""
from ranks import *
from scipy.optimize import linprog,milp,LinearConstraint,Bounds
from scipy.sparse import csc_matrix, vstack

def incidence(rows,fixed):
    n=len(rows)
    ij=rows.astype(np.int32).ravel()-1
    mat=csc_matrix((np.ones(n*5),(ij+1,np.repeat(np.arange(n),5))),shape=(84,n))
    if fixed:return vstack([csc_matrix(np.ones((1,n))),mat[1:]],format="csc")
    return mat[1:]

def maxima(rows,y):
    # Include 0 padding at zero price
    return sum(y[rows[:,j]] for j in range(5))

def price(rows,cost,fixed,active,limit=60):
    rhs=np.ones(84 if fixed else 83)
    if fixed:rhs[0]=27
    for it in range(limit):
        idx=np.flatnonzero(active)
        lp=linprog(cost[idx],A_eq=incidence(rows[idx],fixed),b_eq=rhs,method='highs',options={'threads':1})
        assert lp.success,lp.message
        y=np.rint(lp.eqlin.marginals[-83:]*1000000).astype(np.int64)
        p=np.r_[0,y]
        excess=maxima(rows,p)-cost*1000000
        high=int(excess.max())
        num=int(y.sum())-(27*high if fixed else 0)
        denom=1000000 if fixed else 1000000+high
        low=-(-num//denom)
        print(it,len(idx),round(lp.fun,5),low,high,flush=True)
        if low>=lp.fun-1e-6 or (not fixed and high<50) or (fixed and high+lp.eqlin.marginals[0]*1e6<50):break
        # Diversify the most violated constraints across the 83 labels.
        for j in range(0,len(rows),150000):
            a=np.arange(j,min(len(rows),j+150000))
            if len(a)>60:a=a[np.argpartition(excess[a],-60)[-60:]]
            active[a]=True
    assert num>(low-1)*denom
    return dict(weights=y.tolist(),maximum=high,numerator=num,denominator=denom,lower=low),high-excess

def integer(rows,cost,fixed,active,lower,slack,seed):
    rng=np.random.default_rng(seed)
    best=None
    for count in (0,10000,50000):
        if count:
            more=np.flatnonzero(slack<=np.min(slack)+1000000)
            active[rng.choice(more,min(count,len(more)),replace=False)]=True
        idx=np.flatnonzero(active)
        rhs=np.ones(84 if fixed else 83)
        if fixed:rhs[0]=27
        mat=incidence(rows[idx],fixed)
        res=milp(cost[idx].astype(float),integrality=1,bounds=Bounds(0,1),
                 constraints=LinearConstraint(mat,rhs,rhs),
                 options={'time_limit':30,'mip_abs_gap':0.01,'threads':1})
        print('integer',count,res.fun,res.message,flush=True)
        if res.x is not None:
            chosen=idx[res.x>0.5]
            val=int(cost[chosen].sum())
            witness=[[int(a)-1 for a in row if a] for row in rows[chosen]]
            if best is None or val<best[0]:best=(val,witness)
            if val==lower:break
    if best is None:raise TimeoutError("No restricted integer incumbent")
    return best

def run(name,allrows,masks):
    t=time.monotonic()
    fixed=name in ('pools','cells')
    if name=='zero':
        rows=allrows[masks==0]
    else:rows=allrows
    if name=='pools':cost=(masks!=0).astype(np.int64)
    elif name=='cells':cost=np.array([bin(i).count('1') for i in range(512)],dtype=np.int64)[masks]
    else:cost=np.ones(len(rows),dtype=np.int64)
    active=rows[:,1]==0
    active[np.random.default_rng(595).integers(len(rows),size=2000)]=True
    if fixed:
        # Seed feasibility with the first verified cover.
        for row in read_json(OUT/'arm1.json')['cover']:
            key=np.array(sorted([a+1 for a in row],reverse=True)+[0]*(5-len(row)))
            ids=np.flatnonzero(rows[:,0]==key[0])
            hits=ids[np.all(rows[ids]==key,axis=1)]
            assert len(hits)==1
            active[hits]=True
        active[(masks==0)&(rows[:,2]==0)]=True
    bound,slack=price(rows,cost,fixed,active)
    if fixed:
        save('bound_'+name,dict(name=name,**bound,seconds=time.monotonic()-t))
        return
    val,w=integer(rows,cost,fixed,active,bound['lower'],slack,595)
    pads=verify(csv_bodies(),w,name!='zero',target=27 if fixed else len(w))
    cells=[sum(s>0 for s,b in group) for group in pads]
    assert val==dict(zero=len(w),free=len(w),pools=sum(c>0 for c in cells),cells=sum(cells))[name]
    result=dict(name=name,**bound,value=val,cover=w,padded=pads,seconds=time.monotonic()-t)
    save('bound_'+name,result)
    print(name,bound['lower'],val,result['seconds'],flush=True)
if __name__=='__main__':
    rows,mask=table()
    for name in sys.argv[1:]:run(name,rows,mask)
