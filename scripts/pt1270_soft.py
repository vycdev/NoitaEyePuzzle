"""Mean-field unknown-letter extension of the pinned1254 card surrogate.

One categorical vector per source-equivalence class, clamped by supplied
letters. Forward deck marginals use the expected pull table; emissions and
backward transition compatibility update the letter vectors. This remains a
heuristic projected smoother, not an exact posterior or key certificate.
"""
from pt1270_puzzle import *
import numpy as np
defs('scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise','row_choices'},globals())
_old={**globals()}
defs('scripts/rx1254_soft.py',{'em_step','relax'},_old)
old_em_step=_old['em_step']; old_relax=_old['relax']

class TieConflict(ValueError):pass
def letter_groups(p):
    es=[((b,t+i),(c,u+i)) for b,t,c,u,n in p.get('copies',[]) for i in range(n)]
    groups=model.union_source([],lengths=list(map(len,p['ciphertext'])),extra=es)
    roots={c:i for i,g in enumerate(groups) for c in g}; clamped={}
    for b,row in enumerate(p['crib']):
        for t,v in enumerate(row):
            if v is None:continue
            g=roots[b,t]
            if g in clamped and clamped[g]!=v: raise TieConflict('CONFLICTING_KNOWN_LETTER_TIES')
            clamped[g]=v
    return groups,roots,clamped

def letter_initial(p):
    groups,roots,clamped=letter_groups(p); a=p.get('a',27)
    Q=np.full((len(groups),a),1/a)
    for g,v in clamped.items():Q[g]=0;Q[g,v]=1
    cells=[[roots[b,t] for t in range(len(row))] for b,row in enumerate(p['ciphertext'])]
    return Q,cells,groups,clamped

def factors(w,c,rs,n):
    # Expected emission likelihood. At one-hot w this is byte-for-byte the
    # old epsilon evidence multiplication, including the observed intersection.
    probs=np.zeros(n);probs[rs]=w
    E=np.broadcast_to(1-(1-1e-4)*probs,(n,n)).copy()
    E[c,:]=1e-4+(1-1e-4)*probs
    return E

def mixed(P,w):
    nz=np.flatnonzero(w>1e-14)
    if len(nz)==1:return P[nz[0]]
    return np.einsum('j,juv->uv',w,P,optimize=False)

def em_step(p,P,unknown,mask,Q,cells,clamped,check=lambda:None):
    n=p.get('n',83);a=p.get('a',27);rs=model.banks(n,a);q=np.asarray(p['fixed_q'])
    fixed={int(k):np.asarray(v) for k,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,np.arange(n));fixed={k:(v+1)%n for k,v in fixed.items()}
    counts=np.zeros_like(P);logs=np.zeros_like(Q);loss=0.;total=0
    for b,ct in enumerate(p['ciphertext']):
        check();ll=len(ct);F=np.empty((ll,n,n));prior=np.empty_like(F)
        prior[0]=np.eye(n)[q]
        E=factors(Q[cells[b][0]],ct[0],rs,n)
        F[0]=sinkhorn(prior[0]*E,iterations=5)
        for t in range(1,ll):
            w=Q[cells[b][t-1]];nz=np.flatnonzero(w>1e-14)
            pre=F[t-1][:,fixed[int(nz[0])]] if len(nz)==1 and int(nz[0]) in fixed else F[t-1]@mixed(P,w).T
            prior[t]=pre;v=Q[cells[b][t]]
            prob=float(pre[ct[t],rs]@v);loss-=math.log(max(prob,1e-250));total+=1
            F[t]=sinkhorn(pre*factors(v,ct[t],rs,n),iterations=5)
        B=np.ones((n,n))
        for t in range(ll-1,-1,-1):
            g=cells[b][t]
            if g not in clamped:
                likelihood=np.maximum(prior[t][ct[t],rs]*B[ct[t],rs],1e-250)
                logs[g]+=np.log(likelihood)
            if not t:break
            E=B*factors(Q[g],ct[t],rs,n)
            E/=np.maximum(E.max(axis=1,keepdims=True),1e-250)
            prev=cells[b][t-1];w=Q[prev];nz=np.flatnonzero(w>1e-14)
            if len(nz)==1 and int(nz[0]) in fixed:
                B=E[:,np.argsort(fixed[int(nz[0])])]
            else:
                M=mixed(P,w);pre=F[t-1]@M.T;z=np.maximum((pre*E).sum(axis=1),1e-250)
                G=(E/z[:,None]).T@F[t-1]
                if prev not in clamped:
                    scores=np.einsum('juv,uv->j',P,G,optimize=False)
                    logs[prev]+=np.clip(scores-scores.max(),-30,0)
                for j in nz:
                    if int(j) in unknown:counts[j]+=float(w[j])*P[j]*G
                B=E@M
            B/=np.maximum(B.max(axis=1,keepdims=True),1e-250)
        check()
    return counts,loss/max(1,total),total,logs

def relax(p,seconds,seed=1270,max_iterations=240,progress=None):
    start=time.monotonic();n=p.get('n',83);a=p.get('a',27);best=None;history=[];checks=0
    def check():
        nonlocal checks
        checks+=1
        if time.monotonic()-start>=seconds:raise TimeoutError
    for restart in range(3):
        P,unknown,mask=initialise(p,seed+restart)
        Q,cells,groups,clamped=letter_initial(p)
        for it in range(max_iterations//3):
            try:check();cnt,loss,obs,logs=em_step(p,P,unknown,mask,Q,cells,clamped,check)
            except TimeoutError:break
            if best is None or loss<best[0]:best=(loss,P.copy(),Q.copy())
            temp=max(.7,1.35-.65*it/35)
            for j in unknown:
                prior=np.full((n,n),.02/max(1,n-1));prior[np.arange(n),(np.arange(n)+1)%n]=.4
                target=sinkhorn(np.power(cnt[j]+prior,1/temp),mask[j],20)
                P[j]=sinkhorn(.45*P[j]+.55*target,mask[j],12)
            free=[g for g in range(len(Q)) if g not in clamped]
            if free:
                z=logs[free]/temp;z-=z.max(axis=1,keepdims=True);z=np.exp(np.maximum(z,-575));z/=z.sum(axis=1,keepdims=True)
                Q[free]=.5*Q[free]+.5*z
            row=dict(restart=restart,iteration=it,loss=loss,observations=obs+len(p['crib']),seconds=time.monotonic()-start)
            history.append(row)
            if progress:progress(row)
            if time.monotonic()-start>=seconds:break
        if time.monotonic()-start>=seconds:break
    if best is None:best=(float('inf'),P,Q)
    loss,P,Q=best;letters=[Q[row] for row in cells]
    Tprob=P[:,:,((np.arange(n)+1)%n)]
    meta=dict(seconds=time.monotonic()-start,iterations=len(history),best_surrogate_loss=loss,history=history,unknown=sorted(unknown),checks=checks,letter_classes=len(Q),clamped_classes=len(clamped),free_classes=len(Q)-len(clamped),positions=sum(map(len,cells)),supplied_positions=sum(v is not None for row in p['crib'] for v in row),clamped_positions=sum(g in clamped for row in cells for g in row),row_error=float(np.max(abs(Tprob.sum(axis=2)-1))),column_error=float(np.max(abs(Tprob.sum(axis=1)-1))),scope='Projected independent-card and tied-letter mean-field surrogate, not an exact posterior.')
    return Tprob,letters,meta
