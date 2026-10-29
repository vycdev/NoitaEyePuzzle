"""Capture partial diagnostics from unchanged fitted functions, never use them on Eye."""
from common import *
import pickle,numpy as np,inspect,learn
import resume_main_v2 as R

def run():
 clock('Stage3 before complete unchanged-learner failure inventory')
 with (G/'train_with_omissions.pkl').open('rb') as f:tr=pickle.load(f)
 original=learn.minimize;calls=[]
 def observe(*args,**kwargs):
  res=original(*args,**kwargs);info={};frame=inspect.currentframe().f_back
  while frame:
   name=frame.f_code.co_name;loc=frame.f_locals
   if name in ['fit_log','fit_soft']:info.update(function=name,penalty=loc['penalty'])
   if name=='tune':info['fold']=int(loc['k'])
   if name=='train_bundle':
    info['feature_set']=loc['s']
    if info.get('function')=='fit_log':info.update(pair=loc['key'],learner=loc['kind'])
    else:info.update(fold=int(loc['k']),learner='multinomial')
   frame=frame.f_back
  if not res.success:
   calls.append(dict(**info,options=kwargs.get('options'),success=False,iterations=int(res.nit),message=str(res.message),max_abs_gradient=float(np.max(np.abs(res.jac))),objective=float(res.fun),rejected=bool(np.max(np.abs(res.jac))>1e-3)))
  return res
 learn.minimize=observe;failure=None;locals_=None
 try:R.train_bundle(tr)
 except RuntimeError as e:
  failure=str(e);tb=e.__traceback__
  while tb:
   if tb.tb_frame.f_code.co_name=='train_bundle':locals_=tb.tb_frame.f_locals
   tb=tb.tb_next
 finally:learn.minimize=original
 assert failure and locals_ is not None
 cv=locals_['cv'];models=locals_['models'];failed=[dict(pair=k,feature_set=s,learner=kind,**v) for k,ss in cv.items() for s,ks in ss.items() for kind,v in ks.items() if v.get('status')]
 valid=sum(m is not None for ss in models.values() for ks in ss.values() for m in ks.values())
 with (G/'partial_training_models_NOT_FOR_EYE.pkl').open('xb') as f:pickle.dump(dict(pair_models=models,cv=cv),f)
 save('TRAINING_FAILURES.json',dict(failures=failed,required_out_all_failures=[z for z in failed if z['feature_set'] in ['out','all']],no_grid_point_dropped=True,no_failed_iterate_accepted=True))
 save('TRAINING_INVENTORY.json',dict(status='BLOCKED_FROZEN_LEARNER_NONCONVERGENCE',pair_models_attempted=valid+len(failed),valid_pair_models=valid,failed_pair_models=len(failed),softmax_failure=calls[-1],optimizer_non_success_calls=calls,partial_models=pin(G/'partial_training_models_NOT_FOR_EYE.pkl'),partial_models_not_eligible_for_test_or_eye=True,unchanged_learn=pin(O/'learn.py'),main_test_generated=False,eye_reads=0,restriction='User allows only null-rule redesign and requires320 learner/code unchanged. Iteration/tolerance/optimizer changes or dropping failed grid points are forbidden.'))
 clock('Stage3 unchanged-learner inventory sealed checkpoint')

if __name__=='__main__':run()
