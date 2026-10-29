"""Outward interval verification of the frozen finite grid, all continuous r.

Exact Fraction powers enclose the basis at the literal frozen binary64 nodes.
Every subsequent arithmetic operation is rounded outward with nextafter.
This is verification of the stopped search, not an expanded parameter search.
"""
from common import *
from fractions import Fraction as Q
import numpy as np

def down(x):return np.nextafter(x,-np.inf)
def up(x):return np.nextafter(x,np.inf)
def exact(values):
    a=np.array([float(x) for x in values]);return down(a),up(a)
def add(a,b):return down(a[0]+b[0]),up(a[1]+b[1])
def sub(a,b):return down(a[0]-b[1]),up(a[1]-b[0])
def mul(a,b):
    xs=np.array([a[0]*b[0],a[0]*b[1],a[1]*b[0],a[1]*b[1]])
    return down(xs.min(axis=0)),up(xs.max(axis=0))
def exact_basis(x):
    x=Q.from_float(x);p=[x**i for i in range(64)]
    values=[sum(p[a:b])/Q(b-a) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
    values.append(36*sum(p[:32]));return exact(values)

def main():
    clock('before_finite_grid_interval_certificate')
    frozen=read('FROZEN.json');assert pin(OUT/'FROZEN.json')['sha256']==read('FROZEN_PIN.json')['sha256']
    grid=frozen['grid'];supports=[(f,n) for f in grid['kF'] for n in grid['kN'] if f+n==0 or f+n>=3]
    fs=[1-Q(f,41) for f,n in supports];gs=[1-Q(f+n,83) for f,n in supports]
    F=tuple(a[:,None] for a in exact(fs));G=tuple(a[:,None] for a in exact(gs))
    O=(np.ones((len(fs),1)),)*2
    FD=sub(F,G);D=sub(O,F)
    scale=np.array([[1,1,1,1,1,1152.]])
    GG=mul(G,(scale,scale));rmin=np.array([float(f==41) for f,n in supports]);rmax=np.array([float(f!=0) for f,n in supports])
    bases={x:exact_basis(x) for x in set(grid['alpha']+grid['z'])}
    results={}
    for name in ('target','control'):
        target=frozen[name];limits=np.array(target['intervals']+[target['S2']]);L,U=limits.T
        counts=np.zeros(6,dtype=np.int64);total=0;min_late=float('inf')
        for alpha in grid['alpha']:
            A=tuple(np.maximum(0,a)[None,:] for a in bases[alpha])
            for z in grid['z']:
                if alpha>z:continue
                # Verify admissibility exactly as rational arithmetic, not tolerance.
                aa,zz=Q.from_float(alpha),Q.from_float(z)
                entries=[aa+(zz-aa)/h+(1-zz)/83 for h in (41,42)]
                entries += [(zz-aa)/h+(1-zz)/83 for h in (41,42)]
                if min(entries+[1-zz])<0:continue
                Z=tuple(a[None,:] for a in bases[z])
                C=add(add(GG,mul(FD,Z)),mul(D,A));cl,ch=C;bl,bh=A
                # A>=0 and r>=0. Derive conservative OUTER r intervals.
                num=down(cl-U);low=np.zeros_like(cl)
                np.divide(np.maximum(0,num),bh,out=low,where=bh>0);low=down(low)
                low[(bh==0)&(num>0)]=np.inf
                num_hi=up(ch-L);high=np.full_like(ch,np.inf)
                np.divide(num_hi,bl,out=high,where=bl>0);high=up(high)
                high[num_hi<0]=-np.inf
                rl=rmin.copy();rh=rmax.copy();total+=len(fs)
                for j in range(6):
                    rl=np.maximum(rl,low[:,j]);rh=np.minimum(rh,high[:,j]);ok=rl<=rh
                    counts[j]+=int(ok.sum())
                    if j==3 and np.any(ok):
                        late=down(cl[ok,4]-up(rh[ok]*bh[0,4]));min_late=min(min_late,float(late.min()))
        results[name]=dict(points=total,sequential_outer_survivors=counts.tolist(),
                           first_four_min_late_lower_bound=min_late if np.isfinite(min_late) else None,
                           full_grid_empty_certified=bool(counts[-1]==0),
                           literal_float_nodes=True)
        assert counts[-1]==0
    save('INTERVAL_CERTIFICATE.json',dict(status='PASS',method=__doc__,results=results,
         certificate_scope='Only frozen integer supports and alpha/z grid; r continuous. No certificate for intervening spectral parameters, source priors or general deck ciphers.'))
    clock('interval_certificate_checkpoint_PASS')

if __name__=='__main__':main()
