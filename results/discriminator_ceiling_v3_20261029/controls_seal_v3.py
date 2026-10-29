from common import *
import numpy as np,pickle

def run():
 clock('Stage3 before fresh controls')
 main=load('MAIN.json');null=load('MAIN_NULL.json')
 neg={s:main['heldout']['K0/K0-independent'][s]['logistic']['AUC'] for s in ['out','all']}
 pos={s:main['heldout']['K0/FA16'][s]['logistic']['AUC'] for s in ['out','all']}
 q95={s:float(np.quantile([z[s]['logistic'] for z in null['values']],.95)) for s in ['out','all']}
 passed=neg['all']<=q95['all'] and pos['all']>=.90
 save('CONTROLS.json',dict(**{'pass':passed},status='PASS' if passed else 'INSTRUMENT INVALID',negative_AUC=neg,null_q95=q95,positive_AUC=pos,negative_rule='all/logistic <= matched null95',positive_rule='all/logistic >=.90',eye_reads=0))
 clock('Stage3 controls checkpoint')
 if not passed:return
 clock('Stage3 before final audit and seal')
 from learn import predict,auc
 from study import pair
 from features import features
 from scipy.stats import rankdata
 for q in load('MAIN_CODE_SEAL.json')['files']:assert pin(q['path'])==q
 for q in load('INPUT_PIN.json')['files']:assert pin(q['path'])==q
 for q in load('INPUT_CLOSURE.json')['files']:assert pin(q['path'])==q
 assert load('REHEARSAL.json')['pass'] and null['n']>=120
 assert load('SOLVER_EQUIVALENCE.json')['passed_cells']==237
 with (G/'final_models.pkl').open('rb') as f:bundle=pickle.load(f)
 with (G/'test_features.pkl').open('rb') as f:test=pickle.load(f)
 P=O.with_name('discriminator_ceiling_v2_20261029')
 with (P/'generated/train_features.pkl').open('rb') as f:train=pickle.load(f)
 assert not set(q['trial'] for q in train['meta'])&set(q['trial'] for q in test['meta'])
 n=0
 for key,ss in bundle['pair_models'].items():
  for s,mm in ss.items():
   X,y,g=pair(test,*key.split('/'),bundle['feature_sets'][s])
   for kind,m in mm.items():
    p=predict(m,X);a=sum(y);b=len(y)-a;u=(sum(rankdata(p)[y==1])-a*(a+1)/2)/(a*b)
    assert u==auc(y,p)==main['heldout'][key][s][kind]['AUC'];n+=1
 matched=independent=0
 for path in [P/'generated/train_packets.jsonl',G/'test_packets.jsonl']:
  pp=list(rows(path));by={(q['trial'],q['id']):q for q in pp}
  for g in sorted(set(q['trial'] for q in pp)):
   assert len({by[g,a]['source_hash'] for a in ARMS if a!='TB3-S90'})==1
   for a in ['LF4','LF3']:
    assert all(by[g,'K0']['key'][t]==by[g,a]['key'][t] for t in ['actions','deck','read','S','regionF','regionN']);matched+=1
   assert by[g,'TB3']['key']==by[g,'TB3-S90']['key']
   assert by[g,'K0']['source_hash']!=by[g,'K0-independent']['source_hash']
   assert by[g,'K0']['key_hash']!=by[g,'K0-independent']['key_hash'];independent+=1
 q=next(rows(G/'test_packets.jsonl'));renamed=[[(17*x+9)%83 for x in s] for s in q['S']]
 assert features(q['S'])[0]==features(renamed)[0]
 certs=list(rows(G/'fit_certificates.jsonl'))
 assert all(c['converged'] and c['max_abs_gradient']<=1e-6 for c in certs)
 save('FINAL_AUDIT.json',dict(independent_midrank_AUC_checks=n,train_test_disjoint=True,matched_core_checks=matched,independent_null_checks=independent,feature_bijection_invariance=True,certified_fit_count=len(certs),max_gradient=max(c['max_abs_gradient'] for c in certs),all_gradients_certified=True,all_code_and_input_pins_unchanged=True,eye_reads=0))
 assert not (O/'EYE_ACCESS_LOCK.json').exists() and not (O/'EYE_READ.json').exists()
 names=['PROTOCOL_V3.json','INPUT_PIN.json','MAIN_CODE_SEAL.json','SOLVER_EQUIVALENCE.json','MULTINOMIAL_CONVERGENCE.json','RUNTIME_PILOT.json','MAIN.json','MAIN_NULL.json','CONTROLS.json','REHEARSAL.json','FINAL_AUDIT.json','CLASSIFIERS_FROZEN.json','finalizer_v3.py','solver_v3.py','features.py','legacy_counters.py','learn.py','common.py']
 save('FINAL_SEAL.json',dict(status='SEALED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(O/n) for n in names]+[pin(G/'final_models.pkl')],eye_reads_before_seal=0,prior_information=load('PROTOCOL_V3.json')['unchanged_scientific_protocol']['prior_information'],frozen_eye_action='One open/read of data/derived/messages.json under exclusive create+flock; full+9 omissions from these bytes, no fitting'))
 clock('Stage3 FINAL_SEAL complete checkpoint')

if __name__=='__main__':run()
