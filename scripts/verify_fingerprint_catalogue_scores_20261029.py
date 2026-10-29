"""Independent sorted-rank/vectorized verification of every completed pilot score."""
import os,sys,json
from pathlib import Path
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1',MKL_NUM_THREADS='1')
from fingerprint_catalogue_20261029 import ROOT,OUT,GEN,read,put,Region,clock
import numpy as np
def run():
 assert (OUT/'PILOT.json').exists()
 clock('validation before independent synthetic rank-score audit')
 P=read(OUT/'PROTOCOL.json');a={};N=0;max_error=0
 for c in P['pilot']['cells']:
  p=GEN/f'pilot_{c}.jsonl';rows=[json.loads(s) for s in p.read_text().splitlines()] if p.exists() else []
  if len(rows)==96:a[c]=np.array([[r['v'][k] for k in P['primary']['features']] for r in rows],dtype=float)
 for c,v in a.items():
  ref=np.sort(v[:32],axis=0)
  def q(x):
   cols=[]
   for k in range(5):
    lower=(1+np.searchsorted(ref[:,k],x[:,k],side='right'))/33
    upper=(33-np.searchsorted(ref[:,k],x[:,k],side='left'))/33
    cols.append(np.minimum(1,2*np.minimum(lower,upper)))
   return np.stack(cols,axis=1)
  cq=q(v[32:64]);ct=np.sort(-np.log(cq).sum(axis=1));model=Region(v[:32].tolist(),v[32:64].tolist())
  for true,x in a.items():
   tests=x[64:];ts=-np.log(q(tests)).sum(axis=1)
   independent=(33-np.searchsorted(ct,ts-1e-12,side='left'))/33
   production=np.array([model.p(t.tolist()) for t in tests]);error=float(np.abs(independent-production).max())
   assert error==0,(c,true,error);max_error=max(max_error,error);N+=len(tests)
 result=dict(status='PASS',completed_cells=len(a),cross_cell_heldout_scores=N,maximum_p_error=max_error,method='Independent NumPy sorted reference ranks/searchsorted calibration; production uses explicit comparisons and scalar math. Inclusive ties and fixed1e-12 roundoff tolerance match. No parameter fitting or new plants.',clock=clock('validation independent rank-score checkpoint'))
 put(OUT/'SCORE_AUDIT.json',result);print(json.dumps(result))
if __name__=='__main__':run()
