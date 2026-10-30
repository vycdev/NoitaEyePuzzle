"""Exact finite-horizon moments and conditional forecasts, not an Eye decoder."""
from pathlib import Path
import json
import numpy as np
LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
PAIRS=[(i,j,d) for (i,j),d in zip([(i,j) for i in range(9) for j in range(i+1,9)],PREFIX)]
SPLITS=sorted(set(PREFIX));N=83
def group_ids(t):
    parent=list(range(9))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    for i,j,d in PAIRS:
        if t<d:parent[root(j)]=root(i)
    rs=[root(i) for i in range(9)];labels={v:k for k,v in enumerate(sorted(set(rs)))}
    return [labels[x] for x in rs]
assert len(PREFIX)==36
assert [next(t for t in range(25) if group_ids(t)[i]!=group_ids(t)[j]) for i,j,d in PAIRS]==PREFIX
def arrays(key):
    U=np.array(key['actions'],int);r=np.array(key['read'],int);inv=np.argsort(U,axis=1);M=np.zeros((N,N))
    for u in U:M[np.arange(N),u]+=1/len(U)
    return U,r,inv,M
def moment_step(H,U,M,different):
    same=H[U[:,:,None],U[:,None,:]].mean(axis=0)
    return (len(U)*(M@H@M.T)-same)/(len(U)-1) if different else same
def moment_reward(H,r,different):
    same=np.trace(H[np.ix_(r,r)])/len(r)
    return (H[np.ix_(r,r)].sum()-len(r)*same)/(len(r)*(len(r)-1)) if different else same
def moment_joint(key,events,T=32):
    U,r,inv,M=arrays(key);counts=np.zeros(T)
    for d in SPLITS:
        H=moment_step(np.eye(N),U,M,True)
        for ell in range(1,T+1):
            diff=d+ell in events
            counts[ell-1]+=PREFIX.count(d)*moment_reward(H,r,diff)
            H=moment_step(H,U,M,diff)
    assert np.all(counts>=-1e-10) and np.all(counts<=36+1e-10)
    return counts
def single_curves(key,q,T=8):
    U,r,inv,M=arrays(key);H=moment_step(np.eye(N),U,M,True)
    divergent=q*H;shared=(1-q)*H;out=[]
    for ell in range(1,T+1):
        out.append(moment_reward(divergent,r,True)+moment_reward(shared,r,False))
        b=moment_step(divergent,U,M,True)
        shared=moment_step(shared,U,M,False)+(1-q)*b;divergent=q*b
    return out
def make_source(A,ks,seed):
    r=np.random.default_rng(seed);events={t for d,k in ks.items() for t in range(d,d+k)}
    pt=[[] for _ in range(9)]
    for t in range(max(LENGTHS)):
        if t in events:
            letters=r.permutation(A);q=letters[np.array(group_ids(t))]
        else:q=np.full(9,r.integers(A),int)
        for i,L in enumerate(LENGTHS):
            if t<L:pt[i].append(int(q[i]))
    for i,j,d in PAIRS:
        assert pt[i][:d]==pt[j][:d] and pt[i][d]!=pt[j][d]
    return pt,events
def conditional_forecast(key,pt,T=64):
    U,r,inv,M=arrays(key);counts=np.zeros(T,int);risks=np.zeros(T,int);first=np.zeros(T,int)
    for i,j,d in PAIRS:
        delta=inv[pt[i][d],U[pt[j][d]]];alive=True
        for ell in range(1,T+1):
            t=d+ell
            if t>=min(len(pt[i]),len(pt[j])):break
            a=pt[i][t];b=pt[j][t];hit=delta[r[b]]==r[a]
            counts[ell-1]+=hit
            if alive:
                risks[ell-1]+=1
                if hit:first[ell-1]+=1;alive=False
            delta=inv[a,delta[U[b]]]
    return dict(occ=counts.tolist(),risk=risks.tolist(),first=first.tolist())
def encode_and_audit(key,pt):
    U,r,inv,M=arrays(key);deck=np.array(key['deck'],int);S=[];histories=[];roundtrip=0
    for seq in pt:
        D=deck.copy();loc=np.argsort(deck);out=[];states=[D.copy()]
        for a in seq:
            c=int(D[r[a]])
            assert c==int(np.flatnonzero(loc==r[a])[0]),'Independent inverse-location encoder'
            decoded=np.flatnonzero(D[r]==c);assert decoded.tolist()==[a]
            out.append(c);D=D[U[a]];loc=inv[a,loc]
            np.testing.assert_array_equal(np.argsort(loc),D);states.append(D.copy());roundtrip+=1
        assert all(a!=b for a,b in zip(out,out[1:]));S.append(out);histories.append(states)
    covariance=0
    for i,j,d in PAIRS:
        assert S[i][:d]==S[j][:d] and S[i][d]!=S[j][d]
        for t in range(min(len(pt[i]),len(pt[j]))):
            if pt[i][t]!=pt[j][t]:continue
            before=histories[j][t][np.argsort(histories[i][t])]
            after=histories[j][t+1][np.argsort(histories[i][t+1])]
            np.testing.assert_array_equal(before,after);covariance+=1
    return S,dict(roundtrip_characters=roundtrip,covariant_common_ticks=covariance,physical_inverse_location=True,no_doubles=True)
def measure(S,T=64):
    # Separately structured Boolean-survival counter with explicit censoring.
    h=[];avail=[]
    for i,j,d in PAIRS:
        hh=[];aa=[]
        for ell in range(1,T+1):
            t=d+ell;valid=t<min(len(S[i]),len(S[j]));aa.append(valid)
            hh.append(valid and S[i][t]==S[j][t])
        h.append(hh);avail.append(aa)
    hit=np.array(h,bool);available=np.array(avail,bool)
    prior=np.concatenate([np.zeros((len(h),1),int),np.cumsum(hit,axis=1)[:,:-1]],axis=1)
    risk=available&(prior==0);first=hit&(prior==0)
    return dict(occ=hit.sum(axis=0).tolist(),risk=risk.sum(axis=0).tolist(),first=first.sum(axis=0).tolist(),opportunities=available.sum(axis=0).tolist())
