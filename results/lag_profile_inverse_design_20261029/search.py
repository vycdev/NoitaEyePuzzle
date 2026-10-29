"""Exhaust a frozen spectral grid and solve reader overlap continuously. No RNG."""
from common import *
import csv
import numpy as np

LABELS=['1-4','5-8','9-16','17-32','33-64','S2']
def basis(x):
    y=x**np.arange(64)
    bins=np.array([y[a:b].mean() for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]])
    return np.r_[bins,36*y[:32].sum()]

def run(frozen,which):
    target=frozen[which];grid=frozen['grid'];guard=grid['numerical_guard']
    kF,kN=np.meshgrid(grid['kF'],grid['kN'],indexing='ij');kF=kF.ravel();kN=kN.ravel()
    keep=((kF+kN)==0)|((kF+kN)>=3);kF=kF[keep];kN=kN[keep]
    f=1-kF/41;g=1-(kF+kN)/83
    rmin=np.where(kF==41,1.,0.);rmax=np.where(kF==0,0.,1.)
    limits=np.array(target['intervals']+[target['S2']],float)
    lower,upper=limits.T;width=upper-lower
    center=np.r_[np.array(target.get('rates',np.array(target['counts'])/target['opportunities'])),
                 target.get('mean_S2',66.)]
    out=[];total=0;prefix_counts=np.zeros(6,dtype=np.int64);conflicts={}
    best=None;bestscore=float('inf');nearest=None;near_score=float('inf')
    # Trade diagnostics: impose early/near/plateau bins, then minimize late and S2.
    trade=dict(points_first_four=0,min_late=float('inf'),max_S2=float('-inf'),
               min_early_with_bins2to5_and_S2=float('inf'))
    path=GEN/(which+'_feasible.csv')
    with path.open('w') as stream:
        writer=csv.writer(stream);writer.writerow(['kF','kN','alpha','z','r_lo','r_hi'])
        for alpha in grid['alpha']:
            A=basis(alpha)
            for z in grid['z']:
                if alpha>z:continue
                # Constant entry categories suffice for exact matrix nonnegativity.
                diag=[alpha+(z-alpha)/h+(1-z)/83 for h in (41,42)]
                off=[(z-alpha)/h+(1-z)/83 for h in (41,42)]
                if min(diag+off+[1-z]) < -1e-15:continue
                Z=basis(z)
                C=np.empty((len(f),6))
                C[:,:5]=g[:,None]+(f-g)[:,None]*Z[None,:5]+(1-f)[:,None]*A[None,:5]
                C[:,5]=1152*g+(f-g)*Z[5]+(1-f)*A[5]
                assert np.all(A>=0)
                tiny=A<=1e-250
                lo=np.full_like(C,-np.inf);hi=np.full_like(C,np.inf)
                np.divide(C-upper-guard,A,out=lo,where=~tiny)
                np.divide(C-lower+guard,A,out=hi,where=~tiny)
                impossible=tiny[None,:]&((C<lower-guard)|(C>upper+guard))
                lo[impossible]=np.inf;hi[impossible]=-np.inf
                rl=rmin.copy();rh=rmax.copy();total+=len(f)
                for j in range(6):
                    rl=np.maximum(rl,lo[:,j]);rh=np.minimum(rh,hi[:,j]);prefix_counts[j]+=np.count_nonzero(rl<=rh)
                ok=rl<=rh
                # Keep the complete finite grid feasible set in ignored bulk.
                for i in np.flatnonzero(ok):
                    row=[int(kF[i]),int(kN[i]),alpha,z,float(rl[i]),float(rh[i])]
                    writer.writerow(row);out.append(row)
                weights=1/width**2
                rstar=np.clip(((C-center)*A*weights).sum(axis=1)/(A*A*weights).sum(),rmin,rmax)
                profiles=C-rstar[:,None]*A
                score=(((profiles-center)/width)**2).sum(axis=1)
                idx=int(np.argmin(score))
                if score[idx]<near_score:
                    near_score=float(score[idx]);nearest=dict(kF=int(kF[idx]),kN=int(kN[idx]),alpha=alpha,z=z,
                        r=float(rstar[idx]),profile=profiles[idx,:5].tolist(),S2=float(profiles[idx,5]),
                        standardized_squared_error=near_score,
                        outside=[LABELS[j] for j in range(6) if not lower[j]<=profiles[idx,j]<=upper[j]])
                if np.any(ok):
                    rf=np.clip(rstar,rl,rh);pf=C-rf[:,None]*A
                    score=(((pf-center)/width)**2).sum(axis=1);score[~ok]=np.inf
                    idx=int(np.argmin(score))
                    if score[idx]<bestscore:
                        bestscore=float(score[idx]);best=dict(kF=int(kF[idx]),kN=int(kN[idx]),alpha=alpha,z=z,
                            epsilon=1-z,r=float(rf[idx]),r_interval=[float(rl[idx]),float(rh[idx])],
                            profile=pf[idx,:5].tolist(),S2=float(pf[idx,5]),objective=bestscore)
                # The conflicting affine reader bounds provide an auditable certificate.
                all_lo=np.column_stack([rmin,lo]);all_hi=np.column_stack([rmax,hi])
                il=all_lo.argmax(axis=1);iu=all_hi.argmin(axis=1)
                for a,b in zip(il[~ok],iu[~ok]):
                    name=('physical r' if a==0 else LABELS[a-1])+' lower r / '+('physical r' if b==0 else LABELS[b-1])+' upper r'
                    conflicts[name]=conflicts.get(name,0)+1
                xlo=np.maximum(rmin,np.max(lo[:,:4],axis=1));xhi=np.minimum(rmax,np.min(hi[:,:4],axis=1));xok=xlo<=xhi
                if np.any(xok):
                    trade['points_first_four']+=int(xok.sum())
                    trade['min_late']=min(trade['min_late'],float(np.min(C[xok,4]-A[4]*xhi[xok])))
                    trade['max_S2']=max(trade['max_S2'],float(np.max(C[xok,5]-A[5]*xlo[xok])))
                xlo=np.maximum(rmin,np.max(lo[:,1:],axis=1));xhi=np.minimum(rmax,np.min(hi[:,1:],axis=1));xok=xlo<=xhi
                if np.any(xok):trade['min_early_with_bins2to5_and_S2']=min(trade['min_early_with_bins2to5_and_S2'],float(np.min(C[xok,0]-A[0]*xhi[xok])))
    # Compact projections of the whole feasible grid, with full intervals in CSV.
    projection={}
    if out:
        arr=np.array(out)
        for i,name in enumerate(['kF','kN','alpha','z','r_lo','r_hi']):projection[name]=[float(arr[:,i].min()),float(arr[:,i].max())]
    for k,v in trade.items():
        if isinstance(v,float) and not np.isfinite(v):trade[k]=None
    return dict(target=which,grid_points_examined=total,continuous_r_intervals=len(out),
                feasible=bool(out),best=best,projection=projection,closest_least_squares_diagnostic=nearest,
                sequential_survivors=dict(zip(LABELS,map(int,prefix_counts))),trade=trade,
                conflicting_bounds=dict(sorted(conflicts.items(),key=lambda x:-x[1])[:15]),
                full_set=pin(path),certificate='All points exhaustively intersect six affine inequalities and physical r bounds, expanded by 1e-12. Scope is this finite alpha/z/support grid, all r in [0,1].')

def main():
    clock('before_stage2_analytic_search')
    frozen=read('FROZEN.json');assert pin(OUT/'FROZEN.json')['sha256']==read('FROZEN_PIN.json')['sha256']
    result=run(frozen,'target');save('TARGET_SEARCH.json',result)
    clock('stage2_target_checkpoint')
    control=run(frozen,'control');save('CONTROL_SEARCH.json',control)
    # This family does not encode later branch edits; even a fitting moment curve
    # cannot be asserted to contain the step121 fixed-action BE3 point.
    save('STAGE2.json',dict(target_feasible=result['feasible'],control_feasible=control['feasible'],
         reliability='UNRELIABLE_CONTROL' if not control['feasible'] else 'UNVERIFIED_PARAMETER_CONTAINMENT',
         control_parameter_containment=False,
         reason='The mandatory TC+BE3 control region is empty. Independently, the frozen single-fork shared-source moment family does not include its later differing letters or quenched letter reuse. Stop; no family exclusion.',
         stage3='NOT_RUN',pilot_packets=0,screen_packets=0,confirmation_packets=0,
         no_cipher_family_exclusion=True,no_readable_text=True))
    clock('stage2_checkpoint_control_STOP')

if __name__=='__main__':main()
