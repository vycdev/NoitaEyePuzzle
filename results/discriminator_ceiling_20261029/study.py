from common import *
from features import features,detect,NAMES_FEATURES,BLOCKS
from learn import *
from itertools import combinations
import pickle

SETS={'out':BLOCKS['P']+BLOCKS['T']+BLOCKS['S'],'all':list(range(len(NAMES_FEATURES)))}
SETS.update({'minus_'+b:[i for i in SETS['all'] if i not in BLOCKS[b]] for b in 'PTSC'})
def extract(path,name,omissions=False):
 from physical import verify
 from card_reference import scalar_count,lag_count,marginals
 X=[];meta=[];contexts=[];D=[];chars=0;detector_checks=0;scalar_checks=0
 for ix,q in enumerate(rows(path)):
  chars+=verify(q)
  H=q['H'];v,c=features(q['S'],H=H);assert list(v)==NAMES_FEATURES
  if ix<8:
   actual=detect(q['S']);fields=['i','j','start','end','other_start','other_end'];assert [[h[k] for k in fields] for h in actual]==[[h[k] for k in fields] for h in H];detector_checks+=1
  ref=scalar_count(q['S'],H)
  for k in ['flatness','b','bc','T_b','T_bc','EW_b']:assert abs(v['C.'+k]-(ref[k] or 0))<1e-9;scalar_checks+=1
  rr=lag_count(q['S']);assert v['C.S2']==rr['S2'] and abs(v['C.E8']-(rr['E8'] or 0))<1e-12
  mm=marginals(rr['counts'],rr['bin_opportunities'])
  for k,x in zip(['F_early','F_late','log_rate_slope','R_early_over_R_flat'],mm):
   if x is not None and np.isfinite(x):assert abs(v['C.'+k]-x)<1e-8
  X.append(list(v.values()));contexts.append(c);meta.append({k:q[k] for k in ['id','trial','language','book','source_hash','key_hash']})
  if omissions:D.append([list(features(q['S'],drop=d,H=H)[0].values()) for d in range(9)])
 z=dict(X=np.array(X),meta=meta,contexts=contexts,drops=np.array(D) if omissions else None)
 with (G/(name+'_features.pkl')).open('xb') as f:pickle.dump(z,f)
 save(name.upper()+'_VALIDATION.json',dict(packets=len(X),physical_reencrypted_characters=chars,independent_detector_checks=detector_checks,canonical_scalar_checks=scalar_checks,feature_count=len(NAMES_FEATURES),omissions=9 if omissions else 0,features=pin(G/(name+'_features.pkl'))))
 return z
def pair(data,a,b,cols):
 ix=[i for i,q in enumerate(data['meta']) if q['id'] in [a,b]]
 return data['X'][ix][:,cols],np.array([int(data['meta'][i]['id']==b) for i in ix]),np.array([data['meta'][i]['trial'] for i in ix])
