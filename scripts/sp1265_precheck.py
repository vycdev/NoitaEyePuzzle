"""Numerical construction preflight on an already graded reduced table only."""
from sp1265_support import *
from sp1265_baseline import em_step

def main():
 clock('stage2_numerical_construction_preflight');ip=ROOT/'generated/wf1261/inputs/fitted_s6.json';zp=ROOT/'generated/wf1261/outputs/fitted_s6.json.marginals.npy';p=read(ip);z=np.load(zp);n=p['n'];base=(np.arange(n)+1)%n;P=np.zeros_like(z);P[:,:,base]=z;_,unknown,allowed=initialise(p,1265);pools={}
 for j in unknown:
  pool=sorted(sorted(range(n),key=lambda r:(-float(1-z[j,r,r]),r))[:p['support']]);pools[j]=pool;P[j]=project_values(P[j]+.001,allowed[j],pool)
 cnt,H,loss,obs=expectation(p,P,unknown);ref,ref_loss,ref_obs=em_step(p,P,unknown,allowed);fwd=forward(p,P);error=float(np.max(abs(cnt-ref)));assert error<1e-9 and abs(loss-ref_loss)<1e-12 and abs(loss-fwd)<1e-12 and obs==ref_obs
 assert np.isfinite(P).all() and np.isfinite(H).all() and np.isfinite(cnt).all()
 for j in unknown:
  T=P[j][:,base];assert set(np.flatnonzero(1-np.diag(T)>1e-8))==set(pools[j]);assert abs(n-np.trace(T)-p['support'])<1e-12;assert np.max(abs(T.sum(axis=0)-1))<1e-10
 dump('PRECHECK1265',dict(utc=utc(),status='PASS',scope='Existing graded12card table only; no fresh plant, no recovery result or parameter selection.',input=pin(ip),fitted=pin(zp),count_max_error=error,loss_error=abs(loss-fwd),observations=obs,row_error=float(np.max(abs(P.sum(axis=2)-1))),column_error=float(np.max(abs(P.sum(axis=1)-1))),hard_support_and_finite_values=True))
if __name__=='__main__':main()
