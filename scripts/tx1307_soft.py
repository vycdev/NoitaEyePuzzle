"""Chronological whole-class warm proposals for synthetic card puzzles.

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

def prepare(p, stem, seconds, seed, api):
    """At most120s: prefix initialization, then full tied emission/EM sweeps."""
    start=time.monotonic(); n=p['n']; tables=[api['npz'][f'lp{i}'] for i in range(1,5)]
    # Reserve time for the last whole update and exported tables. The inner
    # projected step checks at body boundaries, so its nominal deadline alone
    # can overrun by a fraction of a second.
    work_seconds=seconds-min(4.,seconds*.5)
    prefix=dict(p,crib=[],ciphertext=[])
    for rr,ct in zip(p['crib'],p['ciphertext']):
        size=next((j for j,x in enumerate(rr) if x is None),len(rr))
        prefix['crib'].append(rr[:size]); prefix['ciphertext'].append(ct[:size])
    candidates=[]; history=[]
    if all(prefix['crib']):
        T,Q,meta=api['joint_relax'](prefix,seconds=min(60.,work_seconds*.5),seed=seed,max_iterations=480)
        P=T[:,:,((np.arange(n)-1)%n)]
        candidates.append(('prefix',T.copy(),Q.copy()))
    else:
        P,_,_=api['initialise'](p,seed); Q,meta,_=api['bootstrap'](p)
    _,unknown,mask=api['initialise'](p,seed)
    _,_,qmask=api['bootstrap'](p)
    feedback=None; best=None; last_text=None
    def check():
        if time.monotonic()-start>=work_seconds: raise TimeoutError
    for it in range(480):
        try:
            check(); text,feedback,cm=chronological(p,P,Q,tables,api,feedback)
            last_text=text
            full=dict(p,crib=text)
            cnt,ncnt,loss,obs=api['joint_step'](full,P,Q,unknown,check)
        except TimeoutError: break
        if best is None or loss<best[0]: best=(loss,P.copy(),Q.copy(),text)
        temp=max(.7,1.25-.55*it/50)
        for j in unknown:
            prior=np.full((n,n),.02/max(1,n-1)); prior[np.arange(n),(np.arange(n)+1)%n]=.4
            target=api['sinkhorn']((cnt[j]+prior)**(1/temp),mask[j],20)
            P[j]=api['sinkhorn'](.45*P[j]+.55*target,mask[j],12)
        target=api['sinkhorn']((ncnt+1e-4)**(1/temp),qmask,30)
        Q=api['sinkhorn'](.5*Q+.5*target,qmask,30)
        history.append(dict(iteration=it,loss=loss,seconds=time.monotonic()-start,**cm))
    if best is None:
        text,feedback,cm=chronological(p,P,Q,tables,api,feedback)
        best=(None,P,Q,text); last_text=text
    candidates.append(('chronological',best[1][:,:,((np.arange(n)+1)%n)],best[2]))
    paths=[]
    for label,T,Q in candidates:
        path=str(stem)+'.'+label+'.soft.txt'
        z=[n,p['a'],*p['readers'],*Q.ravel(),*T.ravel()]
        api['Path'](path).write_text(' '.join(map(str,z))+'\n'); paths.append((label,path))
    api['write'](str(stem)+'.smoother.json',dict(seconds=time.monotonic()-start,
        history=history,plaintext=best[3],last_plaintext=last_text,tie_violations=0,
        prefix_observations=sum(map(len,prefix['crib'])),full_observations=sum(map(len,p['crib'])),
        scope='Shared projected decks and actions, class decisions in body/time order; legal keys exported only by pinned exact rounding. Projections require independent replay.'))
    return paths
