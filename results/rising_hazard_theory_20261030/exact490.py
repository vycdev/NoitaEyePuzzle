"""Separate inverse-relative-state exhaustive audit of physical C++ tables."""
from common490 import *
import csv, itertools, math
from fractions import Fraction
import numpy as np
def choices(n,cls):
    m=(n-1)//2; ps=list(itertools.permutations(range(m)));out=[]
    parity=lambda p:sum(p[i]>p[j] for i in range(m) for j in range(i+1,m))%2
    for a in ps:
        for b in ps:
            p=list(range(n))
            for i in range(m):p[2*i]=2*a[i];p[2*i+1]=2*b[i]+1
            if cls=='support4' and sum(i!=v for i,v in enumerate(p))>4:continue
            if cls=='TC8' and parity(a)!=parity(b):continue
            out.append(p)
    return np.array(sorted(out),dtype=np.uint8)
def relative_counts(U):
    k,_,n=U.shape;paths=np.array(list(itertools.product(range(2),repeat=8)),dtype=np.uint8)
    inv=np.argsort(U,axis=2).astype(np.uint8)
    delta=np.take_along_axis(inv[:,0],U[:,1],axis=1)
    state=np.repeat(delta[:,None,:],256,axis=1);live=np.ones((k,256),bool)
    occ=[];risk=[];first=[];rows=np.arange(k)[:,None];words=np.arange(256)[None,:]
    for ell in range(8):
        q=paths[:,ell];reader=2*q;hit=state[rows,words,reader[None,:]]==reader[None,:]
        occ.append(hit.sum(axis=1));risk.append(live.sum(axis=1));first.append((live&hit).sum(axis=1));live&=~hit
        pull=U[:,q,:];state=np.take_along_axis(state,pull,axis=2)
        state=np.take_along_axis(inv[:,q,:],state,axis=2)
    return delta,np.array(occ).T,np.array(risk).T,np.array(first).T
def fraction(x):return str(Fraction(int(x[0]),int(x[1]))) if x[1] else None
def main():
    clock('stage2_independent_check_start');summaries=[];witness=None;checked=0
    src=GEN/'exhaustive.csv';reader=csv.DictReader(src.open());pending=next(reader,None)
    for n in (7,8,9):
        for cls in ('support4','TC8'):
            ts=choices(n,cls);rows=[]
            while pending is not None and int(pending['N'])==n and pending['class']==cls:
                rows.append(pending);pending=next(reader,None)
            assert len(rows)==len(ts)**2
            min_occ=np.ones(8);max_occ=np.zeros(8);rising=0;undefined=0;min_early=None
            for start in range(0,len(rows),256):
                batch=rows[start:start+256];ii=np.array([int(r['i']) for r in batch]);jj=np.array([int(r['j']) for r in batch])
                U=(np.stack((ts[ii],ts[jj]),axis=1)+1)%n
                delta,o,r,f=relative_counts(U)
                expected=np.array([[int(row[k+str(t)]) for k in ('o','r','f') for t in range(1,9)] for row in batch])
                np.testing.assert_array_equal(np.concatenate((o,r,f),axis=1),expected)
                support=np.count_nonzero(delta!=np.arange(n),axis=1)
                np.testing.assert_array_equal(support,[int(row['support']) for row in batch])
                # T1 exact per-lag fixed-point moment, then the support floor.
                v=(delta==np.arange(n)).astype(float);cur=v.copy()
                for ell in range(8):
                    np.testing.assert_allclose((cur[:,0]+cur[:,2])/2,o[:,ell]/256,atol=0,rtol=0)
                    cur=np.take_along_axis(cur,U[:,0],axis=1)/2+np.take_along_axis(cur,U[:,1],axis=1)/2
                bound=(o[:,0]/256+3*np.maximum(0,1-support/2))/4
                assert np.all(o[:,:4].sum(axis=1)/1024>=bound)
                # Exact cross-product condition for T2; zero hazards stay undefined.
                e=f[:,:4].sum(axis=1);l=f[:,4:].sum(axis=1);er=r[:,:4].sum(axis=1);lr=r[:,4:].sum(axis=1)
                valid=(e>0)&(er>0)&(lr>0);rise=valid&(l*er>e*lr);rising+=int(rise.sum());undefined+=int((~valid).sum())
                for z in np.flatnonzero(rise):
                    if witness is None:
                        witness=dict(N=n,cls=cls,i=int(ii[z]),j=int(jj[z]),T0=ts[ii[z]].tolist(),T1=ts[jj[z]].tolist(),U=U[z].tolist(),read=[0,2],occupancy=[fraction((x,256)) for x in o[z]],first=f[z].tolist(),risk=r[z].tolist(),hazard_early=fraction((e[z],er[z])),hazard_late=fraction((l[z],lr[z])),H=fraction((l[z]*er[z],e[z]*lr[z])),ordering='N, class support4 before TC8, lexicographic T0, T1')
                mn=int(o[:,:4].sum(axis=1).min());min_early=mn if min_early is None else min(mn,min_early)
                min_occ=np.minimum(min_occ,o.min(axis=0)/256);max_occ=np.maximum(max_occ,o.max(axis=0)/256);checked+=len(batch)
            summaries.append(dict(N=n,cls=cls,actions=len(ts),ordered_sets=len(rows),suffix_words_per_key=256,minimum_early_occupancy=str(Fraction(min_early,1024)),occupancy_min=min_occ.tolist(),occupancy_max=max_occ.tolist(),H_above_1=rising,H_undefined=undefined))
            clock(f'stage2_checked_N{n}_{cls}')
    assert pending is None and witness is not None
    # T3 full-rail derangement and corridor hard-floor controls, all fork pairs.
    controls=[]
    for n,A in ((7,2),(8,2),(9,2),(83,27),(83,30)):
        S=(np.arange(n)+1)%n;readers=2*np.arange(A)
        for kind in ('derangement','corridor'):
            rails=[np.arange(0,n,2),np.arange(1,n,2)]
            if kind=='corridor':rails=[np.arange((n-1)//2-1)*2,np.arange((n-1)//2-1)*2+1] if n<83 else [np.arange(38)*2,np.arange(38)*2+1]
            T=np.tile(np.arange(n),(A,1))
            for a in range(A):
                for rail in rails:T[a,rail]=np.roll(rail,-a)
            U=S[T];inv=np.argsort(U,axis=1)
            assert all(np.all(U[a,readers]!=readers[a]) for a in range(A))
            for a in range(A):
                for b in range(A):
                    if a==b:continue
                    d=inv[a,U[b]]
                    if kind=='derangement':assert np.all(d!=np.arange(n))
                    else:
                        assert np.all(d[readers]!=readers)
                        assert np.all(d[U[:,readers]]!=U[:,readers])
            controls.append(dict(N=n,A=A,kind=kind,ordered_forks=A*(A-1),universal_no_double=True,claim='no fixed sites' if kind=='derangement' else 'no read-site fixed points at lags1,2'))
    save('EXACT_SUMMARY.json',dict(status='PASS',ordered_action_sets=checked,physical_suffix_paths=checked*256,physical_output_ticks=checked*256*8,checked_every_integer_table_cell=True,claims=['relative action orientation','T1 moment and bound','T2 criterion and positive witness','T3 derangement and corridor hard floor'],classes=summaries,controls=controls,full_table=pin(src),theory_repairs=0))
    save('T2_MINIMAL_WITNESS.json',witness);clock('stage2_checkpoint_PASS')
if __name__=='__main__':main()
