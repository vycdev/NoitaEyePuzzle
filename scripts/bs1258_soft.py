"""Shared-base soft tables for the synthetic B T_a card puzzle.

Pull convention: P_a[new,old] = (S_a H)[new,old]. H[x,B[x]]=1.
S_a is a convex mixture of identity and single transpositions. Projected
forward/backward deck tables are the1254 heuristic, not exact posteriors.
An unconstrained row-table warm start is permitted only with B supplied;
the recorded factorized iterations always use legal-move mixtures.
"""
from bs1258_model import *
from bs1258_inherited_soft import sinkhorn, evidence
import numpy as np
from scipy.optimize import linear_sum_assignment


def choices(n):
    return [()] + list(itertools.combinations(range(n),2))


def swaprow(n,ss):
    r=list(range(n))
    if ss:r[ss[0]],r[ss[1]]=ss[1],ss[0]
    return r


def mixture(w,n):
    # O(n^2) construction, including the exact identity contribution.
    out=np.zeros((n,n));ii,jj=np.triu_indices(n,1)
    out[ii,jj]=w[1:];out[jj,ii]=w[1:]
    out[np.arange(n),np.arange(n)]=1-out.sum(axis=1)
    return out


def project_swaps(rows,temp=1.):
    n=len(rows);z=np.log(np.maximum(rows,1e-100));ii,jj=np.triu_indices(n,1)
    d=z[ii,jj]+z[jj,ii]-z[ii,ii]-z[jj,jj]
    scores=np.r_[0.,d]/temp;scores-=scores.max()
    w=np.exp(np.maximum(scores,-700));return w/w.sum()


def counts(p,P,check=lambda:None):
    n=p['n'];rs=readers(n,p['a']);q=p['q'];cnt=np.zeros_like(P)
    loss=0.;obs=0
    hard={a:np.argmax(z,axis=1) for a,z in enumerate(P)
          if np.all(z.max(axis=1)>1-1e-12)}
    for pt,ct in zip(p['crib'],p['ciphertext']):
        check();F=np.empty((len(pt),n,n));F[0]=evidence(np.eye(n)[q],ct[0],rs[pt[0]])
        for t in range(1,len(pt)):
            a=pt[t-1];pre=F[t-1][:,hard[a]] if a in hard else F[t-1]@P[a].T
            loss-=math.log(max(float(pre[ct[t],rs[pt[t]]]),1e-250));obs+=1
            F[t]=evidence(pre,ct[t],rs[pt[t]])
        back=np.ones((n,n))
        for t in range(len(pt)-1,0,-1):
            a=pt[t-1];E=back.copy();E[ct[t],:]*=1e-4;E[:,rs[pt[t]]]*=1e-4
            E[ct[t],rs[pt[t]]]=back[ct[t],rs[pt[t]]]
            E/=np.maximum(E.max(axis=1,keepdims=True),1e-250)
            pre=F[t-1][:,hard[a]] if a in hard else F[t-1]@P[a].T
            norm=np.maximum((pre*E).sum(axis=1),1e-250)
            cnt[a]+=P[a]*((E/norm[:,None]).T@F[t-1])
            back=E[:,np.argsort(hard[a])] if a in hard else E@P[a]
            back/=np.maximum(back.max(axis=1,keepdims=True),1e-250)
        check()
    return cnt,loss/max(1,obs)


