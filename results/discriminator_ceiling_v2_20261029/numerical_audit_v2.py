"""Observe the exact unchanged failing call; never change options or outputs."""
from common import *
import pickle,numpy as np,learn,inspect
from main_v2 import train_bundle
from study import pair,SETS

def audit():
 clock('Stage3 before exact numerical failure replay')
 with (G/'train_with_omissions.pkl').open('rb') as f:data=pickle.load(f)
 original=learn.minimize;calls=[]
 def observe(*args,**kwargs):
  result=original(*args,**kwargs)
  context={};frame=inspect.currentframe().f_back
  while frame is not None:
   loc=frame.f_locals;name=frame.f_code.co_name
   if name=='fit_log':context['penalty']=loc['penalty']
   if name=='tune':context['fold']=int(loc['k'])
   if name=='train_bundle':context.update(pair=loc['key'],feature_set=loc['s'],learner=loc['kind'])
   frame=frame.f_back
  calls.append(dict(call=len(calls),**context,options=kwargs.get('options'),success=bool(result.success),status=int(result.status),message=str(result.message),iterations=int(result.nit),function_evaluations=int(result.nfev),objective=float(result.fun),max_abs_gradient=float(np.max(np.abs(result.jac))),gradient_l2=float(np.linalg.norm(result.jac))))
  return result
 learn.minimize=observe;error=None
 try:train_bundle(data)
 except RuntimeError as e:error=str(e)
 finally:learn.minimize=original
 assert error is not None and calls[-1]['iterations']==300 and calls[-1]['max_abs_gradient']>1e-3
 assert not (G/'test_packets.jsonl').exists() and not (O/'EYE_ACCESS_LOCK.json').exists()
 save('NUMERICAL_FAILURE.json',dict(pair=calls[-1]['pair'],feature_set=calls[-1]['feature_set'],learner=calls[-1]['learner'],training_groups=128,training_rows=256,error=error,calls=calls,options_outputs_and_returned_results_unchanged=True,learning_code_unchanged=pin(O/'learn.py')['sha256']==pin(ROOT/'results/discriminator_ceiling_20261029/learn.py')['sha256'],frozen_protocol=pin(O/'PROTOCOL_V2.json'),training_features=pin(G/'train_with_omissions.pkl'),main_test_generated=False,eye_reads=0,restriction='User requires320 code unchanged; only null calibration redesign permitted. Increasing optimizer iteration limit, altering tolerance, dropping a grid point, accepting failed iterate or changing optimizer would alter the frozen pipeline.'))
 clock('Stage3 exact numerical failure confirmed checkpoint')

if __name__=='__main__':audit()
