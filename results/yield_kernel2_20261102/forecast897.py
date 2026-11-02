"""Whole-key/run mixture. Inputs are text census and frozen K2 only."""
from runtime897 import *
from kernel897 import ids
from features897 import census
from scipy.special import expit,ndtri

DRAW=512
def predict(pt,A,m,kernels,kh,tag,scale=1.,blind=False,cap=None):
 x=census(pt,TREE,history_blind=blind,cap=cap);model=kernels['machines'][m][str(A)]
 ix=ids(x);beta=np.array(model['beta']);offset=np.array(model['offsets']);z=beta[ix].sum(axis=1)
 bucket=x[:,12]*2+(x[:,1]>=4);rng=np.random.default_rng(seed('897|forecast',tag,m,blind,scale,cap))
 selected=rng.integers(len(offset),size=DRAW);p=expit(z[None,:]+offset[selected[:,None],bucket[None,:]])
 if scale!=1:p[:,x[:,1]>=4]*=scale
 # One key is retained across all pairs/bins in a packet draw. Run latents span
 # bin boundaries. Distinct pair/run residuals are conditionally independent.
 clusters={};ci=[]
 for row in x:
  key=(int(row[8]),int(row[9]))
  ci.append(clusters.setdefault(key,len(clusters)))
 ci=np.array(ci);rho=np.array(model['rho'])[x[:,12]]
 shared=rng.standard_normal((DRAW,len(clusters)))[:,ci]
 zz=np.sqrt(rho)[None,:]*shared+np.sqrt(1-rho)[None,:]*rng.standard_normal(p.shape)
 y=zz<ndtri(np.clip(p,1e-9,1-1e-9))
 draws=np.column_stack([y[:,x[:,12]==b].sum(axis=1)for b in range(5)]).astype(np.int16)
 return dict(A=A,machine=m,source_hash=digest(pt),census_hash=digest(x.tolist()),kernel_hash=kh,
             inputs=['text_only_history_census','alphabet','frozen_K2','source_hash','simulation_seed'],
             tag=tag,scale=scale,history_blind=blind,cap=cap,draws=draws.tolist(),
             bins_mean=p.mean(axis=0)@np.array([(x[:,12]==b).astype(float)for b in range(5)]).T,
             deep_budget=[int(((x[:,1]>=4)&(x[:,12]==b)).sum())for b in range(5)],
             sealed_ns=time.monotonic_ns())

def serializable(p):
 p=dict(p);p['bins_mean']=np.asarray(p['bins_mean']).tolist();return p

def summarize(preds,nboot=4096,tag='summary'):
 # Conditional on each already-generated text, resample one key/run draw per
 # packet. Entire vectors stay together, preserving their predicted covariance.
 ar=np.array([p['draws']for p in preds],dtype=np.int16);N=len(ar)
 rng=np.random.default_rng(seed('897|cohort',tag));idx=rng.integers(ar.shape[1],size=(nboot,N))
 sim=ar[np.arange(N)[None,:],idx,:];s2=sim[:,:,:4].sum(axis=2)
 lb=(s2>=45)&(s2<=95)&(sim[:,:,0]<=6)&(sim[:,:,1]>=8)&(sim[:,:,2]<=24)&(sim[:,:,3]>=28)&(sim[:,:,4]<=24)
 lc=lb.sum(axis=1);v=sim.var(axis=1);flat=ar.reshape(-1,5);fm=float(np.median(flat[:,:4].sum(axis=1)))
 return dict(n=N,forecast_median_S2=fm,forecast_LATE5_mean=float(lc.mean()),forecast_LATE5_median=float(np.median(lc)),
             LATE5_99=np.quantile(lc,[.005,.995]).tolist(),
             bin_variance_mean=v.mean(axis=0).tolist(),bin_variance99=np.quantile(v,[.005,.995],axis=0).T.tolist(),
             bins_mean=flat.mean(axis=0).tolist(),S2_median99=np.quantile(np.median(s2,axis=1),[.005,.995]).tolist(),
             nboot=nboot,draws_per_text=int(ar.shape[1]))

def grade(forecast,rows):
 ar=np.array([r['bins']for r in rows]);med=float(np.median(ar[:,:4].sum(axis=1)));lc=sum(late(r['bins'])for r in rows);v=ar.var(axis=0)
 reasons=[]
 if abs(med-forecast['forecast_median_S2'])>8:reasons.append('S2')
 lo,hi=forecast['LATE5_99']
 if not lo<=lc<=hi:reasons.append('LATE5')
 for b in (0,4):
  lo,hi=forecast['bin_variance99'][b]
  if not lo<=v[b]<=hi:reasons.append(f'bin{b+1}_variance')
 return dict(**forecast,measured_median_S2=med,measured_LATE5=lc,measured_bins_mean=ar.mean(axis=0).tolist(),measured_bin_variance=v.tolist(),passes=not reasons,failures=reasons)
