from main_v2 import *
from finalizer_v2 import consume_once,verdict
from features import NAMES
import copy

def rehearsal(factor):
 clock('Stage2 before full4-group rehearsal')
 def jobs(base,training=False):
  ids=[t for t in range(base,base+30) if t%9<3][:4] if training else balanced(base,4)
  return [dict(id=a,trial=t,**({'factor':factor} if factor and a=='K0-independent' else {})) for t in ids for a in ARMS+['K0-independent']]
 generate('dummy2_train',jobs(326252000,True),bool(factor));tr=add_omissions('dummy2_train');bundle=train_bundle(tr)
 with (G/'dummy_models_frozen.pkl').open('xb') as f:pickle.dump(bundle,f)
 # Demonstrate that test generation starts after training serialization.
 dummy_seal=pin(G/'dummy_models_frozen.pkl')
 generate('dummy2_test',jobs(326253000),bool(factor));te=add_omissions('dummy2_test');assert pin(G/'dummy_models_frozen.pkl')==dummy_seal
 held,cal=evaluate_test(bundle,te,bootstrap_count=50)
 vals=[{s:{kind:.5 for kind in ['logistic','knn']} for s in ['out','all']} for _ in range(127)]
 dummy_main=calibrate_tables(dict(heldout=held),dict(values=vals,summary=summary(vals)))
 (G/'dummy_MAIN.json').write_text(json.dumps(dummy_main)+'\n');dummy_main=json.loads((G/'dummy_MAIN.json').read_text())
 bundle['heldout']=dummy_main['heldout'];held=dummy_main['heldout']
 model=G/'dummy_final_models.pkl'
 with model.open('xb') as f:pickle.dump(bundle,f)
 q=next(rows(G/'dummy2_test_packets.jsonl'));standin=G/'dummy_standin.json';standin.write_text(json.dumps({'messages':{n:{'values':[0]+s} for n,s in zip(NAMES,q['S'])}})+'\n')
 seal=dict(files=[pin(model),pin(O/'finalizer_v2.py')]);z=consume_once(standin,model,G/'rehearsal_access.lock',seal)
 output=G/'dummy_finalizer_result.json';output.write_text(json.dumps(z,allow_nan=False)+'\n');assert json.loads(output.read_text())==z
 exclusive=False
 try:consume_once(standin,model,G/'rehearsal_access.lock',seal)
 except FileExistsError:exclusive=True
 assert exclusive
 h=copy.deepcopy(held)
 for key in h:
  if all(a in PERSISTENT for a in key.split('/')):h[key]['out']['logistic']['SEPARABLE']=False
 probs={s:{a:1/len(ARMS) for a in ARMS} for s in ['out','all']};typ={'out':{a:dict(typicality=.5) for a in ARMS}}
 assert verdict(h,probs,typ)['verdict']=='INDISTINGUISHABLE'
 h['K0/LF4']['out']['logistic']['SEPARABLE']=True
 assert verdict(h,probs,typ)['verdict']=='SEPARABLE-UNDECIDED'
 probs['all']={a:.01 for a in ARMS};probs['all']['K0']=.94
 assert verdict(h,probs,typ)['verdict']=='SEPARABLE-FAVOURS K0'
 for a in ARMS:typ['out'][a]['typicality']=.005
 assert verdict(h,probs,typ)['verdict']=='ALL MISFIT'
 save('REHEARSAL.json',dict(pass_=True,**{'pass':True},groups=4,training_then_sealed_test=True,dummy_training_all_EN_to_populate_four_folds=True,dummy_test_balanced=True,serialized_main_and_finalizer=True,unchanged_learner_and_feature_code=True,positive_null_and22_pairs=True,all10_feature_sets=True,full_plus9_omissions=True,exclusive_second_read_blocked=True,JSON_roundtrip=True,all4_verdict_branches=True,standin=pin(standin),result=pin(output)))
 clock('Stage2 full rehearsal complete checkpoint')

