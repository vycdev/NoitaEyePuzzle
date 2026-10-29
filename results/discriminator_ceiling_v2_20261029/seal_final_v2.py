from common import *
import pickle

def seal_final():
 clock('Stage3 before FINAL_SEAL')
 protocol=load('PROTOCOL_V2.json');assert protocol['instrument_valid'];assert load('REHEARSAL.json')['pass']
 for q in protocol['code']:assert pin(q['path'])==q
 assert not (O/'EYE_ACCESS_LOCK.json').exists() and not (O/'EYE_READ.json').exists()
 main=load('MAIN.json');assert main['train_groups']==128 and main['test_groups']==64
 assert load('MAIN_NULL.json')['n']>=40
 # Independent rank-AUC and group/no-leakage audit of all stored main predictions.
 from learn import predict,auc
 from study import pair
 from scipy.stats import rankdata
 import numpy as np
 with (G/'final_models.pkl').open('rb') as f:bundle=pickle.load(f)
 with (G/'test_features.pkl').open('rb') as f:test=pickle.load(f)
 n=0;failed=0
 for key,sets in bundle['pair_models'].items():
  for s,models in sets.items():
   X,y,g=pair(test,*key.split('/'),bundle['feature_sets'][s])
   for kind,model in models.items():
    if model is None:
     assert main['heldout'][key][s][kind]['status']=='FAILED_FROZEN_OPTIMIZER';failed+=1;continue
    p=predict(model,X);a=sum(y);b=len(y)-a;u=(sum(rankdata(p)[y==1])-a*(a+1)/2)/(a*b)
    assert u==main['heldout'][key][s][kind]['AUC']==auc(y,p);n+=1
 train_meta=__import__('json').loads((O/'TRAIN_VALIDATION.json').read_text())
 with (G/'train_features.pkl').open('rb') as f:train=pickle.load(f)
 assert not set(q['trial'] for q in train['meta'])&set(q['trial'] for q in test['meta'])
 match=independent=0
 for name in ['train','test']:
  packets=list(rows(G/(name+'_packets.jsonl')));by={(q['trial'],q['id']):q for q in packets}
  for g in sorted(set(q['trial'] for q in packets)):
   assert len({by[g,a]['source_hash'] for a in ARMS if a!='TB3-S90'})==1
   for a in ['LF4','LF3']:
    assert all(by[g,'K0']['key'][t]==by[g,a]['key'][t] for t in ['actions','deck','read','S','regionF','regionN']);match+=1
   assert by[g,'TB3']['key']==by[g,'TB3-S90']['key']
   factor=protocol['null_factor'];a,b=by[g,'K0'],by[g,'K0-independent']
   assert (a['source_hash']==b['source_hash'])==(factor=='same_source')
   assert (a['key_hash']==b['key_hash'])==(factor=='same_key');independent+=1
 for q in load('INPUT_CLOSURE.json')['files']:assert pin(q['path'])==q
 from features import features,NAMES_FEATURES
 packet=next(rows(G/'test_packets.jsonl'));renamed=[[int((17*x+9)%83) for x in s] for s in packet['S']]
 assert features(packet['S'])[0]==features(renamed)[0]
 for q in load('OPERATIONAL_AMENDMENT.json')['files']:assert pin(q['path'])==q
 save('FINAL_AUDIT.json',dict(independent_midrank_AUC_checks=n,failed_auxiliary_cells_preserved=failed,train_test_disjoint_groups=True,matched_K0_LF_core_checks=match,null_factor_checks=independent,input_closure_unchanged=True,feature_bijection_invariance=True,exact_replay=load('REPLAY.json')['passed'],unchanged_feature_and_learner_bytes={f:pin(O/f)['sha256']==pin(ROOT/'results/discriminator_ceiling_20261029'/f)['sha256'] for f in ['features.py','legacy_counters.py','learn.py','physical.py','card_reference.py','worker.cjs']},eye_reads=0))
 files=[pin(O/f) for f in ['PROTOCOL_V2.json','FEATURE_SEAL.json','INPUT_CLOSURE.json','NULL_DIAGNOSIS.json','MAIN.json','MAIN_NULL.json','CLASSIFIERS_FROZEN.json','REHEARSAL.json','FINAL_AUDIT.json','finalizer_v2.py','features.py','legacy_counters.py','learn.py','common.py','seal_final_v2.py']]+[pin(G/'final_models.pkl')]
 files+=[pin(O/f) for f in ['OPERATIONAL_AMENDMENT.json','TRAINING_FAILURES.json','NUMERICAL_FAILURE.json','resume_main_v2.py','operational_rehearsal_v2.py']]
 save('FINAL_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),eye_reads_before_seal=0,files=files,prior_information=protocol['prior_information'],frozen_eye_action='One open/read of data/derived/messages.json under exclusive create+flock; compute full+9omissions from those bytes; no parameter fitting'))
 clock('Stage3 FINAL_SEAL complete checkpoint')

if __name__=='__main__':seal_final()
