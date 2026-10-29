from common import *
from features import NAMES
from finalize import consume_once,verdict
import pickle,copy
def main():
 clock('Stage3 finalizer rehearsal before seal')
 model=G/'final_models.pkl';files=[pin(O/f) for f in ['finalize.py','features.py','learn.py','common.py','legacy_counters.py','MAIN_PROTOCOL.json','FEATURE_SEAL.json','CLASSIFIERS_FROZEN.json','HELDOUT_AUC.json','TEST_RELIABILITY.json']]+[pin(model)]
 seal=dict(files=files)
 q=next(rows(G/'pilot_packets.jsonl'));standin=G/'synthetic_standin.json';standin.write_text(json.dumps({'messages':{n:{'values':[0]+s} for n,s in zip(NAMES,q['S'])}})+'\n')
 z=consume_once(standin,model,G/'rehearsal_eye_access.lock',seal)
 output=G/'synthetic_finalizer_result.json';output.write_text(json.dumps(z,allow_nan=False)+'\n');assert json.loads(output.read_text())==z
 exclusive=False
 try:consume_once(standin,model,G/'rehearsal_eye_access.lock',seal)
 except FileExistsError:exclusive=True
 assert exclusive
 with model.open('rb') as f:bundle=pickle.load(f)
 held=copy.deepcopy(bundle['heldout']);probs={s:{a:1/len(ARMS) for a in ARMS} for s in ['out','all']};typ={s:{a:dict(rank=.5) for a in ARMS} for s in ['out','all']}
 pairs=[k for k in held if all(a in PERSISTENT for a in k.split('/'))]
 for k in pairs:held[k]['out']['logistic'].update(AUC=.5,CI95=[.4,.6])
 assert verdict(held,probs,typ)['verdict']=='INDISTINGUISHABLE'
 held[pairs[0]]['out']['logistic'].update(AUC=.85,CI95=[.75,.95])
 assert verdict(held,probs,typ)['verdict']=='SEPARABLE-UNDECIDED'
 probs['all']={a:.01 for a in ARMS};probs['all']['K0']=.94
 assert verdict(held,probs,typ)['verdict']=='SEPARABLE-FAVOURS K0'
 for a in ARMS:typ['out'][a]['rank']=.995
 assert verdict(held,probs,typ)['verdict']=='ALL MISFIT'
 save('REHEARSAL.json',{'pass':True,'same_eye_reading_branch':True,'exclusive_lock_second_read_blocked':exclusive,'branches':['INDISTINGUISHABLE','SEPARABLE-UNDECIDED','SEPARABLE-FAVOURS X','ALL MISFIT'],'JSON_roundtrip':True,'full_plus_omissions':10,'standin_input':pin(standin),'standin_output':pin(output),'standin_verdict':z['full']['verdict']})
 save('FINAL_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),eye_reads_before_seal=0,files=files+[pin(O/'REHEARSAL.json'),pin(O/'freeze_final.py'),pin(O/'THEORY.md')],prior_information=load('ACCESS.json')['prior_information']))
 clock('Stage3 final seal complete checkpoint')
if __name__=='__main__':main()