def stage2():
 clock('Stage2 before rule and pilot');diag=load('NULL_DIAGNOSIS.json');factor=None
 if diag['classification']=='NOISE':
  null=diag['independent64'];positive=load('PILOT.json')['positive_AUC'];valid=null['mean']<=.55 and null['q95']<=.65 and positive>=.90
  rule='64-group independent null mean<=.55 and q95<=.65; positive>=.90; persistent primary out AUC>size-matched null q99 AND Holm6 empirical rank p<=.05'
 else:
  factor='same_source' if diag['driving_factor']=='fresh_source' else 'same_key'
  jobs=[dict(id=a,trial=t,**({'factor':factor} if a=='K0-independent' else {})) for t in balanced(326240000,32) for a in ARMS+['K0-independent']]
  d=generate('corrected_pilot',jobs,True);results={}
  for a,b in [('K0','FA16'),('K0','K0-independent'),('K0','LF4'),('K0','TB3'),('LF4','TB3')]:
   results[a+'/'+b]={}
   for s in ['out','all']:
    X,y,g=pair(d,a,b,SETS[s]);results[a+'/'+b][s]={kind:nested(X,y,g,kind) for kind in ['logistic','knn']}
  negative={s:{k:z['AUC'] for k,z in ks.items()} for s,ks in results['K0/K0-independent'].items()};positive=results['K0/FA16']['all']['logistic']['AUC'];valid=positive>=.90 and negative['all']['logistic']<=.60
  save('CORRECTED_PILOT.json',dict(factor=factor,positive=positive,negative=negative,passed=valid,results=results))
  rule='Original320 pilot gates after named generation-factor correction; persistent primary out AUC>size-matched null q99 AND Holm6 empirical rank p<=.05'
 if not valid:
  save('PROTOCOL_V2.json',dict(instrument_valid=False,diagnosis=diag['classification'],null_factor=factor,rule=rule,positive=positive,stopped='INSTRUMENT INVALID (ARTEFACT NAMED)' if factor else 'INSTRUMENT INVALID (v2 calibration)',eye_reads=0))
  clock('Stage2 instrument STOP checkpoint');return
 rehearsal(factor)
 save('PROTOCOL_V2.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),instrument_valid=True,diagnosis=diag['classification'],rule=rule,null_factor=factor,primary='out/logistic; all/logistic controls instrument',companion='unchanged rank-kNN descriptive; no learner/block winner selection',arms=ARMS,null_arm='K0-independent; control only, excluded from7-class softmax',features=189,feature_seal_unchanged=pin(O/'FEATURE_SEAL.json'),training_namespace=326100000,training_groups=128,test_namespace=326200000,test_groups=64,main_null_namespace=326300000,main_null_replicates=127,main_null_recipe='Independent128 training/64 test groups each replicate; base326300000+r*1000 train,base+500 test; tune on train only; same null factor as main',null_quantiles='numpy linear quantiles; empirical p=(1+count(null>=observed))/(N+1)',Holm=dict(pairs=6,alpha=.05,primary='out/logistic'),bootstrap=dict(seed=326500000,n=2000,unit='group stratified by language'),sets=MAIN_SETS,softmax='Unchanged3207-arm L2/tuning/OOF temperature with crosscalibrated reliability; null arm excluded as duplicate class',typicality='Unchanged320 per-arm mean/scale,.5 empirical+.5 identity covariance; tail typicality=1-(less+.5equal+.5)/(64+1). Primary out; full/blocks descriptive; omission references matched to omission',verdict_precedence=['ALL MISFIT: out typicality<.01 every arm','INDISTINGUISHABLE: no persistent pair SEPARABLE','SEPARABLE-FAVOURS X: some pair SEPARABLE,top all softmax arm X,out typicality>=.05,probability ratio>=3','SEPARABLE-UNDECIDED'],all_misfit_driving_block='largest minimum per-arm distance/ref99 ratio across P/T/S/C; continuous diagnostic breaks saturated ranks',prior_information=load('ACCESS.json')['prior_information'],sole_eye_path='data/derived/messages.json',clock_cap_seconds=12600,threads=1,code=[pin(O/f) for f in ['launch_v2.py','main_v2.py','finalizer_v2.py','stage2_v2.py','v2.py','features.py','legacy_counters.py','learn.py','worker.cjs','worker_factors.cjs','physical.py','card_reference.py','common.py']]))
 clock('Stage2 PROTOCOL_V2 sealed checkpoint')

if __name__=='__main__':stage2()
