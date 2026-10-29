"""Resume with explicit failed-fit cells; frozen learners/grids/decisions unchanged."""
from v2 import *
from itertools import combinations
from scipy.special import logsumexp

MAIN_SETS={**SETS,**{b:BLOCKS[b] for b in 'PTSC'}}
PAIRS=list(combinations(ARMS,2))+[('K0','K0-independent')]

def train_bundle(data):
 models={};cv={}
 for a,b in PAIRS:
  key=a+'/'+b;models[key]={};cv[key]={}
  for s,cols in MAIN_SETS.items():
   X,y,g=pair(data,a,b,cols);models[key][s]={};cv[key][s]={}
   for kind in (['logistic','knn'] if s in ['out','all'] else ['logistic']):
    try:
     param,errors=tune(X,y,g,kind)
     models[key][s][kind]=(fit_log if kind=='logistic' else fit_knn)(X,y,param)
     cv[key][s][kind]=dict(selected=param,validation_loss=errors)
    except RuntimeError as e:
     models[key][s][kind]=None
     cv[key][s][kind]=dict(status='FAILED_FROZEN_OPTIMIZER',error=str(e),no_grid_point_dropped=True,no_failed_iterate_accepted=True)
     print(json.dumps(dict(failed_pair=key,feature_set=s,learner=kind,error=str(e))),flush=True)
  print('trained '+key,flush=True)
 labels=np.array([ARMS.index(q['id']) for q in data['meta'] if q['id'] in ARMS]);keep=np.array([q['id'] in ARMS for q in data['meta']]);g=np.array([q['trial'] for q in data['meta']])[keep];f=folds(g)
 soft={};soft_cv={}
 for s in ['out','all']:
  X=data['X'][keep][:,MAIN_SETS[s]];oof=[];errors=[]
  for pen in PENALTIES:
   z=np.zeros((len(X),len(ARMS)))
   for k in range(4):m=fit_soft(X[f!=k],labels[f!=k],pen);z[f==k]=logits(m,X[f==k])
   oof.append(z);errors.append(float(np.mean(logsumexp(z,axis=1)-z[np.arange(len(z)),labels])))
  ix=int(np.argmin(errors));z=oof[ix];T=temperature(z,labels);cross=np.zeros_like(z)
  for k in range(4):cross[f==k]=probability(z[f==k],temperature(z[f!=k],labels[f!=k]))
  soft[s]=dict(model=fit_soft(X,labels,PENALTIES[ix]),T=T)
  soft_cv[s]=dict(penalty=PENALTIES[ix],validation_losses=errors,temperature=T,reliability_crosscalibrated=reliability(labels,cross))
 return dict(pair_models=models,soft=soft,train=data,cv=cv,soft_cv=soft_cv)

def evaluate_test(bundle,data,bootstrap_count=2000):
 tables={}
 for key,ss in bundle['pair_models'].items():
  a,b=key.split('/');tables[key]={}
  for s,mm in ss.items():
   X,y,g=pair(data,a,b,MAIN_SETS[s]);tables[key][s]={kind:(bootstrap(y,predict(m,X),g,seed=326500000,B=bootstrap_count) if m is not None else dict(bundle['cv'][key][s][kind])) for kind,m in mm.items()}
 keep=np.array([q['id'] in ARMS for q in data['meta']]);labels=np.array([ARMS.index(q['id']) for q in data['meta'] if q['id'] in ARMS]);cal={}
 for s,m in bundle['soft'].items():cal[s]=reliability(labels,probability(logits(m['model'],data['X'][keep][:,MAIN_SETS[s]]),m['T']))
 train=bundle['train'];typical={}
 for d in [-1,*range(9)]:
  typical[str(d)]={};tr=train['X'] if d<0 else train['drops'][:,d];te=data['X'] if d<0 else data['drops'][:,d]
  for s,cols in {**{k:MAIN_SETS[k] for k in ['out','all']},**{k:BLOCKS[k] for k in 'PTSC'}}.items():
   typical[str(d)][s]={}
   for a in ARMS:
    tri=np.array([q['id']==a for q in train['meta']]);tei=np.array([q['id']==a for q in data['meta']]);typical[str(d)][s][a]=typical_fit(tr[tri][:,cols],te[tei][:,cols])
 bundle.update(typical=typical,heldout=tables,feature_sets=MAIN_SETS);del bundle['train']
 return tables,cal

def add_omissions(name):
 # Generation/extraction already verified each packet. Reuse streams; no new draws.
 clock(name+' before omission extraction')
 ds=[]
 for q in rows(G/(name+'_packets.jsonl')):
  ds.append([list(__import__('features').features(q['S'],drop=d,H=q['H'])[0].values()) for d in range(9)])
 with (G/(name+'_features.pkl')).open('rb') as f:z=pickle.load(f)
 z['drops']=np.array(ds)
 with (G/(name+'_with_omissions.pkl')).open('xb') as f:pickle.dump(z,f)
 clock(name+' omissions checkpoint');return z

