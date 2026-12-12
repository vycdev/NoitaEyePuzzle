"""Price a second necessary condition: two selected endpoints of a bad edge.
First-order primal-dual iteration just proposes certificates; any nonnegative
prices work. No optimization convergence assumption is made.
"""
from nodes import groups,NODES,t,OUT,perf_counter,np
from bound import cover,SCALE
from scipy.sparse import csr_matrix
import sys
a,b=np.triu_indices(116,1)


def edges(pairs):
    # Sparse incidence: graphs by conflicting unordered node pair.
    start=[0]
    indices=[]
    for p in pairs:
        x,y=divmod(p,27)
        cols=np.flatnonzero((x[a]==x[b])!=(y[a]==y[b]))
        start.append(start[-1]+len(cols))
        indices.append(cols)
    return csr_matrix((np.ones(start[-1]),np.concatenate(indices),start),
                      shape=(len(pairs),len(a)))


def bound(w,k,C,E,ids,alpha,beta,orient):
    # Integer costs. A graph may always be covered by paying its remaining mass.
    ac=np.maximum(0,np.rint(alpha*SCALE)).astype(np.int64)
    be=np.maximum(0,np.rint(beta*SCALE)).astype(np.int64)
    cv=C.astype(np.int64)
    q=E.astype(np.int64).T@be
    u=np.clip(np.rint(q*orient).astype(np.int64),0,q)
    z=np.zeros((116,116),dtype=np.int64)
    z[a,b],z[b,a]=u,q-u
    loads=cv.T@ac+np.sort(z,axis=1)[:,1-k:].sum(axis=1)
    left=w*SCALE-be
    np.subtract.at(left,ids,ac)
    res=int(left.clip(min=0).sum())
    val=int((res+sum(sorted(loads,reverse=True)[:k]))//SCALE)
    return val,(ac,be,u),dict(load=loads.tolist(),residual=res)


def export(path,C,ids,cert):
    ac,be,u=cert
    with path.open('w') as f:
        for i in np.flatnonzero(ac):
            mask=sum(1<<int(j) for j in C.indices[C.indptr[i]:C.indptr[i+1]])
            print('c',ids[i],ac[i],hex(mask),file=f)
        for i in np.flatnonzero(be):
            print('e',i,be[i],file=f)
        for i in np.flatnonzero(u):
            print('u',i,u[i],file=f)


def audit(path,pairs,w,k):
    # Enumerate charged edges without using any sparse products or optimizer.
    residual=[SCALE*int(v) for v in w]
    loads=[0]*116
    edge=[0]*len(a)
    out=[0]*len(a)
    with path.open() as f:
        for line in f:
            mode,i,v,*tail=line.split()
            i,v=int(i),int(v)
            assert v>0
            if mode=='u':
                out[i]+=v
                continue
            residual[i]-=v
            if mode=='c':
                mask=int(tail[0],0)
                F,G={},{}
                for j,p in enumerate(pairs[i]):
                    if mask>>j&1:
                        loads[j]+=v
                    else:
                        x,y=divmod(int(p),27)
                        assert F.setdefault(x,y)==y and G.setdefault(y,x)==x
            else:
                assert mode=='e'
                x,y=divmod(pairs[i],27)
                for j in np.flatnonzero((x[a]==x[b])!=(y[a]==y[b])):
                    edge[j]+=v
    adj=[[] for _ in loads]
    for i,(l,r) in enumerate(zip(a,b)):
        assert 0<=out[i]<=edge[i]
        adj[l].append(out[i])
        adj[r].append(edge[i]-out[i])
    top=[x+sum(sorted(y,reverse=True)[:k-1]) for x,y in zip(loads,adj)]
    return (sum(sorted(top,reverse=True)[:k])+sum(max(0,x) for x in residual))//SCALE


def solve(which,pairs,w,E,k,deadline):
    start=perf_counter()
    n=len(pairs)
    # x=selected nodes, v=selected pairs, y=covered patterns.
    x=np.full(116,k/116.)
    v=np.full(len(a),k*(k-1)/(116*115))
    y=np.ones(n)
    alpha=np.empty(0)
    beta=np.zeros(n)
    mu=np.zeros(116)
    lam=np.zeros((116,116))
    tau=0.
    best=int(w.sum())
    record=[]
    sets={}
    mult=6.
    rate=.96
    def sums(arr):
        return np.bincount(a,arr,minlength=116)+np.bincount(b,arr,minlength=116)
    de=E.sum(axis=1).A1
    dv=E.sum(axis=0).A1
    for step in range(1,30001):
        if perf_counter()>deadline-3:
            break
        if step in (1,251,751,1501,3001,6001,12001):
            for i,p in enumerate(pairs):
                if step!=1 and y[i]<.001:
                    continue
                c=cover(p,x+1e-10)
                if step==1 or x[c].sum()<y[i]-.0001:
                    sets[i,tuple(c)]=1
            ids=np.array([key[0] for key in sets])
            sizes=np.array([len(key[1]) for key in sets])
            cols=np.concatenate([np.array(key[1],dtype=np.int32) for key in sets])
            C=csr_matrix((np.ones(len(cols)),cols,np.r_[0,np.cumsum(sizes)]),
                         shape=(len(sets),116))
            alpha=np.pad(alpha,(0,len(sets)-len(alpha)))
            dx=C.sum(axis=0).A1+115+k
            dy=1+np.bincount(ids,minlength=n)
            avg=np.zeros(116)
            # Running dual averages damp oscillations within each fixed matrix.
            aa=np.zeros_like(alpha)
            bb=np.zeros_like(beta)
            ll=np.zeros_like(lam)
            mm=np.zeros_like(mu)
            period=0
        # Diagonal primal-dual steps; dual prices for degree equality, pair <=
        # either endpoint, graph <= cover, graph <= sum of disputed pairs.
        grad=C.T@alpha+(k-1)*mu+lam.sum(axis=1)-tau
        xn=np.clip(x+mult*rate*grad/dx,0,1)
        vn=np.clip(v+mult*rate*(E.T@beta-mu[a]-mu[b]-lam[a,b]-lam[b,a])/(dv+4),0,1)
        yn=np.clip(y+mult*rate*(w-beta-np.bincount(ids,alpha,minlength=n))/dy,0,1)
        xx,vv,yy=2*xn-x,2*vn-v,2*yn-y
        x,v,y=xn,vn,yn
        tau+=rate*(xx.sum()-k)/(116*mult)
        mu+=rate*(sums(vv)-(k-1)*xx)/((115+k-1)*mult)
        lam[a,b]=np.maximum(0,lam[a,b]+rate*(vv-xx[a])/(2*mult))
        lam[b,a]=np.maximum(0,lam[b,a]+rate*(vv-xx[b])/(2*mult))
        alpha=np.maximum(0,alpha+rate*(yy[ids]-C@xx)/((sizes+1)*mult))
        beta=np.maximum(0,beta+rate*(yy-E@vv)/((1+de)*mult))
        aa+=alpha
        bb+=beta
        ll+=lam
        mm+=mu
        period+=1
        if step%250==0:
            for al,be,l,m in [(aa/period,bb/period,ll/period,mm/period),(alpha,beta,lam,mu)]:
                q=E.T@be
                delta=l[a,b]+m[a]-l[b,a]-m[b]
                orient=np.clip(.5+.5*delta/np.maximum(q,1e-10),0,1)
                val,cert,stats=bound(w,k,C,E,ids,al,be,orient)
                if val<best:
                    best=val
                    best_data=(C,ids,cert,stats)
            record.append([step,len(sets),best,round(float(y@w),3)])
            if step%1000==0:
                print(which,k,record[-1],round(perf_counter()-start,2),flush=True)
            if 10*best<9*w.sum():
                break
    data=dict(k=k,history=record,seconds=perf_counter()-start)
    if 10*best<9*w.sum():
        C,ids,cert,stats=best_data
        path=OUT/f'edge_{which}_{k}.txt'
        export(path,C,ids,cert)
        assert audit(path,pairs,w,k)==best
        data.update(verified=best,**stats)
    return data


if __name__=='__main__':
    which=sys.argv[1]
    start=perf_counter()
    pairs,w=groups(which)
    E=edges(pairs)
    rec=[]
    for k in (13,14):
        d=solve(which,pairs,w,E,k,start+600)
        rec.append(d)
        t.save(OUT/('prices_'+which+'.json'),dict(records=rec,seconds=perf_counter()-start))
        if 'verified' not in d or perf_counter()>start+595:
            break
