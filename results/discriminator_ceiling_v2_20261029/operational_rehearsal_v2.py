"""Training-only operational repair; no scientific fitting rule changes."""
from common import *
import pickle,copy,numpy as np
import resume_main_v2 as R
from finalizer_v2 import consume_once

def equal(a,b):
 if isinstance(a,dict):return a.keys()==b.keys() and all(equal(a[k],b[k]) for k in a)
 if isinstance(a,np.ndarray):return np.array_equal(a,b)
 if isinstance(a,(list,tuple)):return len(a)==len(b) and all(equal(x,y) for x,y in zip(a,b))
 return a==b

def run():
 clock('Stage3 before training-only operational rehearsal')
 protocol=load('PROTOCOL_V2.json')
 for q in protocol['code']:assert pin(q['path'])==q
 assert not (G/'test_packets.jsonl').exists() and not (O/'EYE_ACCESS_LOCK.json').exists()
 with (G/'dummy2_train_with_omissions.pkl').open('rb') as f:tr=pickle.load(f)
 with (G/'dummy2_test_with_omissions.pkl').open('rb') as f:te=pickle.load(f)
 with (G/'dummy_models_frozen.pkl').open('rb') as f:old=pickle.load(f)
 new=R.train_bundle(tr)
 assert equal(old['pair_models'],new['pair_models']) and equal(old['soft'],new['soft']) and equal(old['cv'],new['cv'])
 # Inject a failure status only in an auxiliary cell to exercise serialization.
 new['pair_models']['K0/LF4']['S']['logistic']=None
 new['cv']['K0/LF4']['S']['logistic']=dict(status='FAILED_FROZEN_OPTIMIZER',error='synthetic rehearsal injection')
 held,cal=R.evaluate_test(new,te,bootstrap_count=50)
 assert held['K0/LF4']['S']['logistic']['status']=='FAILED_FROZEN_OPTIMIZER'
 vals=[{s:{k:.5 for k in ['logistic','knn']} for s in ['out','all']} for _ in range(127)]
 held=R.calibrate_tables(dict(heldout=held),dict(values=vals,summary=R.summary(vals)))['heldout'];new['heldout']=held
 model=G/'operational_dummy_models.pkl'
 with model.open('xb') as f:pickle.dump(new,f)
 z=consume_once(G/'dummy_standin.json',model,G/'operational_rehearsal.lock',dict(files=[pin(model),pin(O/'finalizer_v2.py')]))
 output=G/'operational_dummy_result.json';output.write_text(json.dumps(z,allow_nan=False)+'\n');assert json.loads(output.read_text())==z
 save('OPERATIONAL_AMENDMENT.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),reason='Frozen S-only descriptive ablation reaches unchanged optimizer cap; original controller aborts before retaining unrelated completed models',change='Record explicit FAILED_FROZEN_OPTIMIZER cells and continue attempting every other model; no failed iterate accepted, no grid point removed, no alternative solver or feature/arm/learner change. Required out/all failures prohibit test generation and Eye.',scientific_protocol_unchanged=pin(O/'PROTOCOL_V2.json'),original_code_pins_unchanged=True,dummy_successful_model_weights_and_CV_exactly_equal=True,failed_aux_cell_serialized_and_finalized=True,main_training_inputs_unchanged=pin(G/'train_with_omissions.pkl'),main_test_generated=False,eye_reads=0,files=[pin(O/f) for f in ['resume_main_v2.py','operational_rehearsal_v2.py']],numerical_failure=pin(O/'NUMERICAL_FAILURE.json')))
 clock('Stage3 operational rehearsal closed checkpoint')

if __name__=='__main__':run()