def main_run():
 clock('Stage3 before main generation');protocol=load('PROTOCOL_V2.json');assert protocol['instrument_valid']
 for q in protocol['code']:assert pin(q['path'])==q
 factor=protocol['null_factor']
 def jobs(base,n):return [dict(id=a,trial=t,**({'factor':factor} if factor and a=='K0-independent' else {})) for t in balanced(base,n) for a in ARMS+['K0-independent']]
 with (G/'train_with_omissions.pkl').open('rb') as f:train=pickle.load(f)
 clock('Stage3 resume uses same128 closed training groups')
 bundle=train_bundle(train)
 failures=[dict(pair=k,feature_set=s,learner=kind,**cv) for k,ss in bundle['cv'].items() for s,ks in ss.items() for kind,cv in ks.items() if cv.get('status')]
 save('TRAINING_FAILURES.json',dict(failures=failures,omitted_from_fitting_or_grid=False))
 required=[z for z in failures if z['feature_set'] in ['out','all']]
 assert not required,'Required out/all model failed frozen optimizer; no test or Eye permitted'
 with (G/'models_frozen.pkl').open('xb') as f:pickle.dump(bundle,f)
 save('CLASSIFIERS_FROZEN.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),models=pin(G/'models_frozen.pkl'),protocol=pin(O/'PROTOCOL_V2.json'),test_packets_generated=False,operational_amendment=pin(O/'OPERATIONAL_AMENDMENT.json'),continuation_code=pin(O/'resume_main_v2.py'),training_CV=bundle['cv'],softmax_CV=bundle['soft_cv']))
 clock('Stage3 classifiers sealed checkpoint')
 generate('test',jobs(326200000,64),bool(factor));test=add_omissions('test')
 tables,cal=evaluate_test(bundle,test)
 with (G/'final_models_unranked.pkl').open('xb') as f:pickle.dump(bundle,f)
 probabilities={}
 for s,m in bundle['soft'].items():
  pp=probability(logits(m['model'],test['X'][:,MAIN_SETS[s]]),m['T'])
  probabilities[s]={a:dict(zip(ARMS,map(float,pp[np.array([q['id']==a for q in test['meta']])].mean(0)))) for a in ARMS+['K0-independent']}
 typical_reference={s:{a:dict(n=len(m['reference']),mean=float(np.mean(m['reference'])),q=np.quantile(m['reference'],[.01,.05,.5,.95,.99]).tolist()) for a,m in mm.items()} for s,mm in bundle['typical']['-1'].items()}
 save('generated/MAIN_RAW.json',dict(heldout=tables,test_reliability=cal,test_mean_calibrated_probabilities_by_arm=probabilities,typicality_test_reference=typical_reference,training_softmax_CV=bundle['soft_cv'],train_groups=128,test_groups=64,arms=ARMS,null_arm='K0-independent',null_arm_multinomial='control only; not a duplicate cipher class',feature_count=189,failed_fits=failures,operational_amendment=pin(O/'OPERATIONAL_AMENDMENT.json'),eye_reads=0))
 clock('Stage3 main heldout checkpoint')

def replicate_null():
 clock('Stage3 before size-matched replicate null');protocol=load('PROTOCOL_V2.json');factor=protocol['null_factor'];vals=[]
 for r in range(protocol['main_null_replicates']):
  base=326300000+r*1000
  jobs=null_jobs(base,128,factor)+null_jobs(base+500,64,factor)
  data=generate('main_null_'+str(r),jobs,bool(factor));trials=set(balanced(base,128));mask=np.array([q['trial'] in trials for q in data['meta']])
  result={s:{} for s in ['out','all']}
  for s in ['out','all']:
   X,y,g=pair(data,'K0','K0-independent',SETS[s])
   # All rows are exactly the two null arms, so mask and pair order agree.
   assert len(mask)==len(X)
   for kind in ['logistic','knn']:
    param,errors=tune(X[mask],y[mask],g[mask],kind);m=(fit_log if kind=='logistic' else fit_knn)(X[mask],y[mask],param)
    result[s][kind]=auc(y[~mask],predict(m,X[~mask]))
  vals.append(result)
  with (G/'main_null_progress.jsonl').open('a') as f:f.write(json.dumps(dict(replicate=r,result=result))+'\n')
  print(json.dumps(dict(main_null=r,result=result)),flush=True)
 save('MAIN_NULL.json',dict(n=len(vals),training_groups=128,test_groups=64,summary=summary(vals),values=vals,namespace=326300000))
 clock('Stage3 replicate null complete checkpoint')

def holm(p):
 order=sorted(p,key=p.get);out={};v=0
 for i,k in enumerate(order):v=max(v,(len(order)-i)*p[k]);out[k]=min(1.,v)
 return out

def calibrate_tables(main,null):
 p={}
 for key,sets in main['heldout'].items():
  for s in ['out','all']:
   for kind in ['logistic','knn']:
    v=np.array([z[s][kind] for z in null['values']]);row=sets[s][kind]
    row.update(null_rank_p=float((1+np.sum(v>=row['AUC']))/(len(v)+1)),null_q99=float(np.quantile(v,.99)),null_replicates=len(v))
  if all(a in PERSISTENT for a in key.split('/')):p[key]=sets['out']['logistic']['null_rank_p']
 adjusted=holm(p)
 for k in p:
  z=main['heldout'][k]['out']['logistic'];z.update(Holm_p=adjusted[k],SEPARABLE=bool(z['AUC']>z['null_q99'] and adjusted[k]<=.05))
 main.update(null_summary=null['summary'],persistent_primary='out/logistic',Holm_alpha=.05,null_rank_rule='(1+replicates >= observed)/(N+1); unflipped second-arm-positive AUC',separable_pairs=[k for k in p if main['heldout'][k]['out']['logistic']['SEPARABLE']])
 return main

def rank_main():
 clock('Stage3 before final null calibration');main=calibrate_tables(load('generated/MAIN_RAW.json'),load('MAIN_NULL.json'))
 save('MAIN.json',main)
 with (G/'final_models_unranked.pkl').open('rb') as f:bundle=pickle.load(f)
 bundle['heldout']=main['heldout']
 with (G/'final_models.pkl').open('xb') as f:pickle.dump(bundle,f)
 clock('Stage3 calibrated MAIN sealed checkpoint')

if __name__=='__main__':globals()[sys.argv[1]]()
