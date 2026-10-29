"""Complete estimable held-out endpoints; this never authorizes an Eye read."""
from common import *
import pickle,numpy as np
import resume_main_v2 as R
from scipy.stats import rankdata

def run():
 clock('Stage3 before partial heldout classifier seal')
 for q in load('PROTOCOL_V2.json')['code']:assert pin(q['path'])==q
 assert not (G/'test_packets.jsonl').exists() and not (O/'EYE_ACCESS_LOCK.json').exists()
 with (G/'partial_training_models_NOT_FOR_EYE.pkl').open('rb') as f:bundle=pickle.load(f)
 with (G/'train_with_omissions.pkl').open('rb') as f:train=pickle.load(f)
 bundle.update(soft={},soft_cv={},train=train)
 model=G/'partial_models_before_test_NOT_FOR_EYE.pkl'
 with model.open('xb') as f:pickle.dump(bundle,f)
 save('PARTIAL_CLASSIFIERS_FROZEN.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),status='PARTIAL_REPORTING_ONLY_NOT_A_COMPLETE_MAIN',models=pin(model),code=pin(O/'partial_test_v2.py'),protocol=pin(O/'PROTOCOL_V2.json'),note='Operational receipt had conservatively prohibited test generation after any required failure. For partial reporting only, evaluate all converged prespecified cells with every failed cell explicit. No fitted rule, arm, feature, grid, learner, namespace or scientific decision changes. This does not complete main or permit Stage4. No model/score selected on test.',frozen_test_namespace=326200000,test_groups=64,null_rank_pvalues_available=False,softmax_available=False,eye_authorized=False))
 jobs=[dict(id=a,trial=t) for t in balanced(326200000,64) for a in ARMS+['K0-independent']]
 R.generate('test',jobs);test=R.add_omissions('test');assert pin(model)==load('PARTIAL_CLASSIFIERS_FROZEN.json')['models']
 held,cal=R.evaluate_test(bundle,test)
 n=0
 for key,ss in bundle['pair_models'].items():
  for s,mm in ss.items():
   X,y,g=R.pair(test,*key.split('/'),R.MAIN_SETS[s])
   for kind,m in mm.items():
    if m is None:assert held[key][s][kind]['status']=='FAILED_FROZEN_OPTIMIZER';continue
    p=R.predict(m,X);a=sum(y);b=len(y)-a;u=(sum(rankdata(p)[y==1])-a*(a+1)/2)/(a*b)
    assert u==held[key][s][kind]['AUC'];n+=1
    held[key][s][kind].update(null_rank_p=None,null_rank_status='UNAVAILABLE: frozen size-matched null failed at replicate0')
 refs={s:{a:dict(n=len(m['reference']),mean=float(np.mean(m['reference'])),q=np.quantile(m['reference'],[.01,.05,.5,.95,.99]).tolist()) for a,m in mm.items()} for s,mm in bundle['typical']['-1'].items()}
 with (G/'partial_test_models_NOT_FOR_EYE.pkl').open('xb') as f:pickle.dump(bundle,f)
 failures=load('TRAINING_FAILURES.json');inventory=load('TRAINING_INVENTORY.json');null=load('NULL_MAIN_FAILURE.json')
 save('MAIN.json',dict(status='PARTIAL_MAIN_BLOCKED_FROZEN_LEARNER_NONCONVERGENCE',train_groups=128,test_groups=64,heldout=held,failed_fits=failures['failures'],multinomial_failure=inventory['softmax_failure'],calibrated_probabilities=None,reliability_table=None,typicality_test_reference=refs,null_replicates_completed=null['completed_replicates'],null_rank_pvalues=None,Holm_pvalues=None,SEPARABLE=None,verdict=None,eye_reads=0,restriction=inventory['restriction'],warning='Partial heldout AUCs are valid for these frozen prespecified converged fits. They do not complete the calibrated main, earn a separability verdict, or authorize an Eye read. Future solver changes require fresh synthetic cohorts; do not reuse this exposed test for validation.'))
 save('PARTIAL_MAIN_AUDIT.json',dict(independent_midrank_AUC_checks=n,failed_cells_retained=len(failures['failures']),train_test_groups_disjoint=not bool(set(q['trial'] for q in train['meta'])&set(q['trial'] for q in test['meta'])),models_sealed_before_test=True,features_and_learners_unchanged=True,main_not_complete=True,eye_reads=0))
 save('MAIN_NULL.json',dict(status='BLOCKED_FROZEN_LEARNER_NONCONVERGENCE',n=0,planned=127,minimum_required=40,empirical_quantiles=None,pvalues=None,failure=pin(O/'NULL_MAIN_FAILURE.json')))
 save('FINAL_SEAL.json',dict(status='NOT_SEALED_MAIN_BLOCKED',eye_read_authorized=False,reason='Required frozen multinomial and size-matched null fits did not converge; no complete final model exists. This status receipt is not a FINAL_SEAL.',eye_reads=0))
 save('EYE_READ.json',dict(status='NOT_READ_MAIN_BLOCKED',input_reads=0,input_hash=None,probabilities=None,typicality=None,verdict=None,readable_eye_plaintext=False,reason='Stage4 requires a completed frozen main and valid FINAL_SEAL.'))
 save('STAGE_STATUS.json',dict(stages={'0':'PASS20/20 exact AUCs and byte-identical packets','1':'NOISE;500 permutations and160 fresh cohorts complete','2':'VALID v2 instrument; full4-group rehearsal passed','3':'PARTIAL:237 heldout model estimates;27 pair fits,softmax and size-matched null blocked by frozen iteration caps','4':'NOT RUN; no Eye read/hash/classification'},scientific_stage4_verdict=None))
 clock('Stage3 partial heldout endpoints and blocked Stage4 checkpoint')

if __name__=='__main__':run()
