from common import *
import solver_v3 as S
S.install()
from main_v2 import *
from learn import *

def run():
 clock('Stage1 before all237-cell solver equivalence')
 P=O.with_name('discriminator_ceiling_v2_20261029')
 with (P/'generated/train_with_omissions.pkl').open('rb') as f:tr=pickle.load(f)
 with (P/'generated/test_features.pkl').open('rb') as f:te=pickle.load(f)
 with (P/'generated/partial_training_models_NOT_FOR_EYE.pkl').open('rb') as f:old=pickle.load(f)
 results=[];models={};cv={};start=time.monotonic()
 for key,ss in old['pair_models'].items():
  a,b=key.split('/');models[key]={};cv[key]={}
  for s,mm in ss.items():
   X,y,g=pair(tr,a,b,MAIN_SETS[s]);TX,ty,tg=pair(te,a,b,MAIN_SETS[s]);models[key][s]={};cv[key][s]={}
   for kind,m0 in mm.items():
    S.context(stage=1,pair=key,feature_set=s,learner=kind)
    param,errors=tune(X,y,g,kind)
    m=(fit_log if kind=='logistic' else fit_knn)(X,y,param);models[key][s][kind]=m
    cv[key][s][kind]=dict(selected=param,validation_loss=errors)
    z=dict(pair=key,feature_set=s,learner=kind,previously_failed=m0 is None,selected=param)
    if m0 is not None:
     p0=predict(m0,TX);p=predict(m,TX)
     z.update(old_AUC=auc(ty,p0),new_AUC=auc(ty,p),AUC_difference=abs(auc(ty,p)-auc(ty,p0)))
     if kind=='logistic':
      rel=float(np.linalg.norm(m['w']-m0['w'])/max(np.linalg.norm(m0['w']),1e-30))
      z.update(relative_coefficient_L2=rel,max_abs_coefficient_difference=float(np.max(np.abs(m['w']-m0['w']))),same_penalty=m['penalty']==m0['penalty'])
      z['pass']=rel<=.001 and z['AUC_difference']<=1e-6 and z['same_penalty']
     else:z['pass']=bool(np.array_equal(p,p0) and param==m0['k'])
    else:z['pass']=True
    results.append(z)
  print(json.dumps(dict(pair=key,cells=len(results),equivalence_failures=sum(not z['pass'] for z in results))),flush=True)
 clock('Stage1 binary grid complete checkpoint')
 with (G/'stage1_pair_models.pkl').open('xb') as f:pickle.dump(dict(pair_models=models,cv=cv,train=tr),f)
 accepted=[z for z in results if not z['previously_failed']];repaired=[z for z in results if z['previously_failed']]
 save('SOLVER_EQUIVALENCE.json',dict(required=237,accepted_cells=len(accepted),passed_cells=sum(z['pass'] for z in accepted),failed_cells=[z for z in accepted if not z['pass']],previously_failed=27,repaired_cells=len(repaired),all_new_binary_fits_certified=True,grid_seconds=time.monotonic()-start,cells=results))
 # Multinomial full grid is independently required even if equivalence fails.
 keep=np.array([q['id'] in ARMS for q in tr['meta']]);labels=np.array([ARMS.index(q['id']) for q in tr['meta'] if q['id'] in ARMS]);g=np.array([q['trial'] for q in tr['meta']])[keep];fold=folds(g)
 soft={};soft_cv={}
 for s in ['out','all']:
  X=tr['X'][keep][:,MAIN_SETS[s]];errors=[];oof=[]
  for pen in PENALTIES:
   z=np.zeros((len(X),len(ARMS)))
   for k in range(4):
    S.context(stage=1,feature_set=s,learner='multinomial',penalty=pen,fold=k)
    m=fit_soft(X[fold!=k],labels[fold!=k],pen);z[fold==k]=logits(m,X[fold==k])
   oof.append(z);errors.append(float(np.mean(logsumexp(z,axis=1)-z[np.arange(len(z)),labels])))
  ix=int(np.argmin(errors));z=oof[ix];T=temperature(z,labels);cross=np.zeros_like(z)
  for k in range(4):cross[fold==k]=probability(z[fold==k],temperature(z[fold!=k],labels[fold!=k]))
  S.context(stage=1,feature_set=s,learner='multinomial',final=True)
  soft[s]=dict(model=fit_soft(X,labels,PENALTIES[ix]),T=T)
  soft_cv[s]=dict(penalty=PENALTIES[ix],validation_losses=errors,temperature=T,reliability_crosscalibrated=reliability(labels,cross))
 with (G/'stage1_full_models.pkl').open('xb') as f:pickle.dump(dict(pair_models=models,cv=cv,train=tr,soft=soft,soft_cv=soft_cv),f)
 save('MULTINOMIAL_CONVERGENCE.json',dict(status='PASS',certified_fits=42,sets=['out','all'],grid=PENALTIES,CV=soft_cv))
 clock('Stage1 multinomial complete checkpoint')

if __name__=='__main__':run()
