from common import *
import solver_v3 as S
S.install()
from main_v2 import *

def run():
 clock('Stage2 before full frozen-grid main refit')
 assert load('SOLVER_EQUIVALENCE.json')['passed_cells']==237
 assert load('MULTINOMIAL_CONVERGENCE.json')['status']=='PASS'
 assert load('RUNTIME_PILOT.json')['status']=='PASS'
 for q in load('INPUT_PIN.json')['files']:assert pin(q['path'])==q
 save('MAIN_CODE_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(O/f) for f in ['PROTOCOL_V3.json','solver_v3.py','main_v3.py','main_v2.py','null_v3.py','finalizer_v3.py','rehearsal_v3.py','controls_seal_v3.py','launch_v3.py','common.py','v2.py','study.py','learn.py','features.py','legacy_counters.py','physical.py','card_reference.py','worker.cjs']],eye_reads=0,fresh_test_generated=False))
 P=O.with_name('discriminator_ceiling_v2_20261029')
 with (P/'generated/train_with_omissions.pkl').open('rb') as f:train=pickle.load(f)
 S.context(stage=2,main_refit=True)
 bundle=train_bundle(train)
 with (G/'models_frozen.pkl').open('xb') as f:pickle.dump(bundle,f)
 save('CLASSIFIERS_FROZEN.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),models=pin(G/'models_frozen.pkl'),protocol=pin(O/'PROTOCOL_V3.json'),training_CV=bundle['cv'],softmax_CV=bundle['soft_cv'],fresh_test_generated=False,training_groups=128,training_namespace=326100000))
 clock('Stage2 classifiers frozen checkpoint')
 jobs=[dict(id=a,trial=t) for t in balanced(346250000,64) for a in ARMS+['K0-independent']]
 generate('test',jobs);test=add_omissions('test')
 tables,cal=evaluate_test(bundle,test)
 # main_v2 only embeds a bootstrap seed; reproduce intervals using346 namespace.
 for key,ss in bundle['pair_models'].items():
  for s,mm in ss.items():
   X,y,g=pair(test,*key.split('/'),MAIN_SETS[s])
   for kind,m in mm.items():tables[key][s][kind]=bootstrap(y,predict(m,X),g,seed=346260000,B=2000)
 bundle['heldout']=tables
 with (G/'final_models_unranked.pkl').open('xb') as f:pickle.dump(bundle,f)
 probabilities={}
 for s,m in bundle['soft'].items():
  pp=probability(logits(m['model'],test['X'][:,MAIN_SETS[s]]),m['T'])
  probabilities[s]={a:dict(zip(ARMS,map(float,pp[np.array([q['id']==a for q in test['meta']])].mean(0)))) for a in ARMS+['K0-independent']}
 refs={s:{a:dict(n=len(m['reference']),mean=float(np.mean(m['reference'])),q=np.quantile(m['reference'],[.01,.05,.5,.95,.99]).tolist()) for a,m in mm.items()} for s,mm in bundle['typical']['-1'].items()}
 save('generated/MAIN_RAW.json',dict(heldout=tables,test_reliability=cal,test_mean_calibrated_probabilities_by_arm=probabilities,typicality_test_reference=refs,training_softmax_CV=bundle['soft_cv'],train_groups=128,test_groups=64,test_namespace=346250000,arms=ARMS,null_arm='K0-independent',feature_count=189,eye_reads=0))
 clock('Stage2 fresh main complete checkpoint')

def rank():
 clock('Stage2 before null calibration')
 main=calibrate_tables(load('generated/MAIN_RAW.json'),load('MAIN_NULL.json'))
 save('MAIN.json',main)
 with (G/'final_models_unranked.pkl').open('rb') as f:bundle=pickle.load(f)
 bundle['heldout']=main['heldout']
 with (G/'final_models.pkl').open('xb') as f:pickle.dump(bundle,f)
 save('STAGE2.json',dict(status='COMPLETE',main=pin(O/'MAIN.json'),null_replicates=load('MAIN_NULL.json')['n'],eye_reads=0))
 clock('Stage2 calibrated main checkpoint')

if __name__=='__main__':globals()[sys.argv[1]]()
