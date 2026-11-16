"""Fixed-work chronological warm proposals for synthetic card puzzles.

The inherited projected-deck smoother remains a heuristic. Tables are shared
globally, not chosen separately for copies; all exported candidates undergo the
unchanged exhaustive legal rounding and the unchanged tied key evaluation.
"""
import math, time
import numpy as np

def chronological(p, P, Q, tables, api, feedback=None):
    n=p['n']; rs=np.asarray(p['readers']); groups=p['ties']
    ids={tuple(c):i for i,g in enumerate(groups) for c in g}
    values=[None]*len(groups); scores=np.zeros((len(groups),27)); counts=np.zeros(len(groups))
    for i,g in enumerate(groups):
        supplied={p['crib'][b][t] for b,t in g if p['crib'][b][t] is not None}
        assert len(supplied)<=1
        if supplied: values[i]=next(iter(supplied))
    result=[]; first_decisions=0; forced_later=0; visited=set()
    for b,ct in enumerate(p['ciphertext']):
        F=Q.copy(); row=[]
        for t,y in enumerate(ct):
            i=ids[b,t]; order=min(4,t+1)
            emission=np.log(np.maximum(F[y,rs],1e-250))
            lm=tables[order-1][tuple(row[-(order-1):])] if order>1 else tables[0]
            local=emission+lm
            if api.get('network') is not None:
                local=local+api['network'][b][t]
            scores[i]+=local; counts[i]+=1
            if values[i] is None:
                # Backward information comes only from the preceding sweep;
                # the current sweep still commits at the first chronological
                # member and forces every subsequent member of this class.
                v=local if feedback is None else .5*local+.5*feedback[i]
                values[i]=int(np.argmax(v)); first_decisions+=1
            elif i in visited: forced_later+=1
            visited.add(i); x=values[i]; row.append(x)
            F=api['evidence'](F,y,int(rs[x])) @ P[x].T
        result.append(row)
    assert api['violations'](result,groups)==0
    assert all(x is None or x==v for rr,tt in zip(p['crib'],result) for x,v in zip(rr,tt))
    return result,scores,dict(first_decisions=first_decisions,forced_later=forced_later,
        tie_violations=0,all_observations=sum(map(len,result)))

def prefix_relax(p, steps, seed, api):
    n=p['n']; boot,bmeta,qmask=api['bootstrap'](p); best=None; history=[]
    for restart in range(3):
        P,unknown,mask=api['initialise'](p,seed+restart); Q=boot.copy()
        if restart: Q=api['sinkhorn'](Q**(.7 if restart==1 else 1.4),qmask,40)
        for it in range(160):
            if len(history)>=steps: break
            cnt,ncnt,loss,obs=api['joint_step'](p,P,Q,unknown,lambda:None)
            if best is None or loss<best[0]: best=(loss,P.copy(),Q.copy())
            update(P,Q,cnt,ncnt,unknown,mask,qmask,it,api)
            history.append(dict(restart=restart,iteration=it,loss=loss))
        if len(history)>=steps: break
    assert len(history)==steps
    return best[1],best[2],history

def update(P,Q,cnt,ncnt,unknown,mask,qmask,it,api):
    n=Q.shape[0];temp=max(.7,1.25-.55*it/50)
    for j in unknown:
        prior=np.full((n,n),.02/max(1,n-1));prior[np.arange(n),(np.arange(n)+1)%n]=.4
        target=api['sinkhorn']((cnt[j]+prior)**(1/temp),mask[j],20)
        P[j]=api['sinkhorn'](.45*P[j]+.55*target,mask[j],12)
    target=api['sinkhorn']((ncnt+1e-4)**(1/temp),qmask,30)
    Q[:]=api['sinkhorn'](.5*Q+.5*target,qmask,30)

def prepare(p,stem,prefix_steps,chrono_steps,seed,api,prefix_only=False):
    start=time.monotonic();n=p['n'];tables=[api['npz'][f'lp{i}'] for i in range(1,5)]
    prefix=dict(p,crib=[],ciphertext=[])
    for rr,ct in zip(p['crib'],p['ciphertext']):
        size=next((j for j,x in enumerate(rr) if x is None),len(rr))
        prefix['crib'].append(rr[:size]);prefix['ciphertext'].append(ct[:size])
    candidates=[];ph=[];ch=[];timings={}
    if all(prefix['crib']):
        P,Q,ph=prefix_relax(prefix,prefix_steps,seed,api)
        candidates.append(('prefix',P[:,:,((np.arange(n)+1)%n)].copy(),Q.copy()))
    else:
        P,_,_=api['initialise'](p,seed);Q,_,_=api['bootstrap'](p)
    timings['prefix_seconds']=time.monotonic()-start
    if not prefix_only:
        _,unknown,mask=api['initialise'](p,seed);_,_,qmask=api['bootstrap'](p)
        feedback=None;best=None
        for it in range(chrono_steps):
            text,feedback,cm=chronological(p,P,Q,tables,api,feedback)
            cnt,ncnt,loss,obs=api['joint_step'](dict(p,crib=text),P,Q,unknown,lambda:None)
            if best is None or loss<best[0]:best=(loss,P.copy(),Q.copy(),text)
            update(P,Q,cnt,ncnt,unknown,mask,qmask,it,api)
            ch.append(dict(iteration=it,loss=loss,**cm))
        candidates.append(('chronological',best[1][:,:,((np.arange(n)+1)%n)],best[2]))
        raw=best[3]
    else: raw=None
    paths=[]
    for label,T,Q in candidates:
        path=str(stem)+'.'+label+'.soft.txt'
        api['Path'](path).write_text(' '.join(map(str,[n,p['a'],*p['readers'],*Q.ravel(),*T.ravel()]))+'\n')
        paths.append((label,path))
    timings.update(seconds=time.monotonic()-start,chrono_seconds=time.monotonic()-start-timings['prefix_seconds'])
    api['write'](str(stem)+'.smoother.json',dict(plaintext=raw,prefix_history=ph,history=ch,
        prefix_steps=len(ph),chrono_steps=len(ch),tie_violations=0,**timings))
    return paths
