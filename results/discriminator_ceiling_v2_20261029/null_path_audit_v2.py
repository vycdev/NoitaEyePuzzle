"""Attempt the full frozen size-matched null path; observe failures only."""
from common import *
import numpy as np,learn,inspect
import main_v2 as M

def run():
 clock('Stage3 before independent null-path attempt')
 original=learn.minimize;last={}
 def observe(*args,**kwargs):
  res=original(*args,**kwargs);info={};frame=inspect.currentframe().f_back
  while frame:
   name=frame.f_code.co_name;loc=frame.f_locals
   if name=='fit_log':info['penalty']=loc['penalty']
   if name=='tune':info['fold']=int(loc['k'])
   if name=='replicate_null':info.update(replicate=int(loc['r']),feature_set=loc['s'],learner=loc['kind'])
   frame=frame.f_back
  last.clear();last.update(**info,iterations=int(res.nit),success=bool(res.success),message=str(res.message),max_abs_gradient=float(np.max(np.abs(res.jac))),options=kwargs.get('options'))
  return res
 learn.minimize=observe
 try:M.replicate_null()
 except RuntimeError as e:
  progress=G/'main_null_progress.jsonl';n=sum(1 for _ in progress.open()) if progress.exists() else 0
  save('NULL_MAIN_FAILURE.json',dict(status='BLOCKED_FROZEN_LEARNER_NONCONVERGENCE',error=str(e),completed_replicates=n,frozen_replicates=127,last_optimizer=last,no_grid_point_dropped=True,no_failed_iterate_accepted=True,main_test_generated=(G/'test_packets.jsonl').exists(),eye_reads=0))
 finally:learn.minimize=original
 clock('Stage3 independent null-path attempt checkpoint')

if __name__=='__main__':run()
