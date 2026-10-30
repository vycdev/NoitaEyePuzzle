"""Independent probability-form gradient/objective replay of serialized models."""
from common import *
import numpy as np,pickle
from scipy.special import expit,logsumexp
from study import pair

def objective(m,X,y):
 Z=np.column_stack((np.ones(len(X)),(X-m['mean'])/m['scale']))
 if 'w' in m:
  a=Z@m['w'];p=expit(a)
  value=np.sum(np.where(y==1,np.logaddexp(0,-a),np.logaddexp(0,a)))
  grad=np.zeros(len(m['w']))
  for i in range(len(y)):grad+=Z[i]*(p[i]-y[i])
  grad[1:]+=m['penalty']*m['w'][1:]
  value+=m['penalty']/2*np.dot(m['w'][1:],m['w'][1:])
 else:
  a=Z@m['W'];p=np.exp(a-logsumexp(a,axis=1,keepdims=True))
  value=np.sum(logsumexp(a,axis=1)-a[np.arange(len(y)),y])+m['penalty']/2*np.sum(m['W'][1:]**2)
  grad=np.zeros_like(m['W'])
  for i in range(len(y)):
   q=p[i].copy();q[y[i]]-=1;grad+=np.outer(Z[i],q)
  grad[1:]+=m['penalty']*m['W'][1:]
 return float(value),float(np.max(np.abs(grad)))

def run():
 clock('Stage1/2 before independent serialized gradient audit')
 with (G/'stage1_full_models.pkl').open('rb') as f:b=pickle.load(f)
 P=O.with_name('discriminator_ceiling_v2_20261029')
 with (P/'generated/partial_training_models_NOT_FOR_EYE.pkl').open('rb') as f:old=pickle.load(f)
 values=[];gaps=[];tr=b['train']
 for key,ss in b['pair_models'].items():
  for s,mm in ss.items():
   m=mm['logistic'];cols=load('PROTOCOL_V3.json')['unchanged_scientific_protocol']['sets'][s]
   X,y,g=pair(tr,*key.split('/'),cols);v,gn=objective(m,X,y)
   assert gn<=1e-6 and abs(v-m['certificate']['objective'])<1e-8
   values.append(dict(pair=key,set=s,gradient=gn,objective=v))
   m0=old['pair_models'][key][s]['logistic']
   if m0 is not None:
    v0,g0=objective(m0,X,y);assert v<=v0+1e-8;gaps.append(v0-v)
 keep=np.array([q['id'] in ARMS for q in tr['meta']]);y=np.array([ARMS.index(q['id']) for q in tr['meta'] if q['id'] in ARMS])
 for s,mm in b['soft'].items():
  cols=load('PROTOCOL_V3.json')['unchanged_scientific_protocol']['sets'][s]
  v,gn=objective(mm['model'],tr['X'][keep][:,cols],y)
  assert gn<=1e-6 and abs(v-mm['model']['certificate']['objective'])<1e-8
  values.append(dict(pair='seven-class',set=s,gradient=gn,objective=v))
 certs=list(rows(G/'fit_certificates.jsonl'));assert all(z['converged'] and z['max_abs_gradient']<=1e-6 for z in certs)
 save('OBJECTIVE_AUDIT.json',dict(status='PASS',independent_final_model_checks=len(values),legacy_comparisons=len(gaps),maximum_independent_gradient=max(z['gradient'] for z in values),legacy_minus_new_objective_range=[min(gaps),max(gaps)],all_call_certificates_at_audit=len(certs),certified_max_gradient=max(z['max_abs_gradient'] for z in certs),values=values,proof='Both use summed binary/multinomial cross-entropy and slope-only lambda/2 L2 after identical train-only standardization. Binary Hessian is Z^T diag(p(1-p)) Z plus slope ridge. Multinomial Hessian applies diag(p)-pp^T per row plus slope ridge. Both are convex; ridge makes slopes unique, intercept is unique modulo the softmax common-intercept gauge. The gauge is fixed at mean zero and never changes probabilities. Every fit terminates only after full original-objective max gradient<=1e-8, stricter than required1e-6.'))
 clock('Stage1/2 independent gradient audit complete checkpoint')

if __name__=='__main__':run()