def fit(p,B,fixed,seconds,seed=1258,max_iterations=120,warm_iterations=24):
    start=time.monotonic();n=p['n'];a=p['a'];rng=np.random.default_rng(seed)
    fixed=fixed or [None]*a;unknown=[j for j in range(a) if fixed[j] is None]
    H=np.eye(n)[B] if B is not None else sinkhorn(np.exp(rng.normal(0,.15,(n,n))),iterations=40)
    w=np.zeros((a,1+n*(n-1)//2));w[:,1:]=1/(w.shape[1]-1)
    S=np.array([mixture(v,n) for v in w]);history=[];best=None
    for j,row in enumerate(fixed):
        if row is not None:S[j]=np.eye(n)[row]
    P=S@H
    def check():
        if time.monotonic()-start>=seconds:raise TimeoutError
    for it in range(max_iterations):
        try:check();cnt,loss=counts(p,P,check)
        except TimeoutError:break
        phase='warm' if B is not None and it<warm_iterations and unknown else 'factorized'
        if best is None or (phase=='factorized' and (best[4]=='warm' or loss<best[0])):
            best=(loss,H.copy(),w.copy(),P.copy(),phase)
        temp=max(.7,1.35-.65*it/35)
        if phase=='warm':
            for j in unknown:
                prior=np.full((n,n),.02/max(1,n-1));prior[np.arange(n),np.arange(n)]=.4
                target=sinkhorn(np.power(cnt[j][:,B]+prior,1/temp),iterations=20)
                # B inverse changes actual old columns into residual destinations.
                residual=P[j][:,B]
                residual=sinkhorn(.45*residual+.55*target,iterations=12)
                w[j]=project_swaps(residual,temp)
                P[j]=residual[:,np.argsort(B)]
            if it+1==warm_iterations:
                for j in unknown:S[j]=mixture(w[j],n)
                P=S@H
        else:
            # Conditional intermediate-site expected counts for P=S H.
            ratio=cnt/np.maximum(P,1e-100)
            if B is None:
                hc=H*sum((S[j].T@ratio[j] for j in range(a)),np.zeros_like(H))
                target=sinkhorn(np.power(hc+.02/n,1/temp),iterations=30)
                H=sinkhorn(.45*H+.55*target,iterations=20)
            for j in unknown:
                sc=S[j]*(ratio[j]@H.T)
                prior=np.full((n,n),.02/max(1,n-1));prior[np.arange(n),np.arange(n)]=.4
                target=sinkhorn(np.power(sc+prior,1/temp),iterations=20)
                proposed=project_swaps(target,temp)
                w[j]=.45*w[j]+.55*proposed;w[j]/=w[j].sum();S[j]=mixture(w[j],n)
            P=S@H
        history.append(dict(iteration=it,phase=phase,loss=loss,seconds=time.monotonic()-start))
    if best is None:best=(float('inf'),H,w,P,'initial')
    loss,H,w,P,phase=best
    # For a run capped in warmup, still produce a legal-mixture soft result.
    Sm=np.array([np.eye(n)[fixed[j]] if fixed[j] is not None else mixture(w[j],n) for j in range(a)])
    return H,w,Sm,dict(seconds=time.monotonic()-start,history=history,iterations=len(history),
        best_surrogate_loss=loss,selected_phase=phase,unknown=unknown,
        B_supplied=B is not None,normalization_error=float(max(abs(H.sum(0)-1).max(),abs(H.sum(1)-1).max())),
        interpretation='Projected smoothing/EM surrogate; not a calibrated posterior.')


def assignments(H,number=2):
    cost=-np.log(np.maximum(H,1e-250));ii,jj=linear_sum_assignment(cost)
    best=jj.tolist();out=[(float(-cost[ii,jj].sum()),best)]
    if number==1:return out
    # Every other assignment excludes at least one edge of the optimum.
    second=None
    for r,c in enumerate(best):
        z=cost.copy();z[r,c]=1e100;x,y=linear_sum_assignment(z)
        value=float(-cost[x,y].sum())
        if second is None or value>second[0]:second=(value,y.tolist())
    return out+[second]


def ranked_swaps(w,fixed,n,top=3):
    cs=choices(n);out=[]
    for a,row in enumerate(fixed):
        if row is not None:out.append([(0.,tuple(i for i,v in enumerate(row) if i!=v))]);continue
        idx=np.argsort(-w[a],kind='stable')[:top]
        out.append([(math.log(max(float(w[a,i]),1e-250)),cs[i]) for i in idx])
    return out


def convert(p,H,w,fixed,B=None,beam=512,seconds=300):
    """Score-ordered top3 Cartesian beam, top2 B assignments, then CDCL."""
    import heapq
    from bs1258_replay import replay
    from bs1258_cdcl import SwapCEGAR
    start=time.monotonic();deadline=start+seconds;n=p['n'];a=p['a']
    fixed=fixed or [None]*a;sw=ranked_swaps(w,fixed,n)
    bs=[(0.,B)] if B is not None else assignments(H,2)
    heap=[];seen=set();trials=0
    for b,(score,base) in enumerate(bs):
        state=(0,)*a;heapq.heappush(heap,(-score-sum(s[0][0] for s in sw),b,state));seen.add((b,state))
    while heap and trials<beam and time.monotonic()<deadline:
        neg,b,state=heapq.heappop(heap);base=bs[b][1]
        T=[swaprow(n,sw[j][state[j]][1]) for j in range(a)];key=dict(B=base,T=T,q=p['q'])
        trials+=1
        if encode(p['crib'],key,n,a)==p['ciphertext']:
            replay(p,key);return dict(status='SAT',key=key,trials=trials,seconds=time.monotonic()-start,via='beam')
        for j in range(a):
            if state[j]+1>=len(sw[j]):continue
            z=list(state);z[j]+=1;z=tuple(z)
            if (b,z) in seen:continue
            seen.add((b,z));score=bs[b][0]+sum(sw[h][z[h]][0] for h in range(a))
            heapq.heappush(heap,(-score,b,z))
    preferred=[(j,sw[j][0][1]) for j in range(a) if fixed[j] is None]
    preferred.sort(key=lambda z:-(sw[z[0]][0][0]-(sw[z[0]][1][0] if len(sw[z[0]])>1 else -1e9)))
    engine=SwapCEGAR(p,bs[0][1],fixed)
    try:r=engine.run(max(.001,deadline-time.monotonic()),preferred=preferred)
    finally:engine.close()
    r.update(trials=trials,seconds=time.monotonic()-start,via='CDCL_with_retractable_swaps')
    if r.get('key'):replay(p,r['key'])
    return r
