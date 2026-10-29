"""Frozen statistic implementation. No I/O or raw Eye import."""
from common import OPEN, dist
import numpy as np

BINS=((1,4),(5,8),(9,16),(17,32),(33,64))
def position_classes(S):
    R=[set() for _ in S]; E=[set() for _ in S]; opening=[set() for _ in S]
    hits=np.zeros(64,dtype=int); opp=np.zeros(64,dtype=int); pairs=[]
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            limit=min(len(S[i]),len(S[j])); s=next((t for t in range(limit) if S[i][t]!=S[j][t]),limit)
            opening[i].update(range(s));opening[j].update(range(s))
            if not 0<s<limit:continue
            ks=[]
            for k in range(1,65):
                t=s+k
                if t>=limit:continue
                opp[k-1]+=1;E[i].add(t);E[j].add(t)
                if S[i][t]==S[j][t]:
                    R[i].add(t);R[j].add(t);hits[k-1]+=1;ks.append(k)
            pairs.append(dict(i=i,j=j,s=s,hits=ks,first=min(ks) if ks else None))
    N=[E[i]-R[i]-opening[i] for i in range(len(S))]
    return dict(R=[sorted(x) for x in R],N=[sorted(x) for x in N],opening=[sorted(x) for x in opening],pairs=pairs,lag_counts=hits.tolist(),opportunities=opp.tolist())

def counts(S,drop=None):
    out=[]
    for i,s in enumerate(S):
        d=set(drop[i]) if drop is not None else set()
        out.append(np.bincount([a for t,a in enumerate(s) if t>=OPEN[i] and t not in d],minlength=83))
    return np.asarray(out,dtype=np.int64)

def bc(c):
    """Algebraically unchanged step93 b/C6, recomputing retained n_i and N."""
    c=np.asarray(c,dtype=np.int64); ns=c.sum(axis=-1); total=ns.sum(axis=-1); pooled=c.sum(axis=-2)
    b=83*np.square(pooled).sum(axis=-1)/total-total
    # twice the cross inner products, with the uniform83 expectation removed
    cross=np.square(pooled).sum(axis=-1)-np.square(c).sum(axis=(-2,-1))
    expect=(np.square(total)-np.square(ns).sum(axis=-1))/83
    C6=83*(cross-expect)/total
    return b,C6

def hazard(p):
    a=np.asarray(p['lag_counts']);o=np.asarray(p['opportunities']); rates=np.divide(a,o,out=np.full(64,np.nan),where=o>0)
    x=np.arange(5,65,dtype=float);y=rates[4:];good=np.isfinite(y)
    slope=float(np.dot(x[good]-x[good].mean(),y[good]-y[good].mean())/np.square(x[good]-x[good].mean()).sum()) if good.sum()>1 else None
    s2=int(a[:32].sum()); sustained=sum(17<=k<=64 for pair in p['pairs'] if pair['first'] is not None and pair['first']<=8 for k in pair['hits'])
    bounded=sum(17<=k<=32 for pair in p['pairs'] if pair['first'] is not None and pair['first']<=8 for k in pair['hits'])
    return dict(lag_counts=a.tolist(),opportunities=o.tolist(),rates=[float(v) if np.isfinite(v) else None for v in rates],bins=[int(a[lo-1:hi].sum()) for lo,hi in BINS],bin_opportunities=[int(o[lo-1:hi].sum()) for lo,hi in BINS],S2=s2,slope=slope,sustained_count=sustained,sustained_share=sustained/s2 if s2 else None,sustained_primary_count=bounded,sustained_primary_share=bounded/s2 if s2 else None,pairs=len(p['pairs']),early_pairs=sum(p['first'] is not None and p['first']<=8 for p in p['pairs']))

def measure(S,seed,classes=None):
    p=position_classes(S) if classes is None else classes; base=counts(S); b,C6=map(float,bc(base)); bR,cR=map(float,bc(counts(S,p['R'])))
    sizes=[len(x) for x in p['R']]; available=[len(x) for x in p['N']]
    q=dict(b=b,C6=C6,b_R=bR,C6_R=cR,R_sizes=sizes,N_sizes=available,R_retained=[sum(t>=OPEN[i] for t in r) for i,r in enumerate(p['R'])],R_in_shared_opening=[sum(t in p['opening'][i] for t in r) for i,r in enumerate(p['R'])],hazard=hazard(p),rho=None,rho_b=None)
    if any(n<r for n,r in zip(available,sizes)):
        q['status']='UNAVAILABLE: insufficient N for exact matched mask';return q,None
    rng=np.random.default_rng(seed);cs=np.broadcast_to(base,(200,9,83)).copy()
    for i in range(9):
        eligible=np.asarray(p['N'][i],dtype=int)
        for j in range(200):
            take=rng.choice(eligible,size=sizes[i],replace=False)
            take=take[take>=OPEN[i]]
            cs[j,i]-=np.bincount(np.asarray(S[i])[take],minlength=83)
    bs,cc=bc(cs); meanb=float(bs.mean());meanc=float(cc.mean())
    rc=(cc-cR)/C6 if C6!=0 else None;rb=(bs-bR)/b if b!=0 else None
    q.update(status='OK',C6_ctrl=meanc,b_ctrl=meanb,rho=(meanc-cR)/C6 if C6!=0 else None,rho_b=(meanb-bR)/b if b!=0 else None,control=dict(C6=dist(cc.tolist()),b=dist(bs.tolist()),rho=dist(rc.tolist()) if rc is not None else None,rho_b=dist(rb.tolist()) if rb is not None else None,C6_sd=float(cc.std(ddof=1)),b_sd=float(bs.std(ddof=1)),C6_mean_se=float(cc.std(ddof=1)/np.sqrt(200)),b_mean_se=float(bs.std(ddof=1)/np.sqrt(200))))
    return q,dict(C6=cc.tolist(),b=bs.tolist())
