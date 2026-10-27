"""Robust modular read/card coordinates, using known text and ciphertext only.

Alternating weighted modes and greedy distinct coordinates are a fit, not an
exact constraint propagator. The returned complete key is only an initializer.
"""
import math
import random
import sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'results/anomaly_scan_20261025/generated/python'))
import numpy as np

def observations(pt,ct):
    seen=set();rows=[];first=[]
    for p,c in zip(pt,ct):
        cards=set()
        for t,(b,x) in enumerate(zip(p,c)):
            if (b,x,t) not in seen:rows.append((b,x,t,math.exp(-t/65)));seen.add((b,x,t))
            if x not in cards:first.append((b,x,t,math.exp(-t/45)));cards.add(x)
    return rows,first

def greedy_cards(votes,available,L,forced=None):
    # One card per coordinate, one coordinate per card, largest weight first.
    ys=np.full(83,-1,dtype=np.int32);occupied=set()
    if forced:
        for c,z in forced.items():
            if c in available:ys[c]=z;occupied.add(z)
    for flat in np.argsort(votes.ravel())[::-1]:
        c=int(flat//L);z=int(flat%L)
        if votes[c,z]<=0:break
        if c in available and ys[c]<0 and z not in occupied:ys[c]=z;occupied.add(z)
    return ys

def fit_one(L,anchor,eligible,available,obs,first,a,iterations=7,pairhist=None,initial=None):
    b,c,t,w=obs;phase=(-t)%L;x=np.full(a,-1,dtype=np.int32);x[anchor]=0
    if pairhist is not None:
        for bb in eligible:
            if bb==anchor:continue
            h=pairhist[anchor,bb];z=int(np.argmax(h))
            if h[z]>=.8 and h[z]>=2*h.mean():x[bb]=z
    if initial is not None:x=initial.copy()
    for it in range(iterations):
        mask=x[b]>=0;votes=np.bincount(c[mask]*L+(x[b[mask]]-t[mask])%L,weights=w[mask],minlength=83*L).reshape(83,L)
        y=greedy_cards(votes,available,L)
        mask=y[c]>=0;votesx=np.bincount(b[mask]*L+(y[c[mask]]+t[mask])%L,weights=w[mask],minlength=a*L).reshape(a,L)
        totals=votesx.sum(axis=1);best=votesx.max(axis=1);order=sorted(eligible,key=lambda z:(-best[z],z));new=np.full(a,-1,dtype=np.int32);taken=set()
        for bb in order:
            if best[bb]<1.1 or best[bb]<.48*totals[bb]:continue
            choices=np.argsort(votesx[bb])[::-1]
            for zz in choices:
                zz=int(zz)
                if votesx[bb,zz]<.85*best[bb]:break
                if any(z in taken for z in [zz,(zz-1)%L,(zz+1)%L]):continue
                new[bb]=zz;taken.add(zz);break
        if new[anchor]<0:return None
        new=(new-new[anchor])%L*np.where(new>=0,1,0)+np.where(new>=0,0,-1)
        if np.array_equal(new,x):x=new;break
        x=new
    # Re-estimate initial card coordinates from the first read in each reset
    # body, weighted towards early reads. Remaining observations add .25 weight.
    fb,fc,ft,fw=first;mask=x[fb]>=0
    v=np.bincount(fc[mask]*L+(x[fb[mask]]-ft[mask])%L,weights=fw[mask],minlength=83*L).reshape(83,L).astype(np.float64,copy=False)
    mask=x[b]>=0;v+=.25*np.bincount(c[mask]*L+(x[b[mask]]-t[mask])%L,weights=w[mask],minlength=83*L).reshape(83,L)
    forced={int(cc):int(x[bb]) for bb,cc,tt,ww in zip(fb,fc,ft,fw) if tt==0 and x[bb]>=0}
    y=greedy_cards(v,available,L,forced)
    mask=(x[b]>=0)&(y[c]>=0);matches=mask&(((y[c]+t)%L)==x[b]);support=float(w[matches].sum());baseline=float(w[mask].sum())/L
    assigned=[bb for bb in eligible if x[bb]>=0];cards=[cc for cc in available if y[cc]>=0]
    score=support-baseline-.60*len(cards)-1.5*len(assigned)
    if not assigned or score<=0:return None
    return dict(L=L,x=x,y=y,votes=v,score=score,rank=score/(L**.35),support=support,baseline=baseline,readers=assigned,cards=cards)

def arrays(rows):
    return tuple(np.array([x[j] for x in rows],dtype=np.float64 if j==3 else np.int32) for j in range(4))

def estimate(pt,ct,a,seed=1,max_seconds=20):
    import time
    begin=time.perf_counter();rows,first=observations(pt,ct);obs=arrays(rows);ff=arrays(first);eligible=set(range(a));available=set(range(83));cycles=[];diagnostics=[];q=[-1]*83;r=[-1]*a
    frequency=np.bincount(obs[0],weights=obs[3],minlength=a)
    cardevents=defaultdict(list)
    for b,c,t,w in rows:cardevents[c].append((b,t,w))
    pp=[]
    for es in cardevents.values():
        for b,t,w in es:
            for bb,u,ww in es:
                if b!=bb or t!=u:pp.append((b,bb,u-t,w*ww))
    aa=np.array([x[0] for x in pp]);bb=np.array([x[1] for x in pp]);dt=np.array([x[2] for x in pp]);pw=np.array([x[3] for x in pp])
    while eligible and len(available)>=2 and time.perf_counter()-begin<max_seconds:
        best=None;anchors=sorted(eligible,key=lambda b:(-frequency[b],b))[:8]
        for L in range(2,len(available)+1):
            # Keep enough independent read sites for the remaining letters.
            if sum(z['L']//2 for z in cycles)+L//2+(len(available)-L)//2<a:continue
            ph=np.bincount((aa*a+bb)*L+dt%L,weights=pw,minlength=a*a*L).reshape(a,a,L)
            for anchor in anchors:
                candidate=fit_one(L,anchor,eligible,available,obs,ff,a,pairhist=ph)
                if candidate and (best is None or candidate['rank']>best['rank']):best=candidate
            # Complex phase synchronization supplies global least-violations
            # starting points, then the same integer-coordinate mode fit runs.
            M=ph@np.exp(2j*np.pi*np.arange(L)/L);np.fill_diagonal(M,0)
            for k in range(a):
                if k not in eligible:M[k,:]=0;M[:,k]=0
            den=np.maximum(1,np.abs(M).sum(axis=1))**.5;M=M/den[:,None]/den[None,:]
            eig,vec=np.linalg.eigh(M)
            for j in range(max(0,a-4),a):
                v=vec[:,j];anchor=max(eligible,key=lambda b:abs(v[b]));initial=np.full(a,-1,dtype=np.int32)
                if abs(v[anchor])<1e-10:continue
                for k in eligible:
                    if abs(v[k])>=.15*abs(v[anchor]):initial[k]=int(np.round(-np.angle(v[k]/v[anchor])*L/(2*np.pi)))%L
                candidate=fit_one(L,anchor,eligible,available,obs,ff,a,initial=initial)
                if candidate and (best is None or candidate['rank']>best['rank']):best=candidate
            if time.perf_counter()-begin>=max_seconds:break
        if best is None:break
        L=best['L'];slot=[None]*L
        for cc in best['cards']:slot[int(best['y'][cc])]=cc
        remaining=sorted(available-set(best['cards']))
        for z in range(L):
            if slot[z] is None:slot[z]=remaining.pop(0)
        for z,cc in enumerate(slot):q[cc]=slot[(z+1)%L]
        for bb in best['readers']:r[bb]=slot[int(best['x'][bb])]
        available-=set(slot);eligible-=set(best['readers']);cycles.append(dict(L=L,slots=slot,readers=best['readers']))
        diagnostics.append(dict(length=L,readers=best['readers'],coordinate=[int(best['x'][b]) for b in best['readers']],score=best['score'],support=best['support'],baseline=best['baseline'],initial_card_coordinates=len(best['cards'])))
    if available:
        slot=sorted(available)
        for z,cc in enumerate(slot):q[cc]=slot[(z+1)%len(slot)]
        cycles.append(dict(L=len(slot),slots=slot,readers=[]))
    # Complete the read bank within an independent set on the fitted cycles.
    used={x for x in r if x>=0};safe=[]
    for cy in cycles:
        slot=cy['slots'];L=len(slot)
        if L<2:continue
        if not any(x in used for x in slot):safe.extend(slot[0:2*(L//2):2]);continue
        at=next(i for i,x in enumerate(slot) if x in used);prev=True
        for k in range(1,L):
            z=(at+k)%L;cc=slot[z]
            if cc in used:prev=True;continue
            if not prev and slot[(z+1)%L] not in used:safe.append(cc);prev=True
            else:prev=False
    assert len(used)+len(safe)>=a,(len(used),len(safe),a)
    # Vote read sites by advancing each observed label along the proposed Q.
    rv=[[0.]*83 for _ in range(a)]
    for b,c,t,w in rows:
        z=c
        for _ in range(t):z=q[z]
        rv[b][z]+=w
    for b in sorted(eligible,key=lambda b:(-frequency[b],b)):
        z=max(safe,key=lambda z:(rv[b][z],-z));r[b]=z;safe.remove(z)
    assert sorted(q)==list(range(83)) and len(set(r))==a and not ({q[z] for z in r}&set(r))
    return dict(Q=q,read=r,diagnostics=diagnostics,remaining_letters=len(eligible),weighted_observations=len(rows),first_reads=len(first),elapsed_seconds=time.perf_counter()-begin)