def pilot():
 started=time.monotonic();clock('Stage2 power pilot before start')
 save('PILOT_PROTOCOL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),namespace=320000000,groups=32,EN=16,FI=16,max_seconds=1800,primary='all-block nested-CV logistic; second arm positive',positive='K0/FA16 AUC >= .90',negative='K0/K0-independent AUC <= .60',companion='rank-kNN, no gate or winner selection',penalties=PENALTIES,k_grid=K_GRID,code=[pin(O/f) for f in ['study.py','learn.py','features.py','worker.cjs','physical.py','card_reference.py','common.py']]))
 p=draw('pilot',320000000,32,negative=True,seconds=900);data=extract(p,'pilot')
 results={}
 for a,b in [('K0','FA16'),('K0','K0-independent'),('K0','LF4'),('K0','TB3'),('LF4','TB3')]:
  key=a+'/'+b;results[key]={}
  for s in ['out','all']:
   results[key][s]={};X,y,g=pair(data,a,b,SETS[s])
   for kind in ['logistic','knn']:
    assert time.monotonic()-started<1800,'pilot30minute limit'
    z=nested(X,y,g,kind);results[key][s][kind]=z
  print(json.dumps(dict(pair=key,AUC={s:{k:z['AUC'] for k,z in v.items()} for s,v in results[key].items()})),flush=True)
 positive=results['K0/FA16']['all']['logistic']['AUC'];negative=results['K0/K0-independent']['all']['logistic']['AUC'];passed=positive>=.90 and negative<=.60
 save('PILOT.json',dict(instrument='VALID' if passed else 'instrument invalid',passed=passed,positive_AUC=positive,negative_AUC=negative,elapsed_seconds=time.monotonic()-started,results=results,primary='logistic, all blocks',companion='rank-kNN descriptive',eye_reads=0))
 clock('Stage2 pilot complete checkpoint')
 print(json.dumps(dict(passed=passed,positive=positive,negative=negative)),flush=True)

def freeze_main():
 clock('Stage3 before main freeze');assert load('PILOT.json')['passed']
 save('MAIN_PROTOCOL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),training_namespace=320100000,training_groups=128,training_EN_FI=[64,64],test_namespace=320200000,test_groups=64,test_EN_FI=[32,32],penalty_grid=PENALTIES,knn_grid=K_GRID,classifiers=dict(primary='logistic',companion='rank-kNN on all/out only'),sets={k:[NAMES_FEATURES[i] for i in cols] for k,cols in SETS.items()},bootstrap=dict(seed=320300000,replicates=2000,unit='matched group, stratified by language; same weights both arms'),softmax='L2 penalty chosen by4-fold grouped CV log loss; temperature calibrated from out-of-fold logits. Reliability cross-calibrated by holding one validation fold out of temperature fit, and independently on sealed test.',typicality='per-arm train mean/scale; covariance .5 empirical+.5 identity; sealed-test distance midrank: (less+.5equal+.5)/(64+1). Score is descriptive, not a calibrated family posterior/pvalue.',precedence=['ALL MISFIT (either feature set all arm ranks>99%)','INDISTINGUISHABLE (all persistent primary out CI upper<.70)','SEPARABLE-FAVOURS X (some persistent primary out AUC>=.80; highest all-block softmax arm X rank<=95% and probability>=3x runner-up)','SEPARABLE-UNDECIDED'],all_misfit_driving_block='largest minimum per-arm block-specific distance rank; report all blocks',no_inference='No distribution-free ceiling on arbitrary classifiers; no key fit/decoder/recovery credit',code=[pin(O/f) for f in ['study.py','learn.py','features.py','worker.cjs','physical.py','common.py']],feature_seal=pin(O/'FEATURE_SEAL.json'),inputs=pin(O/'INPUTS.json')))
 clock('Stage3 main frozen checkpoint')

def train():
 clock('Stage3 training before generation');assert load('PILOT.json')['passed'];protocol=load('MAIN_PROTOCOL.json')
 for q in protocol['code']:assert pin(q['path'])==q
 p=draw('train',320100000,128,seconds=3600);data=extract(p,'train',omissions=True);models={};cv={}
 for a,b in combinations(ARMS,2):
  key=a+'/'+b;models[key]={};cv[key]={}
  for s,cols in SETS.items():
   X,y,g=pair(data,a,b,cols);models[key][s]={};cv[key][s]={}
   for kind in (['logistic','knn'] if s in ['out','all'] else ['logistic']):
    param,errors=tune(X,y,g,kind);models[key][s][kind]=(fit_log if kind=='logistic' else fit_knn)(X,y,param);cv[key][s][kind]=dict(selected=param,validation_loss=errors)
  print('trained '+key,flush=True)
 soft={};soft_cv={};typical={};blocksets={b:BLOCKS[b] for b in 'PTSC'}
 labels=np.array([ARMS.index(q['id']) for q in data['meta']]);g=np.array([q['trial'] for q in data['meta']]);f=folds(g)
 for s in ['out','all']:
  X=data['X'][:,SETS[s]];oof=[];errors=[]
  for pen in PENALTIES:
   z=np.zeros((len(X),len(ARMS)))
   for k in range(4):m=fit_soft(X[f!=k],labels[f!=k],pen);z[f==k]=logits(m,X[f==k])
   oof.append(z);errors.append(float(np.mean(logsumexp(z,axis=1)-z[np.arange(len(z)),labels])))
  ix=int(np.argmin(errors));z=oof[ix];T=temperature(z,labels);p=probability(z,T);cross=np.zeros_like(p)
  for k in range(4):cross[f==k]=probability(z[f==k],temperature(z[f!=k],labels[f!=k]))
  soft[s]=dict(model=fit_soft(X,labels,PENALTIES[ix]),T=T)
  soft_cv[s]=dict(penalty=PENALTIES[ix],validation_losses=errors,temperature=T,reliability_crosscalibrated=reliability(labels,cross),reliability_same_validation_temperature_descriptive=reliability(labels,p))
 bundle=dict(pair_models=models,soft=soft,train=data,cv=cv,soft_cv=soft_cv)
 with (G/'models_frozen.pkl').open('xb') as f:pickle.dump(bundle,f)
 save('TRAINING_CV.json',dict(pairs=cv,softmax=soft_cv))
 save('CLASSIFIERS_FROZEN.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),models=pin(G/'models_frozen.pkl'),code=[pin(O/f) for f in ['study.py','learn.py','features.py','common.py']],main_protocol=pin(O/'MAIN_PROTOCOL.json'),test_packets_generated=False))
 clock('Stage3 classifiers frozen before test checkpoint')

def test():
 clock('Stage3 before sealed test draw')
 seal=load('CLASSIFIERS_FROZEN.json')
 for q in [seal['models'],*seal['code']]:assert pin(q['path'])==q
 p=draw('test',320200000,64,seconds=3600);data=extract(p,'test',omissions=True)
 with (G/'models_frozen.pkl').open('rb') as f:bundle=pickle.load(f)
 tables={}
 for key,ss in bundle['pair_models'].items():
  a,b=key.split('/');tables[key]={}
  for s,mm in ss.items():
   X,y,g=pair(data,a,b,SETS[s]);tables[key][s]={kind:bootstrap(y,predict(m,X),g) for kind,m in mm.items()}
 save('HELDOUT_AUC.json',tables)
 labels=np.array([ARMS.index(q['id']) for q in data['meta']]);cal={}
 for s,m in bundle['soft'].items():p=probability(logits(m['model'],data['X'][:,SETS[s]]),m['T']);cal[s]=reliability(labels,p)
 save('TEST_RELIABILITY.json',cal)
 # All reference/shrinkage parameters, including every omission, are built without Eye.
 train=bundle['train'];typical={}
 for d in [-1,*range(9)]:
  typical[str(d)]={};tr=train['X'] if d<0 else train['drops'][:,d];te=data['X'] if d<0 else data['drops'][:,d]
  for s,cols in {**{k:SETS[k] for k in ['out','all']},**{k:BLOCKS[k] for k in 'PTSC'}}.items():
   typical[str(d)][s]={}
   for a in ARMS:
    tri=np.array([q['id']==a for q in train['meta']]);tei=np.array([q['id']==a for q in data['meta']]);typical[str(d)][s][a]=typical_fit(tr[tri][:,cols],te[tei][:,cols])
 bundle.update(typical=typical,heldout=tables);del bundle['train'];bundle['feature_sets']=SETS
 with (G/'final_models.pkl').open('xb') as f:pickle.dump(bundle,f)
 summary={a:{} for a in ARMS}
 for a in ARMS:
  cs=[c for q,c in zip(data['meta'],data['contexts']) if q['id']==a];summary[a]=dict(opportunities=[c['opportunities'] for c in cs],consistent_pairs=[c['consistent_pairs'] for c in cs],consistency=[c['consistency'] for c in cs],with_opportunity=sum(c['has_opportunity'] for c in cs))
 save('TEST_CONTEXT_COUNTS.json',summary)
 clock('Stage3 heldout evaluation complete checkpoint')
 print(json.dumps({k:{s:{'AUC':v[s]['logistic']['AUC'],'CI95':v[s]['logistic']['CI95']} for s in ['out','all']} for k,v in tables.items() if all(a in PERSISTENT for a in k.split('/'))}),flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
